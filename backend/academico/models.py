
from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from django.utils import timezone


# ==========================================
# VALIDACIÓN DE CÉDULA ECUATORIANA
# ==========================================

def validar_cedula_ecuatoriana(valor):
    cedula = str(valor or '').strip()

    if not cedula:
        return

    if len(cedula) != 10 or not cedula.isdigit():
        raise ValidationError(
            'La cédula debe contener exactamente 10 dígitos.'
        )

    provincia = int(cedula[:2])
    tercer_digito = int(cedula[2])

    if not 1 <= provincia <= 24:
        raise ValidationError(
            'El código de provincia de la cédula no es válido.'
        )

    if tercer_digito >= 6:
        raise ValidationError(
            'El tercer dígito de la cédula no es válido.'
        )

    suma = 0

    for posicion in range(9):
        digito = int(cedula[posicion])

        if posicion % 2 == 0:
            digito *= 2

            if digito > 9:
                digito -= 9

        suma += digito

    digito_verificador = (10 - suma % 10) % 10

    if digito_verificador != int(cedula[9]):
        raise ValidationError(
            'La cédula ecuatoriana no es válida.'
        )


# ==========================================
# 1. ASIGNATURAS
# ==========================================

class Asignatura(models.Model):

    nombre = models.CharField(max_length=100, unique=True)

    descripcion = models.TextField(blank=True)

    class Meta:
        ordering = ['nombre']
        verbose_name = 'Asignatura'
        verbose_name_plural = 'Asignaturas'

    def __str__(self):
        return self.nombre


# ==========================================
# 2. CURSOS
# ==========================================

class Curso(models.Model):

    NIVELES = [
        ('8vo', 'Octavo'),
        ('9no', 'Noveno'),
        ('10mo', 'Décimo'),
    ]

    PARALELOS = [
        ('A', 'Paralelo A'),
        ('B', 'Paralelo B'),
    ]

    nivel = models.CharField(
        max_length=4,
        choices=NIVELES
    )

    paralelo = models.CharField(
        max_length=1,
        choices=PARALELOS
    )

    anio_lectivo = models.CharField(
        max_length=9,
        default='2026-2027'
    )

    asignaturas = models.ManyToManyField(
        Asignatura,
        blank=True,
        related_name='cursos'
    )

    class Meta:
        ordering = ['nivel', 'paralelo']

        constraints = [
            models.UniqueConstraint(
                fields=['nivel', 'paralelo', 'anio_lectivo'],
                name='curso_unico_por_anio'
            )
        ]

        verbose_name = 'Curso'
        verbose_name_plural = 'Cursos'

    def __str__(self):
        return f'{self.nivel} {self.paralelo} - {self.anio_lectivo}'


# ==========================================
# 3. ESTUDIANTES
# ==========================================

class Estudiante(models.Model):

    nombres = models.CharField(max_length=100)

    apellidos = models.CharField(max_length=100)

    cedula = models.CharField(
        max_length=10,
        unique=True,
        null=True,
        blank=True,
        validators=[validar_cedula_ecuatoriana],
        verbose_name='Número de cédula'
    )

    curso = models.ForeignKey(
        Curso,
        on_delete=models.PROTECT,
        related_name='estudiantes'
    )

    telefono = models.CharField(
        max_length=15,
        blank=True,
        verbose_name='Número de teléfono'
    )

    correo = models.EmailField(blank=True)

    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ['apellidos', 'nombres']
        verbose_name = 'Estudiante'
        verbose_name_plural = 'Estudiantes'

    def __str__(self):
        return f'{self.apellidos} {self.nombres}'


# ==========================================
# 4. DOCENTES
# ==========================================

class Docente(models.Model):

    nombres = models.CharField(max_length=100)

    apellidos = models.CharField(max_length=100)

    cedula = models.CharField(
        max_length=10,
        unique=True,
        validators=[validar_cedula_ecuatoriana],
        verbose_name='Número de cédula'
    )

    correo = models.EmailField(unique=True)

    telefono = models.CharField(
        max_length=15,
        blank=True
    )

    asignaturas = models.ManyToManyField(
        Asignatura,
        blank=True,
        related_name='docentes'
    )

    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ['apellidos', 'nombres']
        verbose_name = 'Docente'
        verbose_name_plural = 'Docentes'

    def __str__(self):
        return f'{self.apellidos} {self.nombres}'


# ==========================================
# 5. CALIFICACIONES
# ==========================================

class Calificacion(models.Model):

    PERIODOS = [
        ('1', 'Primer trimestre'),
        ('2', 'Segundo trimestre'),
        ('3', 'Tercer trimestre'),
    ]

    TIPOS = [
        ('Tarea', 'Tarea'),
        ('Leccion', 'Lección'),
        ('Proyecto', 'Proyecto'),
        ('Examen', 'Examen'),
        ('Participacion', 'Participación'),
    ]

    estudiante = models.ForeignKey(
        Estudiante,
        on_delete=models.CASCADE,
        related_name='calificaciones'
    )

    asignatura = models.ForeignKey(
        Asignatura,
        on_delete=models.PROTECT,
        related_name='calificaciones'
    )

    periodo = models.CharField(
        max_length=1,
        choices=PERIODOS
    )

    tipo = models.CharField(
        max_length=20,
        choices=TIPOS
    )

    descripcion = models.CharField(
        max_length=200,
        blank=True
    )

    nota = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(10)
        ]
    )

    fecha = models.DateField(
        default=timezone.localdate
    )

    class Meta:
        ordering = ['-fecha']
        verbose_name = 'Calificación'
        verbose_name_plural = 'Calificaciones'

    def __str__(self):
        return f'{self.estudiante} - {self.asignatura}: {self.nota}'


