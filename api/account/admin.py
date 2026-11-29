from sqladmin import ModelView
from sqlmodel import select
from sqlalchemy.orm import selectinload

from api.account.models import User, Group

from api.organization.models import Campus , Section

category = "Account"

class UserAdmin(ModelView, model=User):
    name = "User"
    name_plural = "Users"
    icon = "fa-solid fa-user"
    category=category
    
    column_list = [User.id, User.name, User.email, User.registration, User.is_staff]
    column_searchable_list = [User.name, User.email, User.registration]
    column_sortable_list = [User.name, User.created_at]
    
    def details_query(self, request):
        query = super().details_query(request)
        return query.options(selectinload(self.model.campus).selectinload(Campus.institution))


class GroupAdmin(ModelView, model=Group):
    name = "Group"
    name_plural = "Groups"
    icon = "fa-solid fa-users"
    category=category
    
    column_list = [Group.id, Group.name, Group.created_at]
    column_searchable_list = [Group.name]

def register_account_admin(admin):
    admin.add_view(UserAdmin)
    admin.add_view(GroupAdmin)