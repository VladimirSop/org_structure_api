from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Department, Employee
from .serializers import (
    RecursiveDepartmentSerializer,
    EmployeeSerializer
)


class DepartmentCreateView(APIView):
    def post(self, request):
        serializer = RecursiveDepartmentSerializer(data=request.data)

        if serializer.is_valid():
            department = Department.objects.create(
                name=request.data['name'],
                parent_id=request.data.get('parent_id')
            )

            return Response(
                RecursiveDepartmentSerializer(department).data,
                status=status.HTTP_201_CREATED
            )

        return Response(serializer.errors, status=400)


class EmployeeCreateView(APIView):
    def post(self, request, id):
        department = get_object_or_404(Department, id=id)

        employee = Employee.objects.create(
            department=department,
            full_name=request.data['full_name'],
            position=request.data['position'],
            hired_at=request.data.get('hired_at')
        )

        return Response(
            EmployeeSerializer(employee).data,
            status=201
        )


class DepartmentDetailView(APIView):
    def get(self, request, id):
        department = get_object_or_404(Department, id=id)

        depth = int(request.GET.get('depth', 1))
        depth = min(depth, 5)

        include_employees = (
            request.GET.get('include_employees', 'true')
            == 'true'
        )

        serializer = RecursiveDepartmentSerializer(
            department,
            context={
                'depth': depth,
                'include_employees': include_employees
            }
        )

        return Response(serializer.data)

    def patch(self, request, id):
        department = get_object_or_404(Department, id=id)

        if 'name' in request.data:
            department.name = request.data['name']

        if 'parent_id' in request.data:
            parent_id = request.data['parent_id']

            if parent_id == department.id:
                return Response(
                    {'error': 'Cannot set self as parent'},
                    status=400
                )

            if parent_id:
                parent = Department.objects.get(id=parent_id)

                current = parent

                while current:
                    if current.id == department.id:
                        return Response(
                            {'error': 'Cycle detected'},
                            status=409
                        )
                    current = current.parent

                department.parent = parent
            else:
                department.parent = None

        department.save()

        return Response(
            RecursiveDepartmentSerializer(department).data
        )

    def delete(self, request, id):
        department = get_object_or_404(Department, id=id)

        mode = request.GET.get('mode')

        if mode == 'cascade':
            department.delete()
            return Response(status=204)

        if mode == 'reassign':
            target_id = request.GET.get(
                'reassign_to_department_id'
            )

            if not target_id:
                return Response(
                    {'error': 'target department required'},
                    status=400
                )

            target_department = get_object_or_404(
                Department,
                id=target_id
            )

            Employee.objects.filter(
                department=department
            ).update(
                department=target_department
            )

            department.delete()

            return Response(status=204)

        return Response(
            {'error': 'invalid mode'},
            status=400
        )