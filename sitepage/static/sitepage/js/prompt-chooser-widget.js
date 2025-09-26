window.addEventListener("load", (event) => {
    window.isReadyToRenderPromptChooserWidget = true;
});

function PromptChooserWidget(id, initialState, opts) {
    /*
    id = the ID of the HTML element where chooser behaviour should be attached
    opts = dictionary of configuration options, which may include:
        modalWorkflowResponseName = the response identifier returned by the modal workflow to
            indicate that an item has been chosen. Defaults to 'chosen'.
    */

    opts = opts || {};
    var self = this;

    this.id = id;
    this.chooserElement = $(`#${id}-chooser`);
    this.appContainer = $(`#${id}-chooser .vueApp`)[0]
    this.inputElement = $('#' + id);
    this.chooseButton = $('.action-choose', this.chooserElement);
    this.idForLabel = null;
    this.baseModalURL = opts.modalURL || this.chooserElement.data('choose-modal-url');

    var blockHiddenInputName = this.id.replace('value-prompt', 'id');
    this.blockId = $(`input[name="${blockHiddenInputName}"]`)[0].value;

    this.modalResponses = {};
    this.modalResponses[opts.modalWorkflowResponseName || 'chosen'] = function(data) {
        self.setStateFromModalData(data);
    };

    this.chooseButton.on('click', function() {
        self.choosePrompt();
    })

    // attach a reference to this widget object onto the root element of the chooser
    this.chooserElement.get(0).widget = this;

    const { createApp, reactive } = Vue;
    const pageIdPattern = /\/pages\/(?<pageId>\d\d)/g
    const pageId = pageIdPattern.exec(location.pathname).groups.pageId;

    this.store = reactive({
        id: id,
        blockId: this.blockId,
        prompt_for_headline: '',
        prompt_for_body: '',
        variables: [],
        showModal: false,
        generatedContent: [],
        generatingError: null,
        inputValidationClass: '',
        contentLogId: null,
        appliedContentLogId: null,
        toApply: false,
        isRequestingGeneration: false,
    });

    this.vueApp = createApp({ 
        data: () => { return { store: this.store, } },
        methods: {
            onChoosePrompt: this.choosePrompt.bind(this),
            onShowGeneration: this.showGeneration.bind(this),
            onChangedVariables: this.validateVariables.bind(this),
            onViewContent: this.viewContent.bind(this),
            onApplyContent: this.applyContent.bind(this),
        },
        mounted: function() { 
            console.log('Vue app is mounted.'); 
        },
        components: {
            VueFinalModal: VueFinalModal.VueFinalModal,
            ModalsContainer: VueFinalModal.ModalsContainer,
        },
    });
    // Delimiters changed to ES6 template string style
    this.vueApp.config.compilerOptions.delimiters = ['${', '}']
}

PromptChooserWidget.prototype.getModalURL = function() {
    return this.baseModalURL;
};

PromptChooserWidget.prototype.getModalURLParams = function() {
    return {};
};

PromptChooserWidget.prototype.setStateFromModalData = function(data) {
    this.setState({
        'value': data.id,
        'title': data.string,
        'prompt_for_headline': data.prompt_for_headline,
        'prompt_for_body': data.prompt_for_body,
        'edit_item_url': data.edit_link
    });
}

PromptChooserWidget.prototype.setState = function(newState) {
    if (newState && newState.value !== null && newState.value !== '') {
        this.inputElement.val(newState.value);
        this.chooserElement.removeClass('blank');

        const { prompt_for_headline, prompt_for_body } = newState;
        const variables_1 = parseTemplateVariables(prompt_for_headline)
        const variables_2 = parseTemplateVariables(prompt_for_body)
        const variables = [ ...variables_1, ...variables_2 ]
            .reduce((acc, curr) => {
                acc[curr] = ''
                return acc;
            }, {});

        this.store.templateId = newState.value;
        this.store.prompt_for_headline = prompt_for_headline;
        this.store.prompt_for_body = prompt_for_body;
        this.store.variables = Object.keys(variables).map(variable => [variable, ''] );
        this.store.inputValidationClass = '';
        this.store.contentLogId = null;
        this.store.appliedContentLogId = null;
        this.store.isApplied = false;

    } else {
        this.inputElement.val('');
        this.chooserElement.addClass('blank');
    }
    this.inputElement.trigger('change');
};

PromptChooserWidget.prototype.getValue = function() {
    return this.inputElement.val();
};

PromptChooserWidget.prototype.focus = function() {
    this.chooseButton.focus();
}

PromptChooserWidget.prototype.choosePrompt = function() {
    ModalWorkflow({
        url: this.getModalURL(),
        urlParams: this.getModalURLParams(),
        onload: PROMPT_CHOOSER_MODAL_ONLOAD_HANDLERS,
        responses: this.modalResponses
    });
}

PromptChooserWidget.prototype.checkIfVariablesEmmpty = function() {
    return this.store.variables.reduce((accumulator, currentValue) => {
        let val = String(currentValue[1]).trim();
        return accumulator || !val;
    }, false);
}

PromptChooserWidget.prototype.validateVariables = function() {
    const IS_INVALID_STR = 'is-invalid';
    const IS_VALID_STR = 'is-valid';
    this.store.inputValidationClass = this.checkIfVariablesEmmpty()
        ? IS_INVALID_STR: IS_VALID_STR
}

