from django.db import models


class Cat(models.Model):
    name = models.CharField(max_length=50)
    color = models.CharField(max_length=50)
    birth_year = models.IntegerField()

    def __str__(self):
        return self.name
