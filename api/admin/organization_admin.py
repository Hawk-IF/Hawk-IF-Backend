from sqladmin import ModelView
from sqlalchemy.orm import selectinload
from sqlmodel import select

from api.organization.models import Campus, Floor, Institution, Section

category = "Organization"


class InstitutionAdmin(ModelView, model=Institution):
    name = "Institution"
    name_plural = "Institutions"
    icon = "fa-solid fa-building-columns"
    category = category
    
    column_list = [Institution.id, Institution.name, Institution.acronym]
    column_searchable_list = [Institution.name, Institution.acronym]
    column_formatters_detail = {
        Institution.campuses : lambda model , table : [f"{model.acronym} - {campus.name}" for campus in model.campuses ]
    }

class CampusAdmin(ModelView, model=Campus):
    name = "Campus"
    name_plural = "Campuses"
    icon = "fa-solid fa-school"
    category = category
    
    column_list = [Campus.id, Campus.name, Campus.acronym, Campus.institution]
    column_searchable_list = [Campus.name, Campus.acronym]
    

class SectionAdmin(ModelView, model=Section):
    name = "Section"
    name_plural = "Sections"
    icon = "fa-solid fa-layer-group"
    category = category
    
    column_list = [Section.id, Section.name, Section.campus]
    column_searchable_list = [Section.name , Section.campus_id , Section.id]
    
    column_formatters = {
        Section.campus : lambda model , table :f"{model.campus.institution.acronym} - {model.campus.name}"
    }
    
    column_formatters_detail = {
        Section.campus : lambda model , table :f"{model.campus.institution.acronym} - {model.campus.name}"
    }
    
    def list_query(self, request):
        return select(self.model).options(selectinload(Section.campus).selectinload(Campus.institution))
    
    def details_query(self, request):
        query = super().details_query(request)
        return query.options(selectinload(Section.campus).selectinload(Campus.institution))
    
class FloorAdmin(ModelView, model=Floor):
    name = "Floor"
    name_plural = "Floors"
    icon = "fa-solid fa-stairs"
    category = category
    
    column_list = [Floor.id, Floor.number, Floor.section_id]
    column_searchable_list = [Floor.number , Floor.section_id]



def register_organization_admin(admin):
    admin.add_view(InstitutionAdmin)
    admin.add_view(CampusAdmin)
    admin.add_view(SectionAdmin)
    admin.add_view(FloorAdmin)