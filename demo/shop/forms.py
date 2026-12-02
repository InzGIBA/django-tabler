"""Forms of the demo: model forms with the library widgets and dialogs for actions."""

from crispy_forms.helper import FormHelper
from crispy_forms.layout import Fieldset, Layout
from django import forms
from django.utils.translation import gettext_lazy as _

from shop.models import Category, Order, Product, Ticket
from tabler.contrib.forms.widgets import ArrayWidget, WysiwygWidget
from tabler.forms import BaseDialogForm
from tabler.layout import Button, FieldsetSubheader, Hr, Submit
from tabler.widgets import (
    TablerAdminCheckboxSelectMultipleWidget,
    TablerAdminColorInputWidget,
    TablerAdminDateWidget,
    TablerAdminEmailInputWidget,
    TablerAdminExpandableTextareaWidget,
    TablerAdminFileFieldWidget,
    TablerAdminImageFieldWidget,
    TablerAdminIntegerFieldWidget,
    TablerAdminMoneyWidget,
    TablerAdminRadioSelectWidget,
    TablerAdminSelect2Widget,
    TablerAdminSelectWidget,
    TablerAdminSplitDateTimeWidget,
    TablerAdminTextareaWidget,
    TablerAdminTextInputWidget,
    TablerAdminTimeWidget,
    TablerAdminURLInputWidget,
    TablerBooleanSwitchWidget,
    TablerBooleanWidget,
)


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = "__all__"
        widgets = {
            "number": TablerAdminTextInputWidget,
            "status": TablerAdminSelectWidget,
        }


class TicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = "__all__"
        widgets = {
            "status": TablerAdminSelectWidget,
        }


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = "__all__"
        widgets = {
            "name": TablerAdminTextInputWidget,
            "status": TablerAdminSelectWidget,
            "category": TablerAdminSelectWidget,
            "color": TablerAdminColorInputWidget,
            "image": TablerAdminImageFieldWidget,
            "instructions": TablerAdminFileFieldWidget,
            "description": WysiwygWidget,
            "labels": ArrayWidget,
            "released_at": TablerAdminDateWidget,
            "discontinued_at": TablerAdminSplitDateTimeWidget,
            "is_active": TablerBooleanSwitchWidget,
        }
        help_texts = {
            "labels": _(
                "Add item creates a new label, use the arrows to reorder them."
            ),
            "restock_note": _("Shown only when the status is “Out of stock”."),
        }


class ConfirmDialogForm(BaseDialogForm):
    confirm = forms.CharField(
        label=_("Type 'CONFIRM' to proceed"),
        widget=TablerAdminTextInputWidget,
    )
    notify_customer = forms.BooleanField(
        label=_("Notify customer"),
        required=False,
        widget=TablerBooleanSwitchWidget,
    )

    def clean_confirm(self):
        if self.cleaned_data["confirm"] != "CONFIRM":
            raise forms.ValidationError(_("You must confirm to proceed."))

        return self.cleaned_data["confirm"]


######################################################################
# django-crispy-forms pages
######################################################################


