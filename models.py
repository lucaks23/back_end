from django.db import models
from django.core.validators import MinValueValidator, RegexValidator
from django.utils import timezone

class Tutor(models.Model):
    nombre = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    telefono = models.CharField(
        max_length=15,
    validators = [RegexValidator(r'^\d+$', 'El telefono solo debe contener números')]
    )

    def __str__(self):
        return self.nombre
    
class Mascota(models.Model):
    ESPECIE_CHOICE = [
        ("perro", "Perro"),
        ("gato", "Gato"),
        ("otro", "otro"),
    ]
    tutor = models.ForeignKey(Tutor, on_delete=models.CASCADE, related_name="mascotas")
    nombre = models.CharField(max_length=100)
    especie = models.CharField(max_length=10, choices=ESPECIE_CHOICE)
    fecha_nacimiento = models.DateField()

    def clean(self):
        if self.fecha_nacimiento > timezone.now().date():
            raise ValueError("La fecha de nacimiento no puede ser futura")
        
    def __str__(self):
        return f"{self.nombre} ({self.especie})"
        
class Servicio(models.Model):
    TIPO_CHOICE = [
        ("consulta", "Consulta"),
        ("vacuna", "Vacuna"),
        ("procedimiento", "Procedimiento"),
    ]
    nombre = models.CharField(max_length=100, unique=True)
    precio_base = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICE)

    def __str__(self):
        return f"{self.nombre} (${self.precio_base})"

class Atencion(models.Model):
    ESTADO_CHOICE = [
        ("abierta", "Abierta"),
        ("pagada", "Pagada"),
        ("anulada", "Anulada"),
    ]
    mascota = models.ForeignKey(Mascota, on_delete=models.CASCADE, related_name="atenciones")
    fecha = models.DateField(default=timezone.now)
    estado = models.CharField(max_length=10, choices=ESTADO_CHOICE)
    monto_total = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def actualizar_monto_total(self):
        total = sum([d.monto_linea for d in self.detalles.all()])
        self.monto_total = total
        self.save()

    def __str__(self):
        return f"Atención de {self.mascota.nombre} - {self.fecha}"
        
class DetalleAtencion(models.Model):
    atencion = models.ForeignKey(Atencion, on_delete=models.CASCADE, related_name="detalles")
    servicio = models.ForeignKey(Servicio, on_delete=models.CASCADE)
    cantidad = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    monto_linea = models.DecimalField(max_digits=10, decimal_places=2, editable=False)

    def save(self, *args, **kwargs):
        self.precio_unitario = self.servicio.precio_base
        self.monto_linea = self.cantidad * self.precio_unitario
        super().save(*args, **kwargs)
        self.atencion.actualizar_monto_total()

    def __str__(self):
        return f"{self.cantidad} x {self.servicio.nombre}"
        
# Create your models here.
