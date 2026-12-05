
from rest_framework import serializers
from academico.models import (
    Curso,
    Estudiante,
    Asignatura,
    Docente,
    Calificacion,
    HorarioClase,
    Asistencia,
)


class CursoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Curso
        fields = '__all__'


class EstudianteSerializer(serializers.ModelSerializer):
    curso_nombre = serializers.StringRelatedField(
        source='curso',
        read_only=True
    )

    class Meta:
        model = Estudiante
        fields = '__all__'


class AsignaturaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Asignatura
        fields = '__all__'


class DocenteSerializer(serializers.ModelSerializer):
    asignaturas_nombres = serializers.StringRelatedField(
        source='asignaturas',
        many=True,
        read_only=True
    )

    class Meta:
        model = Docente
        fields = '__all__'


class CalificacionSerializer(serializers.ModelSerializer):
    estudiante_nombre = serializers.StringRelatedField(
        source='estudiante',
        read_only=True
    )

    asignatura_nombre = serializers.StringRelatedField(
        source='asignatura',
        read_only=True
    )

    class Meta:
        model = Calificacion
        fields = '__all__'


class HorarioClaseSerializer(serializers.ModelSerializer):
    curso_nombre = serializers.StringRelatedField(
        source='curso',
        read_only=True
    )

    asignatura_nombre = serializers.StringRelatedField(
        source='asignatura',
        read_only=True
    )

    docente_nombre = serializers.StringRelatedField(
        source='docente',
        read_only=True
    )

    class Meta:
        model = HorarioClase
        fields = '__all__'

    def validate(self, attrs):
        instancia = self.instance

        curso = attrs.get(
            'curso',
            instancia.curso if instancia else None
        )

        asignatura = attrs.get(
            'asignatura',
            instancia.asignatura if instancia else None
        )

        docente = attrs.get(
            'docente',
            instancia.docente if instancia else None
        )

        if curso and asignatura:
            if not curso.asignaturas.filter(
                pk=asignatura.pk
            ).exists():
                raise serializers.ValidationError({
                    'asignatura':
                    'La asignatura no pertenece a este curso.'
                })

        if docente and asignatura:
            if not docente.asignaturas.filter(
                pk=asignatura.pk
            ).exists():
                raise serializers.ValidationError({
                    'docente':
                    'El docente no tiene asignada esta asignatura.'
                })

        return attrs

class AsistenciaSerializer(serializers.ModelSerializer):
    estudiante_nombre = serializers.StringRelatedField(source='estudiante', read_only=True)
    docente_nombre = serializers.StringRelatedField(source='docente', read_only=True)

    class Meta:
        model = Asistencia
        fields = '__all__'