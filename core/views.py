"""Public pages: the landing page and how CampusCart works."""

from django.views.generic import TemplateView


class HomeView(TemplateView):
    template_name = "core/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Filled in by the catalog once listings exist.
        context.setdefault("latest_listings", [])
        context.setdefault("categories", [])
        return context


class HowItWorksView(TemplateView):
    template_name = "core/how_it_works.html"
