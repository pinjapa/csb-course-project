#from django.http import Http404
from django.db.models import F
from django.db import connection
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.views import generic
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views.decorators.http import require_POST
from django.contrib.admin.views.decorators import staff_member_required

from .models import Choice, Question

# Create your views here.
class IndexView(generic.ListView):
    template_name = "polls/index.html"
    context_object_name = "latest_question_list"

    def get_queryset(self):
        """
        Return the last five published questions (not including those set to be
        published in the future).
        """
        return Question.objects.filter(pub_date__lte=timezone.now()).order_by("-pub_date")[:5]

#injection
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        query = self.request.GET.get("polls_search", "").strip()
        context["search_query"] = query
        context["search_results"] = []

        if query:
            table_name = connection.ops.quote_name(Question._meta.db_table)

            with connection.cursor() as cursor:
                cursor.execute(
                    f"SELECT question_text FROM {table_name} "
                    f"WHERE question_text LIKE '%{query}%'"
                )

                context["search_results"] = [
                    row[0] for row in cursor.fetchall()
                ]

        return context

#Fix to sql injection
#     
#    def get_context_data(self, **kwargs):
#        context = super().get_context_data(**kwargs)
#        query = self.request.GET.get("polls_search", "").strip()
#        context["search_query"] = query
#        context["search_results"] = []
#
#        if query:
#            table_name = connection.ops.quote_name(Question._meta.db_table)
#            with connection.cursor() as cursor:
#                cursor.execute(
#                    f"SELECT question_text FROM {table_name} WHERE question_text LIKE %s",
#                    [f"%{query}%"],
#                )
#                context["search_results"] = [row[0] for row in cursor.fetchall()]
#
#        return context

class DetailView(generic.DetailView):
    model = Question
    template_name = "polls/detail.html"
    
    def get_queryset(self):
        """
        Excludes any questions that aren't published yet.
        """
        return Question.objects.filter(pub_date__lte=timezone.now())


@method_decorator(login_required, name="dispatch")
class ResultsView(generic.DetailView):
    model = Question
    template_name = "polls/results.html"



# Your existing voting logic
@login_required
@require_POST
def vote(request, question_id):
    question = get_object_or_404(Question, pk=question_id)

    try:
        selected_choice = question.choice_set.get(
            pk=request.POST.get("choice")
        )
    except Choice.DoesNotExist:
        return render(
            request,
            "polls/detail.html",
            {
                "question": question,
                "error_message": "You didn't select a choice.",
            },
            status=400,
        )

    selected_choice.votes = F("votes") + 1
    selected_choice.save(update_fields=["votes"])
    
    # Always return an HttpResponseRedirect after successfully dealing
    # with POST data. This prevents data from being posted twice if a
    # user hits the Back button.
    return HttpResponseRedirect(
        reverse("polls:results", args=(question.id,))
    )

#fix: broken access control
#@staff_member_required
def admin_results(request, question_id):
    question = get_object_or_404(Question, pk=question_id)

    return render(
        request,
        "polls/admin_results.html",
        {"question": question}
    )


def detail(request, question_id):
    question = get_object_or_404(Question, pk=question_id)
    return render(request, "polls/detail.html", {"question": question})