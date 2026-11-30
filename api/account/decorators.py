from fastapi import HTTPException, status

from api.account.deps import user_dep
from api.account.groups import SystemGroups


def require_groups(*allowed_groups: SystemGroups):
    def _check_groups(user: user_dep):
        user_groups = {
            group.name 
            for group in (user.groups or [])
        }
        
        allowed_groups_values = [group.value for group in allowed_groups]

        if not any(group in user_groups for group in allowed_groups_values):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access this resource.",
            )

        return user

    return _check_groups