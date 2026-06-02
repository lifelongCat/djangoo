from typing import Any

from django.contrib import messages
from django.contrib.auth.mixins import UserPassesTestMixin
from django.contrib.auth.views import LoginView
from django.db.models import Q
from django.shortcuts import render  # noqa: F401
from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView, UpdateView

from .forms import ProductForm, LoginForm
from .models import Product, Supplier


class UserLoginView(LoginView):
    template_name = "core/login.html"
    form_class = LoginForm


class ProductListView(ListView):
    model = Product
    template_name = "core/product_list.html"
    context_object_name = "products"

    def get_queryset(self):
        queryset = Product.objects.all().select_related("supplier")
        search_query = self.request.GET.get("search", "")
        if search_query:
            queryset = queryset.filter(
                Q(name__icontains=search_query)
                | Q(description__icontains=search_query)
                | Q(manufacturer__icontains=search_query)
                | Q(category__icontains=search_query)
            )
        supplier_id = self.request.GET.get("supplier", "")
        if supplier_id and supplier_id != "all":
            queryset = queryset.filter(supplier_id=supplier_id)
        sort = self.request.GET.get("sort", "")
        if sort == "asc":
            queryset = queryset.order_by("quantity")
        elif sort == "desc":
            queryset = queryset.order_by("-quantity")
        return queryset

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context["suppliers"] = Supplier.objects.all()
        context["current_search"] = self.request.GET.get("search", "")
        context["current_supplier"] = self.request.GET.get("supplier", "")
        context["current_sort"] = self.request.GET.get("sort", "")

        return context


class AdminRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return (
            self.request.user.is_authenticated
            and self.request.user.role
            and self.request.user.role.name == "Администратор"
        )


class ProductCreateUpdateMixin:
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["all_suppliers"] = Supplier.objects.all()
        return context


class ProductCreateView(AdminRequiredMixin, ProductCreateUpdateMixin, CreateView):
    model = Product
    form_class = ProductForm
    template_name = "core/product_form.html"
    success_url = reverse_lazy("product_list")

    def form_valid(self, form):
        messages.success(self.request, "Товар успешно добавлен")
        return super().form_valid(form)


class ProductUpdateView(AdminRequiredMixin, ProductCreateUpdateMixin, UpdateView):
    model = Product
    form_class = ProductForm
    template_name = "core/product_form.html"
    success_url = reverse_lazy("product_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["is_edit"] = True
        return context

    def form_valid(self, form):
        messages.success(self.request, "Товар успешно обновлен")
        return super().form_valid(form)

#
# class ProductDeleteView(AdminRequiredMixin, View):
#     def post(self, request, pk):
#         product = get_object_or_404(Product, pk=pk)
#         try:
#             if product.photo:
#                 product.photo.delete(save=False)
#             product.delete()
#             messages.success(request, f"Товар «{product.name}» успешно удалён")
#         except ProtectedError:
#             messages.error(
#                 request,
#                 f"Невозможно удалить товар «{product.name}»: он используется в заказах. "
#                 "Сначала удалите связанные заказы.",
#             )
#         return redirect("product_list")
#
#
# class OrderListView(ManagerOrAdminMixin, ListView):
#     model = Order
#     template_name = "core/order_list.html"
#     context_object_name = "orders"
#
#     def get_queryset(self):
#         return (
#             Order.objects.all()
#             .select_related("pickup_point", "user")
#             .prefetch_related("items__product")
#             .order_by("-id")
#         )
#
#
# class OrderCreateView(AdminRequiredMixin, CreateView):
#     model = Order
#     form_class = OrderForm
#     template_name = "core/order_form.html"
#     success_url = reverse_lazy("order_list")
#
#     def get(self, request, *args, **kwargs):
#         self.object = None
#         form = self.get_form()
#         item_formset = OrderItemFormSet()
#         max_id = Order.objects.aggregate(Max("id"))["id__max"] or 0
#         return self.render_to_response(
#             self.get_context_data(form=form, item_formset=item_formset, next_id=max_id + 1)
#         )
#
#     def post(self, request, *args, **kwargs):
#         self.object = None
#         form = self.get_form()
#         item_formset = OrderItemFormSet(request.POST)
#         if form.is_valid() and item_formset.is_valid():
#             self.object = form.save()
#             item_formset.instance = self.object
#             item_formset.save()
#             messages.success(request, "Заказ успешно добавлен")
#             return redirect(self.success_url)
#         return self.render_to_response(
#             self.get_context_data(form=form, item_formset=item_formset)
#         )
#
#
# class OrderUpdateView(AdminRequiredMixin, UpdateView):
#     model = Order
#     form_class = OrderForm
#     template_name = "core/order_form.html"
#     success_url = reverse_lazy("order_list")
#
#     def get(self, request, *args, **kwargs):
#         self.object = self.get_object()
#         form = self.get_form()
#         item_formset = OrderItemFormSet(instance=self.object)
#         return self.render_to_response(
#             self.get_context_data(form=form, item_formset=item_formset, is_edit=True)
#         )
#
#     def post(self, request, *args, **kwargs):
#         self.object = self.get_object()
#         form = self.get_form()
#         item_formset = OrderItemFormSet(request.POST, instance=self.object)
#         if form.is_valid() and item_formset.is_valid():
#             form.save()
#             item_formset.save()
#             messages.success(request, "Заказ успешно обновлён")
#             return redirect(self.success_url)
#         return self.render_to_response(
#             self.get_context_data(form=form, item_formset=item_formset, is_edit=True)
#         )
#
#
# class OrderDeleteView(AdminRequiredMixin, View):
#     def post(self, request, pk):
#         order = get_object_or_404(Order, pk=pk)
#         order_id = order.id
#         order.delete()
#         messages.success(request, f"Заказ №{order_id} успешно удалён")
#         return redirect("order_list")
