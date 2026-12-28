var e=async(e,t)=>{let n=e.startsWith(`custom:`)?e.slice(7):`hui-${e}-badge`;return customElements.get(n)||((await t().catch(()=>void 0))?.createBadgeElement({type:e}),await Promise.race([customElements.whenDefined(n),new Promise(e=>setTimeout(e,2e3))])),customElements.get(n)},t=e=>e.stopPropagation(),n=async e=>{await e?.updateComplete,e?.focus()},r=r=>{var i;let{LitElement:a,html:o,css:s,nothing:c,loadTranslations:l,translationKey:u,loadHelpers:d,asBadgeConfig:f,conditionsOf:p,assertConfig:m,sameConfig:h,ALIGNMENTS:g}=r;class _ extends a{constructor(...e){super(...e),this._yaml=!1,this._refused=!1,this._adding={},this._editorRequest=0,this._feeding=!1,this._changingType=!1,this._notABadge=!1,this._conditionsIgnored=!1}setConfig(e){m(e),this._config=e,this._editing!==void 0&&!h(e.badges[this._editing],this._editingSeen)&&this._closeBadge()}willUpdate(e){let t=this.hass;e.has(`hass`)&&t&&t.language!==this._translationsLanguage&&(this._translationsLanguage=t.language,l(t).then(e=>this._localize=e,()=>this._translationsLanguage=void 0))}updated(e){e.has(`hass`)&&this._badgeEditor?.kind===`element`&&(this._badgeEditor.element.hass=this.hass)}render(){return!this.hass||!this._config?c:this._editing===void 0?this._renderList():this._renderBadge(this._editing)}_renderList(){let e=this._config.badges,t=!!customElements.get(`ha-sortable`);return o`
        <ha-form
          .hass=${this.hass}
          .data=${{alignment:this._config.alignment??`start`}}
          .schema=${[{name:`alignment`,selector:{select:{mode:`dropdown`,options:g.map(e=>({value:e,label:this._text(`alignment.${e}`)||e}))}}}]}
          .computeLabel=${e=>this._text(`${e.name}.name`)}
          .computeHelper=${e=>this._text(`${e.name}.description`)}
          @value-changed=${this._alignmentChanged}
        ></ha-form>

        <h3>${this._text(`badges.name`)}</h3>
        ${e.length?o`<ha-sortable
                handle-selector=".handle"
                @item-moved=${this._badgeMoved}
              >
                <div class="badges">
                  ${e.map((e,n)=>this._renderRow(f(e),n,t))}
                </div>
              </ha-sortable>`:o`<p class="hint">${this._text(`badges.empty`)}</p>`}

        <ha-form
          class="add"
          .hass=${this.hass}
          .data=${this._adding}
          .schema=${this._addSchema()}
          .computeLabel=${e=>this._text(`${e.name}.name`)}
          @value-changed=${this._add}
        ></ha-form>
      `}_renderRow(e,t,n){let{primary:r,secondary:i,missing:a}=this._describe(e),s=this._config.badges.length-1;return o`
        <div class="badge ${a?`missing`:``}">
          ${n?o`<div class="handle">
                  <ha-svg-icon .path=${`M21 11H3V9H21V11M21 13H3V15H21V13Z`}></ha-svg-icon>
                </div>`:c}
          <div class="content">
            <span>${r}</span>
            ${i?o`<span class="secondary">${i}</span>`:c}
          </div>
          <ha-icon-button
            class="up"
            .label=${this._text(`move_up`)}
            .path=${`M13,20H11V8L5.5,13.5L4.08,12.08L12,4.16L19.92,12.08L18.5,13.5L13,8V20Z`}
            .disabled=${t===0}
            @click=${()=>this._step(t,-1)}
          ></ha-icon-button>
          <ha-icon-button
            class="down"
            .label=${this._text(`move_down`)}
            .path=${`M11,4H13V16L18.5,10.5L19.92,11.92L12,19.84L4.08,11.92L5.5,10.5L11,16V4Z`}
            .disabled=${t===s}
            @click=${()=>this._step(t,1)}
          ></ha-icon-button>
          <ha-icon-button
            class="edit"
            .label=${this._text(`edit`)}
            .path=${`M20.71,7.04C21.1,6.65 21.1,6 20.71,5.63L18.37,3.29C18,2.9 17.35,2.9 16.96,3.29L15.12,5.12L18.87,8.87M3,17.25V21H6.75L17.81,9.93L14.06,6.18L3,17.25Z`}
            @click=${()=>this._editBadge(t)}
          ></ha-icon-button>
          <ha-icon-button
            class="remove"
            .label=${this._text(`remove`)}
            .path=${`M19,4H15.5L14.5,3H9.5L8.5,4H5V6H19M6,19A2,2 0 0,0 8,21H16A2,2 0 0,0 18,19V7H6V19Z`}
            @click=${()=>this._remove(t)}
          ></ha-icon-button>
        </div>
      `}_renderBadge(e){let t=f(this._config.badges[e]),n=this._badgeEditor;return o`
        <div class="header">
          <ha-icon-button
            class="back"
            .label=${this._text(`back`)}
            .path=${`M20,11V13H8L13.5,18.5L12.08,19.92L4.16,12L12.08,4.08L13.5,5.5L8,11H20Z`}
            @click=${this._back}
          ></ha-icon-button>
          <span class="title">${this._describe(t).primary}</span>
          <ha-icon-button
            .label=${this._text(this._yaml?`visual_editor`:`code_editor`)}
            .path=${this._yaml?`M11 15H17V17H11V15M9 7H7V9H9V7M11 13H17V11H11V13M11 9H17V7H11V9M9 11H7V13H9V11M21 5V19C21 20.1 20.1 21 19 21H5C3.9 21 3 20.1 3 19V5C3 3.9 3.9 3 5 3H19C20.1 3 21 3.9 21 5M19 5H5V19H19V5M9 15H7V17H9V15Z`:`M8,3A2,2 0 0,0 6,5V9A2,2 0 0,1 4,11H3V13H4A2,2 0 0,1 6,15V19A2,2 0 0,0 8,21H10V19H8V14A2,2 0 0,0 6,12A2,2 0 0,0 8,10V5H10V3M16,3A2,2 0 0,1 18,5V9A2,2 0 0,0 20,11H21V13H20A2,2 0 0,0 18,15V19A2,2 0 0,1 16,21H14V19H16V14A2,2 0 0,1 18,12A2,2 0 0,1 16,10V5H14V3H16Z`}
            .disabled=${!n||n.kind===`none`||this._changingType}
            @click=${this._toggleYaml}
          ></ha-icon-button>
        </div>

        ${this._refused?o`<p class="hint">${this._text(`refused`)}</p>`:c}
        ${this._renderBadgeEditor(t,n)}
        ${!n||n.kind===`none`||this._yaml?c:this._renderVisibility(t)}
      `}_renderBadgeEditor(e,n){if(this._yaml||n?.kind===`none`)return o`
          ${n?.kind===`none`?o`<p class="hint">${this._text(`no_visual_editor`)}</p>`:c}
          <ha-yaml-editor
            .hass=${this.hass}
            .defaultValue=${e}
            @value-changed=${this._yamlChanged}
            @keydown=${t}
          ></ha-yaml-editor>
          ${this._notABadge?o`<p class="error">${this._text(`not_a_badge`)}</p>`:c}
        `;if(!n)return c;if(n.kind===`element`)return n.element;if(!n.form.schema.length)return o`<p class="hint">${this._text(`no_options`)}</p>`;let r=this.hass.localize;return o`<ha-form
        .hass=${this.hass}
        .data=${e}
        .schema=${n.form.schema}
        .computeLabel=${e=>n.form.computeLabel?.(e,r)||((e,t)=>t(`ui.panel.lovelace.editor.card.generic.${e.name}`)||e.name.charAt(0).toUpperCase()+e.name.slice(1).replace(/_/g,` `))(e,r)}
        .computeHelper=${e=>n.form.computeHelper?.(e,r)}
        @value-changed=${this._formChanged}
      ></ha-form>`}_renderVisibility(e){let t=customElements.get(`hui-card-visibility-editor`)?o`<hui-card-visibility-editor
            .hass=${this.hass}
            .config=${{...e,visibility:p(e)}}
            .entityId=${typeof e.entity==`string`?e.entity:void 0}
            @value-changed=${this._visibilityChanged}
          ></hui-card-visibility-editor>`:o`<p class="hint">${this._text(`visibility.unavailable`)}</p>`;return o`
        <h3>${this._text(`visibility.name`)}</h3>
        <p class="hint">${this._text(`visibility.description`)}</p>
        ${this._conditionsIgnored?o`<p class="hint">${this._text(`visibility.not_read`)}</p>`:c}
        ${t}
      `}_addSchema(){let e=(window.customBadges??[]).map(e=>({value:`custom:${e.type}`,label:e.name}));return[{name:`add_entity`,selector:{entity:{}}},...e.length?[{name:`add_other`,selector:{select:{mode:`dropdown`,options:e}}}]:[]]}_describe(e){let t=this.hass,n=e.type??`entity`,r=typeof e.entity==`string`?e.entity:``,i=r?t.states[r]:void 0,a=i?.attributes.friendly_name||r;return n===`entity`?r?{primary:a,secondary:i?r:this._text(`entity_not_found`),missing:!i}:{primary:this._text(`entity`),secondary:this._text(`no_entity`),missing:!0}:{primary:window.customBadges?.find(e=>`custom:${e.type}`===n)?.name??n,secondary:a,missing:!1}}_text(e){return(this._localize??this.hass.localize)(u(`badges_card.editor.${e}`))}_changed(e){this._config=e,this.dispatchEvent(new CustomEvent(`config-changed`,{detail:{config:e},bubbles:!0,composed:!0}))}_setBadges(e){this._changed({...this._config,badges:e})}_setBadge(e){let t=[...this._config.badges];t[this._editing]=e,this._editingSeen=e,this._setBadges(t)}_alignmentChanged(e){t(e);let{alignment:n}=e.detail.value,r={...this._config,alignment:n};n||delete r.alignment,this._changed(r)}_move(e,t){let n=[...this._config.badges];n.splice(t,0,n.splice(e,1)[0]),this._setBadges(n)}_badgeMoved(e){t(e),this._move(e.detail.oldIndex,e.detail.newIndex)}async _step(e,t){let n=e+t;this._move(e,n),await this.updateComplete;let r=this.renderRoot.querySelectorAll(`.badge`)[n],i=r?.querySelector(t<0?`.up`:`.down`),a=r?.querySelector(t<0?`.down`:`.up`);(i&&!i.disabled?i:a)?.focus()}_remove(e){this._setBadges(this._config.badges.filter((t,n)=>n!==e))}async _add(n){t(n);let{add_entity:r,add_other:i}=n.detail.value;if(this._adding={},r){this._setBadges([...this._config.badges,{type:`entity`,entity:r,show_name:!0}]);return}if(!i)return;let a=this.hass,o=this._config,s={type:i};try{s={type:i,...await(await e(i,d))?.getStubConfig?.(a,[],Object.keys(a.states))},s.type=i}catch(e){console.error(`Spook could not ask a badge how it starts`,e)}if(!this.isConnected)return;let c=this._editing===void 0&&h(this._config,o);this._setBadges([...this._config.badges,s]),c&&this._openBadge(this._config.badges.length-1)}async _editBadge(e){this._openBadge(e),await this.updateComplete,await n(this.renderRoot.querySelector(`.back`))}async _back(){let e=this._editing;this._closeBadge(),await this.updateComplete,await n(this.renderRoot.querySelectorAll(`.badge`)[e]?.querySelector(`.edit`)??null)}async _openBadge(e){clearTimeout(this._typeTimer),this._changingType=!1,this._editingSeen=this._config.badges[e];let t=f(this._editingSeen);this._editing=e,this._badgeEditor=void 0,this._yaml=!1,this._refused=!1,this._notABadge=!1,this._checkConditionsRead();let n=await this._requestEditor(t);n&&(this._badgeEditor=n,n.kind===`element`&&!this._feed(t)&&(this._yaml=!0,this._refused=!0))}_checkConditionsRead(){d().then(e=>this._conditionsIgnored=!(!e||e.subscribeVisibility),()=>void 0)}async _requestEditor(e){let t=++this._editorRequest,n=await this._makeBadgeEditor(e);return t===this._editorRequest?n:void 0}async _makeBadgeEditor(n){let r=n.type??`entity`;try{let n=await e(r,d);if(n?.getConfigElement){let e=await n.getConfigElement();return e.hass=this.hass,e.addEventListener(`config-changed`,n=>{t(n);let r=this._badgeEditor;!this._feeding&&!this._yaml&&r?.kind===`element`&&r.element===e&&this._badgeEdited(n.detail.config)}),{type:r,kind:`element`,element:e}}if(n?.getConfigForm)return{type:r,kind:`form`,form:await n.getConfigForm()}}catch(e){console.error(`Spook could not load the editor of a badge`,e)}return{type:r,kind:`none`}}_feed(e){if(this._badgeEditor?.kind!==`element`)return!0;this._feeding=!0;try{return this._badgeEditor.element.setConfig(e),!0}catch{return!1}finally{this._feeding=!1}}_badgeEdited(e){let t=f(this._config.badges[this._editing]);t.visibility!==void 0&&!(`visibility`in e)&&(e={...e,visibility:t.visibility}),this._setBadge(e),this._feed(e)}_formChanged(e){t(e);let n=this._badgeEditor,r=n?.kind===`form`?n.form:void 0,i=e.detail.value;try{r?.assertConfig?.(i)}catch{return}this._setBadge(i)}_visibilityChanged(e){t(e);let n=e.detail.value;this._setBadge(n),this._feed(n)}_yamlChanged(e){t(e);let{value:n,isValid:r}=e.detail;if(!r)return;let i=typeof n==`string`&&n.trim()!==``,a=i||!!n&&typeof n==`object`&&!Array.isArray(n);if(this._notABadge=!a,!a)return;let o=i?f(n):n;this._setBadge(o),clearTimeout(this._typeTimer);let s=this._badgeEditor;if(!s)return;this._editorRequest++;let c=f(o).type??`entity`;this._changingType=s.type!==c,this._changingType&&(this._typeTimer=setTimeout(()=>this._changeType(o),400))}async _changeType(e){this._yaml=!0,this._refused=!1;let t=await this._requestEditor(f(e));t&&(this._badgeEditor=t,this._changingType=!1)}_toggleYaml(){this._yaml&&!this._feed(f(this._config.badges[this._editing]))?this._refused=!0:(this._yaml=!this._yaml,this._refused=!1,this._notABadge=!1)}_closeBadge(){clearTimeout(this._typeTimer),this._editorRequest++,this._changingType=!1,this._editing=void 0,this._editingSeen=void 0,this._notABadge=!1,this._badgeEditor=void 0,this._yaml=!1,this._refused=!1}}return i=_,i.properties={hass:{attribute:!1},_config:{state:!0},_editing:{state:!0},_badgeEditor:{state:!0},_yaml:{state:!0},_refused:{state:!0},_localize:{state:!0},_adding:{state:!0},_changingType:{state:!0},_notABadge:{state:!0},_conditionsIgnored:{state:!0}},i.styles=s`
      :host {
        display: block;
      }
      h3 {
        margin: var(--ha-space-6, 24px) 0 var(--ha-space-2, 8px);
        font-size: var(--ha-font-size-l, 16px);
        font-weight: var(--ha-font-weight-medium, 500);
      }
      .hint {
        margin: 0 0 var(--ha-space-2, 8px);
        color: var(--secondary-text-color);
        font-size: var(--ha-font-size-s, 12px);
      }
      .error {
        margin: var(--ha-space-2, 8px) 0 0;
        color: var(--error-color);
        font-size: var(--ha-font-size-s, 12px);
      }
      ha-sortable {
        display: block;
      }
      .badges {
        display: flex;
        flex-direction: column;
        gap: var(--ha-space-2, 8px);
      }
      .badge {
        display: flex;
        align-items: center;
      }
      .badge.missing {
        background-color: var(--ha-color-fill-warning-quiet-resting);
        border-radius: var(--ha-border-radius-sm, 4px);
      }
      .handle {
        cursor: grab;
        padding-inline-end: var(--ha-space-2, 8px);
      }
      .handle > * {
        pointer-events: none;
      }
      .content {
        display: flex;
        flex-direction: column;
        flex: 1;
        min-width: 0;
        min-height: var(--ha-space-12, 48px);
        justify-content: center;
        font-size: var(--ha-font-size-m, 14px);
      }
      .content span {
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
      .secondary {
        font-size: var(--ha-font-size-s, 12px);
        color: var(--secondary-text-color);
      }
      .missing .secondary {
        color: var(--ha-color-on-warning-normal, var(--warning-color));
      }
      ha-icon-button {
        --ha-icon-button-size: var(--ha-space-9, 36px);
        color: var(--secondary-text-color);
      }
      .add {
        display: block;
        margin-top: var(--ha-space-4, 16px);
      }
      .header {
        display: flex;
        align-items: center;
        margin-bottom: var(--ha-space-4, 16px);
      }
      .title {
        flex: 1;
        font-size: var(--ha-font-size-l, 16px);
      }
    `,_};export{r as makeEditor};