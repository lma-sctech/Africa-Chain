from django.apps import apps
from django.core.exceptions import ValidationError
from django.db.models.signals import m2m_changed
from django.dispatch import receiver

from apps.cms.access_roles import EDITOR_GROUP_NAME, PUBLISHER_GROUP_NAME

User = apps.get_model("auth", "User")
ROLE_GROUP_NAMES = {EDITOR_GROUP_NAME, PUBLISHER_GROUP_NAME}


def _validate_user_roles(user, added_group_names: set[str]) -> None:
    existing_group_names = set(
        user.groups.filter(name__in=ROLE_GROUP_NAMES).values_list("name", flat=True)
    )
    resulting_group_names = existing_group_names | added_group_names
    if {EDITOR_GROUP_NAME, PUBLISHER_GROUP_NAME}.issubset(resulting_group_names):
        raise ValidationError(
            "Un utilisateur ne peut pas cumuler les groupes rédacteur et éditeur-publicateur."
        )


@receiver(m2m_changed, sender=User.groups.through)
def prevent_editor_publisher_group_overlap(
    sender,
    instance,
    action,
    reverse,
    pk_set,
    **kwargs,
) -> None:
    if action != "pre_add" or not pk_set:
        return

    from django.contrib.auth.models import Group

    if reverse:
        if instance.name not in ROLE_GROUP_NAMES:
            return
        for user in User.objects.filter(pk__in=pk_set):
            _validate_user_roles(user, {instance.name})
        return

    added_group_names = set(
        Group.objects.filter(pk__in=pk_set, name__in=ROLE_GROUP_NAMES).values_list(
            "name", flat=True
        )
    )
    _validate_user_roles(instance, added_group_names)