PromptChooserWidget.prototype.prepareRequestData = function() {
    const csrftoken = getCookie('csrftoken');
    const pageIdPattern = /\/pages\/(?<pageId>\d\d)/g
    const pageId = parseInt(pageIdPattern.exec(location.pathname).groups.pageId);

    return { csrftoken, pageId }
}

PromptChooserWidget.prototype.requestGeneratingContent = function(contentLogId, isApplied) {
    if (this.store.isRequestingGeneration) {
        return;
    }
    this.store.isRequestingGeneration = true;
    
    const self = this;

    const { csrftoken, pageId } = this.prepareRequestData();
    const url = '/KmYBqSeso0Upz0b5/api/askgpt/';
    const data = {
        blockId: this.store.blockId,
        pageId: pageId,
        templateId: this.store.templateId,
        prompt_for_headline: this.store.prompt_for_headline,
        prompt_for_body: this.store.prompt_for_body,
        variables: this.store.variables.map(v => [v[0], v[1]]),
        contentLogId: contentLogId,
        isApplied: isApplied,
    }
    axios.post(url, data, { headers: {'X-CSRFToken': csrftoken}, timeout: 120000 })
        .then((response) => {
            const data = response.data;

            self.store.generatingError = null;
            self.store.generatedContent = data.result;
            if (data.variables) {
                self.store.variables = data.variables;
            }

            self.store.isApplied = data.isApplied;
            if (data.isApplied) {
                self.store.appliedContentLogId = data.logId;
            }

            self.store.contentLogId = data.logId;
            self.store.toApply = self.determineIfApplied();
        })
        .catch((error) => {
            console.log(error);
            if (error.response.data.error) {
                self.store.generatingError = error.response.data.error;
            } else {
                self.store.generatingError = 
                    'Server got error while generating content, please try again.'
            }
        })
        .finally(function () {
            self.store.isRequestingGeneration = false;
            // always executed
        });;
}


PromptChooserWidget.prototype.determineIfApplied = function() {
    return !this.store.isApplied || (this.store.contentLogId !== this.store.appliedContentLogId)
}

PromptChooserWidget.prototype.showGeneration = function() {
    if(this.checkIfVariablesEmmpty()) {
        this.validateVariables();
        return;
    }

    this.store.showModal = true;

    let contentLogId = null;
    let isApplied = null;
    this.requestGeneratingContent(contentLogId, isApplied); 
}

PromptChooserWidget.prototype.viewContent = function() {
    this.store.showModal = true;

    let contentLogId = this.store.appliedContentLogId;
    let isApplied = null;
    this.requestGeneratingContent(contentLogId, isApplied); 
}

PromptChooserWidget.prototype.applyContent = function() {
    const { csrftoken, pageId } = this.prepareRequestData();
    const url = '/KmYBqSeso0Upz0b5/api/apply-generated-content-log/';
    const data = {
        contentLogId: this.store.contentLogId,
        blockId: this.store.blockId,
        pageId: pageId,
    }
    axios.post(url, data, { headers: {'X-CSRFToken': csrftoken} })
        .then((response) => {
            console.log('Applied :', this.store.contentLogId)
            this.store.appliedContentLogId = this.store.contentLogId;
            this.store.isApplied = true;
            this.store.toApply = this.determineIfApplied();
        })
        .catch((error) => {
            console.log(error);
        });
}

function ChooserWidgetFactory(html, opts) {
    this.html = html;
    this.opts = opts;
    this.widgetClass = PromptChooserWidget;
}

ChooserWidgetFactory.prototype.mountVueApp = function(initialState, chooser) {
    chooser.setState(initialState);
    chooser.vueApp.mount(chooser.appContainer);
    if(initialState.value){
        let logId = null;
        let isApplied = true;
        chooser.requestGeneratingContent(logId, isApplied);
    }
}

ChooserWidgetFactory.prototype.render = function(placeholder, name, id, initialState) {
    var html = this.html.replace(/__NAME__/g, name).replace(/__ID__/g, id);
    placeholder.outerHTML = html;

    var chooser = new this.widgetClass(id, this.opts);

    var interval = setInterval(() => {
        if (window.isReadyToRenderPromptChooserWidget) {
            this.mountVueApp(initialState, chooser);
            clearInterval(interval);         
        }
    }, 100);
    
    return chooser;
};

ChooserWidgetFactory.prototype.getModalURLParams = function() {
    return {};
};

ChooserWidgetFactory.prototype.openModal = function(callback, urlParams) {
    var responses = [];
    responses[this.opts.modalWorkflowResponseName || 'chosen'] = callback;

    var fullURLParams = this.getModalURLParams();
    if (urlParams) {
        for (key in urlParams) {
            fullURLParams[key] = urlParams[key];
        }
    }

    ModalWorkflow({
        url: this.opts.modalURL,
        urlParams: fullURLParams,
        onload: PROMPT_CHOOSER_MODAL_ONLOAD_HANDLERS,
        responses: responses
    });
};

ChooserWidgetFactory.prototype.getById = function(id) {
    /* retrieve the widget object corresponding to the given HTML ID */
    return document.getElementById(id + '-chooser').widget;
}

window.SitePageChooserWidgetFactory = ChooserWidgetFactory;

