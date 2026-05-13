from django.urls import path

from .views import (
    DepartmentCreateView,
    EmployeeCreateView,
    DepartmentDetailView
)

urlpatterns = [
    path(
        'departments/',
        DepartmentCreateView.as_view()
    ),

    path(
        'departments/<int:id>/',
        DepartmentDetailView.as_view()
    ),

    path(
        'departments/<int:id>/employees/',
        EmployeeCreateView.as_view()
    ),
]