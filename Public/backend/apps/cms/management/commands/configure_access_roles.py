from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from wagtail.models import (
    GroupPagePermission,
    Page,
    Site,
    Workflow,
    WorkflowPage,
    WorkflowTask,
)

from apps.cms.access_roles import (
    DIRECTORY_REVIEWER_GROUP_NAME,
    EDITOR_GROUP_NAME,
    EDITORIAL_TASK_NAME,
    EDITORIAL_WORKFLOW_NAME,
    PUBLISHER_GROUP_NAME,
)
from apps.cms.workflows import DistinctSubmitterApprovalTask
from apps.directory.models import DirectoryClaim, DirectoryListing, Organization


class Command(BaseCommand):
    help = "Provisionne les groupes d’accès et le workflow éditorial Africa-Chain."

    @transaction.atomic
    def handle(self, *args, **options):
        editor_group, _ = Group.objects.get_or_create(name=EDITOR_GROUP_NAME)
        publisher_group, _ = Group.objects.get_or_create(name=PUBLISHER_GROUP_NAME)
        directory_group, _ = Group.objects.get_or_create(name=DIRECTORY_REVIEWER_GROUP_NAME)

        access_admin = Permission.objects.get(
            content_type__app_label="wagtailadmin",
            content_type__model="admin",
            codename="access_admin",
        )
        editor_group.permissions.set([access_admin])
        publisher_group.permissions.set([access_admin])

        directory_permissions = []
        for model, actions in (
            (Organization, ("add", "change", "view")),
            (DirectoryListing, ("add", "change", "view")),
            (DirectoryClaim, ("change", "view")),
        ):
            content_type = ContentType.objects.get_for_model(model)
            for action in actions:
                directory_permissions.append(
                    Permission.objects.get(
                        content_type=content_type,
                        codename=f"{action}_{model._meta.model_name}",
                    )
                )
        directory_group.permissions.set(directory_permissions)

        try:
            root_page = Site.objects.get(is_default_site=True).root_page
        except Site.DoesNotExist as exc:
            raise CommandError(
                "Wagtail ne possède aucun site par défaut. Lancez les migrations."
            ) from exc

        page_content_type = ContentType.objects.get_for_model(Page)
        author_permissions = [
            Permission.objects.get(content_type=page_content_type, codename="add_page"),
            Permission.objects.get(content_type=page_content_type, codename="change_page"),
        ]
        GroupPagePermission.objects.filter(group=editor_group).exclude(
            page=root_page,
            permission__in=author_permissions,
        ).delete()
        for permission in author_permissions:
            GroupPagePermission.objects.get_or_create(
                group=editor_group,
                page=root_page,
                permission=permission,
            )
        GroupPagePermission.objects.filter(group=publisher_group).delete()
        GroupPagePermission.objects.filter(group=directory_group).delete()

        workflow, _ = Workflow.objects.get_or_create(
            name=EDITORIAL_WORKFLOW_NAME,
            defaults={"active": True},
        )
        if not workflow.active:
            workflow.active = True
            workflow.save(update_fields=["active"])

        task, _ = DistinctSubmitterApprovalTask.objects.get_or_create(
            name=EDITORIAL_TASK_NAME,
            defaults={"active": True},
        )
        task.groups.set([publisher_group])
        workflow_tasks = list(workflow.workflow_tasks.order_by("sort_order"))
        if workflow_tasks and (
            len(workflow_tasks) != 1
            or workflow_tasks[0].task.specific.pk != task.pk
            or workflow_tasks[0].sort_order != 0
        ):
            raise CommandError(
                "Le workflow Africa-Chain existe avec une configuration différente; "
                "corrigez-la explicitement dans Wagtail avant de relancer cette commande."
            )
        if not workflow_tasks:
            WorkflowTask.objects.create(workflow=workflow, task=task, sort_order=0)

        workflow_page, _ = WorkflowPage.objects.get_or_create(
            page=root_page,
            defaults={"workflow": workflow},
        )
        if workflow_page.workflow_id != workflow.pk:
            raise CommandError(
                "La racine Wagtail est déjà associée à un autre workflow; "
                "aucune configuration existante n’a été remplacée."
            )

        self.stdout.write(self.style.SUCCESS("Rôles et workflow Africa-Chain configurés."))
