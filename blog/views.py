from django.views.generic import ListView
from django.db.models import Q
from django.utils.http import urlencode
from .models import Post, Category

class PostListView(ListView):
    model = Post
    template_name = "blog/post_list.html"
    context_object_name = "posts"
    paginate_by = 5

    def get_queryset(self):
        qs = Post.objects.select_related("category").all()
        q = self.request.GET.get("q", "").strip()
        category = self.request.GET.get("category", "").strip()

        if q:
            qs = qs.filter(Q(title__icontains=q) | Q(content__icontains=q))

        if category:
            qs = qs.filter(Q(category__name__iexact=category))

        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["q"] = self.request.GET.get("q", "").strip()
        ctx["selected_category"] = self.request.GET.get("category", "").strip()
        ctx["categories"] = Category.objects.order_by("name")

        # Build querystring without "page" so pagination links preserve filters/search
        params = self.request.GET.copy()
        params.pop("page", None)
        ctx["querystring"] = f"&{urlencode(params)}" if params else ""
        return ctx
