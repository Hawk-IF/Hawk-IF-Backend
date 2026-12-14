from sqladmin import ModelView

from api.integrations.models import IntegrationClient

category = "Integrations"

class IntegrationClientAdmin(ModelView,model=IntegrationClient):
    column_list = [IntegrationClient.id , IntegrationClient.name , IntegrationClient.is_active]
    column_searchable_list = [IntegrationClient.id , IntegrationClient.name , IntegrationClient.is_active]
    category=category
    form_edit_rules = [
        "is_active","name","campus"
    ]

def register_integration_admin(admin):
    admin.add_view(IntegrationClientAdmin)