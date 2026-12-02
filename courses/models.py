from django.db import models


class Grade(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Module(models.Model):
    grade = models.ForeignKey(Grade, on_delete=models.CASCADE, related_name='modules')
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['grade', 'name']
        unique_together = ['grade', 'name']

    def __str__(self):
        return f"{self.grade} - {self.name}"


class SubModule(models.Model):
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='submodules')
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['module', 'name']
        unique_together = ['module', 'name']

    def __str__(self):
        return f"{self.module} - {self.name}"
