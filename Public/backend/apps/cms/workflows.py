from django.core.exceptions import PermissionDenied
from wagtail.models import GroupApprovalTask


class DistinctSubmitterApprovalTask(GroupApprovalTask):  # type: ignore[django-manager-missing]
    """Group approval task that never lets the submitter approve their own revision."""

    def _is_submitter(self, workflow_state, user) -> bool:
        return workflow_state.requested_by_id == user.pk

    def get_actions(self, obj, user):
        workflow_state = getattr(obj, "current_workflow_state", None)
        if workflow_state and self._is_submitter(workflow_state, user):
            return []
        return super().get_actions(obj, user)

    def get_task_states_user_can_moderate(self, user, **kwargs):
        states = super().get_task_states_user_can_moderate(user, **kwargs)
        return states.exclude(workflow_state__requested_by=user)

    def on_action(self, task_state, user, action_name, **kwargs):
        if self._is_submitter(task_state.workflow_state, user):
            raise PermissionDenied("The submitter cannot approve their own page.")
        return super().on_action(task_state, user, action_name, **kwargs)

    class Meta:
        verbose_name = "Editorial group approval task"
        verbose_name_plural = "Editorial group approval tasks"
