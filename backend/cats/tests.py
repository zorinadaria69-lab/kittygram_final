from django.test import TestCase

from .models import Cat


class CatModelTest(TestCase):
    def test_create_cat(self):
        cat = Cat.objects.create(name="Murka", color="white", birth_year=2020)
        self.assertEqual(str(cat), "Murka")
