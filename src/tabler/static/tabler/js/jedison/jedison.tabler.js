class ThemeTabler extends Jedison.Theme {
	constructor(formClasses = null) {
		super();

		this.formClasses = formClasses;
		this.buttonClasses = ["btn", "btn-primary", "btn-sm"];
	}

	getMultipleControl(config = {}) {
		const multipleControl = super.getMultipleControl(config);
		const { container } = multipleControl;

		container.classList.add(
			...["d-flex", "flex-column", "gap-3", "form-widget-input", "w-100"],
		);

		return multipleControl;
	}

	getAddPropertyButton(config) {
		const btn = super.getAddPropertyButton(config);
		btn.classList.add(...this.buttonClasses, "w-100");
		return btn;
	}

	getLabel(config) {
		const labelObj = super.getLabel(config);
		this.addCssClasses(labelObj.label, "label");

		return labelObj;
	}

	getInputControl(config) {
		const control = super.getInputControl(config);
		const { input, container, messages, description } = control;
		this.addCssClasses(input, "text_input");

		container.classList.add("position-relative");
		container.appendChild(messages);
		container.appendChild(description);
		return control;
	}

	getSelectControl(config) {
		const control = super.getSelectControl(config);
		const { input, container, messages, description } = control;

		this.addCssClasses(input, "select");

		container.classList.add("position-relative", "select-wrapper");
		container.appendChild(messages);
		container.appendChild(description);
		return control;
	}

	getTextareaControl(config) {
		const control = super.getTextareaControl(config);
		const { input, container, messages, description } = control;

		this.addCssClasses(input, "textarea");

		container.classList.add("position-relative");
		container.appendChild(messages);
		container.appendChild(description);
		return control;
	}

	getCheckboxControl(config) {
		const control = super.getCheckboxControl(config);
		const { container, formGroup, input, description, messages } = control;

		formGroup.classList.add("form-check", "d-flex", "align-items-center", "gap-2");

		this.addCssClasses(input, "checkbox");

		container.appendChild(messages);
		container.appendChild(description);
		return control;
	}

	getErrorFeedback(config) {
		const html = document.createElement("div");

		html.classList.add("jedi-error-message");
		html.textContent = config.message;

		return html;
	}

	addCssClasses(el, name) {
		this.formClasses[name].split(/\s+/).forEach((cls) => {
			if (cls) el.classList.add(cls);
		});

		return el;
	}
}
