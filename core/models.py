from PIL import Image
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator
from django.db import models


class Role(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name='Название')

    def __str__(self) -> str:
        return self.name


class User(AbstractUser):
    role = models.ForeignKey(Role, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Роль')
    full_name = models.CharField(max_length=255, verbose_name='ФИО')


class PickupPoint(models.Model):
    address = models.TextField(verbose_name='Адрес')

    def __str__(self) -> str:
        return self.address[:50]


class Manufacturer(models.Model):
    name = models.CharField(max_length=200, unique=True, verbose_name='Название')

    def __str__(self) -> str:
        return self.name


class Supplier(models.Model):
    name = models.CharField(max_length=200, unique=True, verbose_name='Название')

    def __str__(self) -> str:
        return self.name


class Category(models.Model):
    name = models.CharField(max_length=200, unique=True, verbose_name='Название')

    def __str__(self) -> str:
        return self.name


class Product(models.Model):
    article = models.CharField(max_length=50, unique=True, verbose_name='Артикул')
    name = models.CharField(max_length=255, verbose_name='Название')
    unit = models.CharField(max_length=20, verbose_name='Единица измерения', default='шт.') # ENUM!!
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Цена')
    manufacturer = models.ForeignKey(Manufacturer, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Производитель')
    supplier = models.ForeignKey(Supplier, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Поставщик')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Категория')
    discount = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='Скидка')
    quantity = models.IntegerField(validators=[MinValueValidator(0, message="Количество товара на складе не может быть меньше 0")], default=0, verbose_name='Количество на складе')
    description = models.TextField(verbose_name='Описание')
    photo = models.ImageField(upload_to='products/', null=True, blank=True, verbose_name='Фото??')

    def save(self, *args, **kwargs):
        try:
            this = Product.objects.get(id=self.id)
            if this.photo and self.photo and this.photo != self.photo:
                this.photo.delete(save=False)
        except Exception:
            pass
        super().save(*args, **kwargs)
        if self.photo:
            try:
                img = Image.open(self.photo.path)
                img = img.resize((300, 200))
                img.save(self.photo.path)
            except Exception:
                pass

    @property
    def final_price(self):
        return self.price * (1 - self.discount / 100) if self.discount else self.price


class Order(models.Model):
    order_date = models.DateTimeField(auto_now_add=True, verbose_name='Дата заказа')
    delivery_date = models.DateTimeField(verbose_name='Дата доставки')
    pickup_point = models.ForeignKey(PickupPoint, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Пункт выдачи')
    pickup_code = models.IntegerField(validators=[MinValueValidator(0, message="Код выдачи не может быть меньше 0")], verbose_name='Код выдачи')
    status = models.CharField(max_length=50, default='Новый', verbose_name='Статус') # ENUM??
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE, verbose_name='Заказ')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='Товар')
    count = models.IntegerField(validators=[MinValueValidator(0, message="Товаров в заказе не может быть меньше 0")], verbose_name='Количество')