# ==========================================
# 6. HORARIOS DE CLASE
# ==========================================

class HorarioClase(models.Model):

    DIAS = [
        ('Lunes', 'Lunes'),
        ('Martes', 'Martes'),
        ('Miercoles', 'Miércoles'),
        ('Jueves', 'Jueves'),
        ('Viernes', 'Viernes'),
    ]

    SEMANAS = [
        ('Todas', 'Todas las semanas'),
        ('1', 'Semana 1'),
        ('2', 'Semana 2'),
    ]

    curso = models.ForeignKey(
        Curso,
        on_delete=models.CASCADE,
        related_name='horarios'
    )

    asignatura = models.ForeignKey(
        Asignatura,
        on_delete=models.PROTECT,
        related_name='horarios'
    )

    docente = models.ForeignKey(
        Docente,
        on_delete=models.PROTECT,
        related_name='horarios'
    )

    dia = models.CharField(
        max_length=10,
        choices=DIAS
    )

    hora_inicio = models.TimeField()

    hora_fin = models.TimeField()

    semana = models.CharField(
        max_length=5,
        choices=SEMANAS,
        default='Todas'
    )

    es_refuerzo = models.BooleanField(
        default=False,
        verbose_name='Clase de refuerzo'
    )

    class Meta:
        ordering = ['dia', 'hora_inicio']
        verbose_name = 'Horario de clase'
        verbose_name_plural = 'Horarios de clase'

    def clean(self):
        errores = {}

        if self.hora_inicio and self.hora_fin:
            if self.hora_fin <= self.hora_inicio:
                errores['hora_fin'] = (
                    'La hora de finalización debe ser posterior '
                    'a la hora de inicio.'
                )

        if self.curso_id and self.asignatura_id:
            if not self.curso.asignaturas.filter(
                pk=self.asignatura_id
            ).exists():
                errores['asignatura'] = (
                    'Esta asignatura no está asignada al curso.'
                )

        if self.docente_id and self.asignatura_id:
            if not self.docente.asignaturas.filter(
                pk=self.asignatura_id
            ).exists():
                errores['docente'] = (
                    'Este docente no tiene asignada esta asignatura.'
                )

        if (
            self.curso_id
            and self.docente_id
            and self.dia
            and self.hora_inicio
            and self.hora_fin
            and self.hora_fin > self.hora_inicio
        ):
            conflictos = HorarioClase.objects.filter(
                dia=self.dia,
                hora_inicio__lt=self.hora_fin,
                hora_fin__gt=self.hora_inicio
            )

            if self.pk:
                conflictos = conflictos.exclude(pk=self.pk)

            if self.semana != 'Todas':
                conflictos = conflictos.filter(
                    semana__in=['Todas', self.semana]
                )

            if conflictos.filter(
                curso_id=self.curso_id
            ).exists():
                errores['curso'] = (
                    'Este curso ya tiene otra clase en ese horario.'
                )

            if conflictos.filter(
                docente_id=self.docente_id
            ).exists():
                errores['docente'] = (
                    'Este docente ya tiene otra clase en ese horario.'
                )

        if errores:
            raise ValidationError(errores)


# ==========================================
# 7. ASISTENCIA
# ==========================================

class Asistencia(models.Model):

    ESTADOS = [
        ('Presente', 'Presente'),
        ('Ausente', 'Ausente'),
        ('Atrasado', 'Atrasado'),
        ('Justificado', 'Justificado'),
    ]

    estudiante = models.ForeignKey(
        Estudiante,
        on_delete=models.PROTECT,
        related_name='asistencias'
    )

    fecha = models.DateField(
        default=timezone.localdate
    )

    estado = models.CharField(
        max_length=15,
        choices=ESTADOS,
        default='Presente'
    )

    observacion = models.TextField(blank=True)

    docente = models.ForeignKey(
        Docente,
        on_delete=models.PROTECT,
        related_name='asistencias_registradas',
        null=True,
        blank=True
    )

    class Meta:
        ordering = ['-fecha']
        verbose_name = 'Asistencia'
        verbose_name_plural = 'Asistencias'

        constraints = [
            models.UniqueConstraint(
                fields=['estudiante', 'fecha'],
                name='asistencia_unica_por_estudiante_fecha'
            )
        ]

    def __str__(self):
        return f'{self.estudiante} - {self.fecha} - {self.estado}'


# ==========================================
# 8. REPRESENTANTES DE ESTUDIANTES
# ==========================================

class RepresentanteEstudiante(models.Model):

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='estudiantes_representados'
    )

    estudiante = models.ForeignKey(
        Estudiante,
        on_delete=models.CASCADE,
        related_name='representantes'
    )

    relacion = models.CharField(
        max_length=50,
        default='Representante'
    )

    activo = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['usuario', 'estudiante'],
                name='unico_representante_estudiante'
            )
        ]

        verbose_name = 'Representante de estudiante'
        verbose_name_plural = 'Representantes de estudiantes'

    def __str__(self):
        return f'{self.usuario} - {self.estudiante}'