class ContactForm(forms.Form):
    """All the widgets of the library in one form, used by the vertical and horizontal pages."""

    name = forms.CharField(label=_("Name"), widget=TablerAdminTextInputWidget)
    email = forms.EmailField(label=_("Email"), widget=TablerAdminEmailInputWidget)
    age = forms.IntegerField(
        label=_("Age"),
        min_value=18,
        max_value=120,
        widget=TablerAdminIntegerFieldWidget,
    )
    url = forms.URLField(label=_("URL"), widget=TablerAdminURLInputWidget)
    salary = forms.DecimalField(
        label=_("Salary"),
        help_text=_("Enter your salary"),
        widget=TablerAdminMoneyWidget,
    )
    title = forms.CharField(
        label=_("Title"), widget=TablerAdminExpandableTextareaWidget
    )
    message = forms.CharField(label=_("Message"), widget=TablerAdminTextareaWidget)
    subscribe = forms.BooleanField(
        label=_("Subscribe to newsletter"),
        required=False,
        initial=True,
        help_text=_("Toggle to receive our newsletter with updates and offers"),
        widget=TablerBooleanSwitchWidget,
    )
    notifications = forms.BooleanField(
        label=_("Receive notifications"),
        required=False,
        initial=False,
        help_text=_("Toggle to receive notifications about your inquiry status"),
        widget=TablerBooleanWidget,
    )
    department = forms.ChoiceField(
        label=_("Department"),
        choices=[
            ("sales", _("Sales")),
            ("marketing", _("Marketing")),
            ("development", _("Development")),
            ("hr", _("Human Resources")),
            ("other", _("Other")),
        ],
        help_text=_("Select the department to contact"),
        widget=TablerAdminRadioSelectWidget,
    )
    category = forms.MultipleChoiceField(
        label=_("Category"),
        choices=[
            ("general", _("General Inquiry")),
            ("support", _("Technical Support")),
            ("feedback", _("Feedback")),
            ("other", _("Other")),
        ],
        help_text=_("Select the category of your message"),
        widget=TablerAdminCheckboxSelectMultipleWidget,
    )
    priority = forms.TypedChoiceField(
        label=_("Priority"),
        choices=[(1, _("Low")), (2, _("Medium")), (3, _("High"))],
        coerce=int,
        initial=2,
        help_text=_("Select the priority of your message"),
        widget=TablerAdminSelect2Widget,
    )
    date = forms.DateField(label=_("Date"), widget=TablerAdminDateWidget)
    time = forms.TimeField(label=_("Time"), widget=TablerAdminTimeWidget)
    datetime = forms.SplitDateTimeField(
        label=_("Date and Time"),
        widget=TablerAdminSplitDateTimeWidget,
    )
    file = forms.FileField(label=_("File"), widget=TablerAdminFileFieldWidget)
    image = forms.ImageField(label=_("Image"), widget=TablerAdminImageFieldWidget)

    def __init__(self, *args, orientation: str = "vertical", **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = ContactFormHelper(orientation)


class ContactFormHelper(FormHelper):
    def __init__(self, orientation: str = "vertical") -> None:
        super().__init__()
        # Without a custom template crispy renders `tabler_crispy/whole_uni_form.html`: the form tag with the fields and buttons.
        self.form_tag = True
        self.form_method = "POST"
        self.form_show_errors = True
        self.attrs = {"novalidate": "novalidate"}

        if orientation == "horizontal":
            self.form_class = "form-horizontal"

        self.add_input(Submit("submit", _("Submit")))

        if orientation == "horizontal":
            self.add_input(Submit("submit", _("Submit 2")))
            self.add_input(Button("submit", _("Submit 3"), css_class="btn-danger"))

        self.layout = Layout(
            Fieldset(
                _("Custom %s form") % orientation,
                "name",
                "email",
                "age",
                "url",
                "salary",
                FieldsetSubheader(_("Another header")),
                "title",
                "message",
                "subscribe",
                css_class="mb-4",
            ),
            Hr(),
            Fieldset(
                _("Another %s form") % orientation,
                "subscribe",
                "notifications",
                "department",
                "category",
                "priority",
                "date",
                "time",
                "datetime",
                "file",
                "image",
                css_class="mb-4",
            ),
        )


class ContactFormsetHelper(FormHelper):
    def __init__(self) -> None:
        super().__init__()
        self.template = "tabler_crispy/layout/table_inline_formset.html"
        self.form_tag = True
        self.form_method = "POST"
        self.form_id = "category-formset"
        self.form_add = True
        self.form_show_labels = False
        self.add_input(Submit("submit", _("Submit")))
        self.add_input(
            Button("submit", _("Another submit"), css_class="btn-outline-primary")
        )


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name", "slug", "is_active"]
        widgets = {
            "name": TablerAdminTextInputWidget,
            "slug": TablerAdminTextInputWidget,
            "is_active": TablerBooleanSwitchWidget,
        }
