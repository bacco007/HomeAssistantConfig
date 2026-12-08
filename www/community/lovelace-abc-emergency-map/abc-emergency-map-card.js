function t(t,e){return e.forEach(function(e){e&&"string"!=typeof e&&!Array.isArray(e)&&Object.keys(e).forEach(function(i){if("default"!==i&&!(i in t)){var n=Object.getOwnPropertyDescriptor(e,i);Object.defineProperty(t,i,n.get?n:{enumerable:!0,get:function(){return e[i]}})}})}),Object.freeze(t)}function e(t,e,i,n){var o,s=arguments.length,r=s<3?e:null===n?n=Object.getOwnPropertyDescriptor(e,i):n;if("object"==typeof Reflect&&"function"==typeof Reflect.decorate)r=Reflect.decorate(t,e,i,n);else for(var a=t.length-1;a>=0;a--)(o=t[a])&&(r=(s<3?o(r):s>3?o(e,i,r):o(e,i))||r);return s>3&&r&&Object.defineProperty(e,i,r),r}"function"==typeof SuppressedError&&SuppressedError;const i=globalThis,n=i.ShadowRoot&&(void 0===i.ShadyCSS||i.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,o=Symbol(),s=new WeakMap;let r=class{constructor(t,e,i){if(this._$cssResult$=!0,i!==o)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=t,this.t=e}get styleSheet(){let t=this.o;const e=this.t;if(n&&void 0===t){const i=void 0!==e&&1===e.length;i&&(t=s.get(e)),void 0===t&&((this.o=t=new CSSStyleSheet).replaceSync(this.cssText),i&&s.set(e,t))}return t}toString(){return this.cssText}};const a=(t,...e)=>{const i=1===t.length?t[0]:e.reduce((e,i,n)=>e+(t=>{if(!0===t._$cssResult$)return t.cssText;if("number"==typeof t)return t;throw Error("Value passed to 'css' function must be a 'css' function result: "+t+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(i)+t[n+1],t[0]);return new r(i,t,o)},l=n?t=>t:t=>t instanceof CSSStyleSheet?(t=>{let e="";for(const i of t.cssRules)e+=i.cssText;return(t=>new r("string"==typeof t?t:t+"",void 0,o))(e)})(t):t,{is:h,defineProperty:c,getOwnPropertyDescriptor:d,getOwnPropertyNames:u,getOwnPropertySymbols:p,getPrototypeOf:_}=Object,m=globalThis,f=m.trustedTypes,g=f?f.emptyScript:"",v=m.reactiveElementPolyfillSupport,y=(t,e)=>t,b={toAttribute(t,e){switch(e){case Boolean:t=t?g:null;break;case Object:case Array:t=null==t?t:JSON.stringify(t)}return t},fromAttribute(t,e){let i=t;switch(e){case Boolean:i=null!==t;break;case Number:i=null===t?null:Number(t);break;case Object:case Array:try{i=JSON.parse(t)}catch(t){i=null}}return i}},x=(t,e)=>!h(t,e),w={attribute:!0,type:String,converter:b,reflect:!1,useDefault:!1,hasChanged:x};Symbol.metadata??=Symbol("metadata"),m.litPropertyMetadata??=new WeakMap;let C=class extends HTMLElement{static addInitializer(t){this._$Ei(),(this.l??=[]).push(t)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(t,e=w){if(e.state&&(e.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(t)&&((e=Object.create(e)).wrapped=!0),this.elementProperties.set(t,e),!e.noAccessor){const i=Symbol(),n=this.getPropertyDescriptor(t,i,e);void 0!==n&&c(this.prototype,t,n)}}static getPropertyDescriptor(t,e,i){const{get:n,set:o}=d(this.prototype,t)??{get(){return this[e]},set(t){this[e]=t}};return{get:n,set(e){const s=n?.call(this);o?.call(this,e),this.requestUpdate(t,s,i)},configurable:!0,enumerable:!0}}static getPropertyOptions(t){return this.elementProperties.get(t)??w}static _$Ei(){if(this.hasOwnProperty(y("elementProperties")))return;const t=_(this);t.finalize(),void 0!==t.l&&(this.l=[...t.l]),this.elementProperties=new Map(t.elementProperties)}static finalize(){if(this.hasOwnProperty(y("finalized")))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(y("properties"))){const t=this.properties,e=[...u(t),...p(t)];for(const i of e)this.createProperty(i,t[i])}const t=this[Symbol.metadata];if(null!==t){const e=litPropertyMetadata.get(t);if(void 0!==e)for(const[t,i]of e)this.elementProperties.set(t,i)}this._$Eh=new Map;for(const[t,e]of this.elementProperties){const i=this._$Eu(t,e);void 0!==i&&this._$Eh.set(i,t)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(t){const e=[];if(Array.isArray(t)){const i=new Set(t.flat(1/0).reverse());for(const t of i)e.unshift(l(t))}else void 0!==t&&e.push(l(t));return e}static _$Eu(t,e){const i=e.attribute;return!1===i?void 0:"string"==typeof i?i:"string"==typeof t?t.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(t=>this.enableUpdating=t),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(t=>t(this))}addController(t){(this._$EO??=new Set).add(t),void 0!==this.renderRoot&&this.isConnected&&t.hostConnected?.()}removeController(t){this._$EO?.delete(t)}_$E_(){const t=new Map,e=this.constructor.elementProperties;for(const i of e.keys())this.hasOwnProperty(i)&&(t.set(i,this[i]),delete this[i]);t.size>0&&(this._$Ep=t)}createRenderRoot(){const t=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return((t,e)=>{if(n)t.adoptedStyleSheets=e.map(t=>t instanceof CSSStyleSheet?t:t.styleSheet);else for(const n of e){const e=document.createElement("style"),o=i.litNonce;void 0!==o&&e.setAttribute("nonce",o),e.textContent=n.cssText,t.appendChild(e)}})(t,this.constructor.elementStyles),t}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(t=>t.hostConnected?.())}enableUpdating(t){}disconnectedCallback(){this._$EO?.forEach(t=>t.hostDisconnected?.())}attributeChangedCallback(t,e,i){this._$AK(t,i)}_$ET(t,e){const i=this.constructor.elementProperties.get(t),n=this.constructor._$Eu(t,i);if(void 0!==n&&!0===i.reflect){const o=(void 0!==i.converter?.toAttribute?i.converter:b).toAttribute(e,i.type);this._$Em=t,null==o?this.removeAttribute(n):this.setAttribute(n,o),this._$Em=null}}_$AK(t,e){const i=this.constructor,n=i._$Eh.get(t);if(void 0!==n&&this._$Em!==n){const t=i.getPropertyOptions(n),o="function"==typeof t.converter?{fromAttribute:t.converter}:void 0!==t.converter?.fromAttribute?t.converter:b;this._$Em=n;const s=o.fromAttribute(e,t.type);this[n]=s??this._$Ej?.get(n)??s,this._$Em=null}}requestUpdate(t,e,i,n=!1,o){if(void 0!==t){const s=this.constructor;if(!1===n&&(o=this[t]),i??=s.getPropertyOptions(t),!((i.hasChanged??x)(o,e)||i.useDefault&&i.reflect&&o===this._$Ej?.get(t)&&!this.hasAttribute(s._$Eu(t,i))))return;this.C(t,e,i)}!1===this.isUpdatePending&&(this._$ES=this._$EP())}C(t,e,{useDefault:i,reflect:n,wrapped:o},s){i&&!(this._$Ej??=new Map).has(t)&&(this._$Ej.set(t,s??e??this[t]),!0!==o||void 0!==s)||(this._$AL.has(t)||(this.hasUpdated||i||(e=void 0),this._$AL.set(t,e)),!0===n&&this._$Em!==t&&(this._$Eq??=new Set).add(t))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(t){Promise.reject(t)}const t=this.scheduleUpdate();return null!=t&&await t,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(const[t,e]of this._$Ep)this[t]=e;this._$Ep=void 0}const t=this.constructor.elementProperties;if(t.size>0)for(const[e,i]of t){const{wrapped:t}=i,n=this[e];!0!==t||this._$AL.has(e)||void 0===n||this.C(e,void 0,i,n)}}let t=!1;const e=this._$AL;try{t=this.shouldUpdate(e),t?(this.willUpdate(e),this._$EO?.forEach(t=>t.hostUpdate?.()),this.update(e)):this._$EM()}catch(e){throw t=!1,this._$EM(),e}t&&this._$AE(e)}willUpdate(t){}_$AE(t){this._$EO?.forEach(t=>t.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(t)),this.updated(t)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(t){return!0}update(t){this._$Eq&&=this._$Eq.forEach(t=>this._$ET(t,this[t])),this._$EM()}updated(t){}firstUpdated(t){}};C.elementStyles=[],C.shadowRootOptions={mode:"open"},C[y("elementProperties")]=new Map,C[y("finalized")]=new Map,v?.({ReactiveElement:C}),(m.reactiveElementVersions??=[]).push("2.1.2");const k=globalThis,P=t=>t,T=k.trustedTypes,S=T?T.createPolicy("lit-html",{createHTML:t=>t}):void 0,M="$lit$",A=`lit$${Math.random().toFixed(9).slice(2)}$`,z="?"+A,E=`<${z}>`,$=document,I=()=>$.createComment(""),O=t=>null===t||"object"!=typeof t&&"function"!=typeof t,B=Array.isArray,Z="[ \t\n\f\r]",N=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,D=/-->/g,R=/>/g,H=RegExp(`>|${Z}(?:([^\\s"'>=/]+)(${Z}*=${Z}*(?:[^ \t\n\f\r"'\`<>=]|("|')|))|$)`,"g"),j=/'/g,F=/"/g,U=/^(?:script|style|textarea|title)$/i,W=(t=>(e,...i)=>({_$litType$:t,strings:e,values:i}))(1),V=Symbol.for("lit-noChange"),G=Symbol.for("lit-nothing"),q=new WeakMap,K=$.createTreeWalker($,129);function J(t,e){if(!B(t)||!t.hasOwnProperty("raw"))throw Error("invalid template strings array");return void 0!==S?S.createHTML(e):e}class Y{constructor({strings:t,_$litType$:e},i){let n;this.parts=[];let o=0,s=0;const r=t.length-1,a=this.parts,[l,h]=((t,e)=>{const i=t.length-1,n=[];let o,s=2===e?"<svg>":3===e?"<math>":"",r=N;for(let e=0;e<i;e++){const i=t[e];let a,l,h=-1,c=0;for(;c<i.length&&(r.lastIndex=c,l=r.exec(i),null!==l);)c=r.lastIndex,r===N?"!--"===l[1]?r=D:void 0!==l[1]?r=R:void 0!==l[2]?(U.test(l[2])&&(o=RegExp("</"+l[2],"g")),r=H):void 0!==l[3]&&(r=H):r===H?">"===l[0]?(r=o??N,h=-1):void 0===l[1]?h=-2:(h=r.lastIndex-l[2].length,a=l[1],r=void 0===l[3]?H:'"'===l[3]?F:j):r===F||r===j?r=H:r===D||r===R?r=N:(r=H,o=void 0);const d=r===H&&t[e+1].startsWith("/>")?" ":"";s+=r===N?i+E:h>=0?(n.push(a),i.slice(0,h)+M+i.slice(h)+A+d):i+A+(-2===h?e:d)}return[J(t,s+(t[i]||"<?>")+(2===e?"</svg>":3===e?"</math>":"")),n]})(t,e);if(this.el=Y.createElement(l,i),K.currentNode=this.el.content,2===e||3===e){const t=this.el.content.firstChild;t.replaceWith(...t.childNodes)}for(;null!==(n=K.nextNode())&&a.length<r;){if(1===n.nodeType){if(n.hasAttributes())for(const t of n.getAttributeNames())if(t.endsWith(M)){const e=h[s++],i=n.getAttribute(t).split(A),r=/([.?@])?(.*)/.exec(e);a.push({type:1,index:o,name:r[2],strings:i,ctor:"."===r[1]?it:"?"===r[1]?nt:"@"===r[1]?ot:et}),n.removeAttribute(t)}else t.startsWith(A)&&(a.push({type:6,index:o}),n.removeAttribute(t));if(U.test(n.tagName)){const t=n.textContent.split(A),e=t.length-1;if(e>0){n.textContent=T?T.emptyScript:"";for(let i=0;i<e;i++)n.append(t[i],I()),K.nextNode(),a.push({type:2,index:++o});n.append(t[e],I())}}}else if(8===n.nodeType)if(n.data===z)a.push({type:2,index:o});else{let t=-1;for(;-1!==(t=n.data.indexOf(A,t+1));)a.push({type:7,index:o}),t+=A.length-1}o++}}static createElement(t,e){const i=$.createElement("template");return i.innerHTML=t,i}}function X(t,e,i=t,n){if(e===V)return e;let o=void 0!==n?i._$Co?.[n]:i._$Cl;const s=O(e)?void 0:e._$litDirective$;return o?.constructor!==s&&(o?._$AO?.(!1),void 0===s?o=void 0:(o=new s(t),o._$AT(t,i,n)),void 0!==n?(i._$Co??=[])[n]=o:i._$Cl=o),void 0!==o&&(e=X(t,o._$AS(t,e.values),o,n)),e}class Q{constructor(t,e){this._$AV=[],this._$AN=void 0,this._$AD=t,this._$AM=e}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(t){const{el:{content:e},parts:i}=this._$AD,n=(t?.creationScope??$).importNode(e,!0);K.currentNode=n;let o=K.nextNode(),s=0,r=0,a=i[0];for(;void 0!==a;){if(s===a.index){let e;2===a.type?e=new tt(o,o.nextSibling,this,t):1===a.type?e=new a.ctor(o,a.name,a.strings,this,t):6===a.type&&(e=new st(o,this,t)),this._$AV.push(e),a=i[++r]}s!==a?.index&&(o=K.nextNode(),s++)}return K.currentNode=$,n}p(t){let e=0;for(const i of this._$AV)void 0!==i&&(void 0!==i.strings?(i._$AI(t,i,e),e+=i.strings.length-2):i._$AI(t[e])),e++}}class tt{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(t,e,i,n){this.type=2,this._$AH=G,this._$AN=void 0,this._$AA=t,this._$AB=e,this._$AM=i,this.options=n,this._$Cv=n?.isConnected??!0}get parentNode(){let t=this._$AA.parentNode;const e=this._$AM;return void 0!==e&&11===t?.nodeType&&(t=e.parentNode),t}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(t,e=this){t=X(this,t,e),O(t)?t===G||null==t||""===t?(this._$AH!==G&&this._$AR(),this._$AH=G):t!==this._$AH&&t!==V&&this._(t):void 0!==t._$litType$?this.$(t):void 0!==t.nodeType?this.T(t):(t=>B(t)||"function"==typeof t?.[Symbol.iterator])(t)?this.k(t):this._(t)}O(t){return this._$AA.parentNode.insertBefore(t,this._$AB)}T(t){this._$AH!==t&&(this._$AR(),this._$AH=this.O(t))}_(t){this._$AH!==G&&O(this._$AH)?this._$AA.nextSibling.data=t:this.T($.createTextNode(t)),this._$AH=t}$(t){const{values:e,_$litType$:i}=t,n="number"==typeof i?this._$AC(t):(void 0===i.el&&(i.el=Y.createElement(J(i.h,i.h[0]),this.options)),i);if(this._$AH?._$AD===n)this._$AH.p(e);else{const t=new Q(n,this),i=t.u(this.options);t.p(e),this.T(i),this._$AH=t}}_$AC(t){let e=q.get(t.strings);return void 0===e&&q.set(t.strings,e=new Y(t)),e}k(t){B(this._$AH)||(this._$AH=[],this._$AR());const e=this._$AH;let i,n=0;for(const o of t)n===e.length?e.push(i=new tt(this.O(I()),this.O(I()),this,this.options)):i=e[n],i._$AI(o),n++;n<e.length&&(this._$AR(i&&i._$AB.nextSibling,n),e.length=n)}_$AR(t=this._$AA.nextSibling,e){for(this._$AP?.(!1,!0,e);t!==this._$AB;){const e=P(t).nextSibling;P(t).remove(),t=e}}setConnected(t){void 0===this._$AM&&(this._$Cv=t,this._$AP?.(t))}}class et{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(t,e,i,n,o){this.type=1,this._$AH=G,this._$AN=void 0,this.element=t,this.name=e,this._$AM=n,this.options=o,i.length>2||""!==i[0]||""!==i[1]?(this._$AH=Array(i.length-1).fill(new String),this.strings=i):this._$AH=G}_$AI(t,e=this,i,n){const o=this.strings;let s=!1;if(void 0===o)t=X(this,t,e,0),s=!O(t)||t!==this._$AH&&t!==V,s&&(this._$AH=t);else{const n=t;let r,a;for(t=o[0],r=0;r<o.length-1;r++)a=X(this,n[i+r],e,r),a===V&&(a=this._$AH[r]),s||=!O(a)||a!==this._$AH[r],a===G?t=G:t!==G&&(t+=(a??"")+o[r+1]),this._$AH[r]=a}s&&!n&&this.j(t)}j(t){t===G?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,t??"")}}class it extends et{constructor(){super(...arguments),this.type=3}j(t){this.element[this.name]=t===G?void 0:t}}let nt=class extends et{constructor(){super(...arguments),this.type=4}j(t){this.element.toggleAttribute(this.name,!!t&&t!==G)}};class ot extends et{constructor(t,e,i,n,o){super(t,e,i,n,o),this.type=5}_$AI(t,e=this){if((t=X(this,t,e,0)??G)===V)return;const i=this._$AH,n=t===G&&i!==G||t.capture!==i.capture||t.once!==i.once||t.passive!==i.passive,o=t!==G&&(i===G||n);n&&this.element.removeEventListener(this.name,this,i),o&&this.element.addEventListener(this.name,this,t),this._$AH=t}handleEvent(t){"function"==typeof this._$AH?this._$AH.call(this.options?.host??this.element,t):this._$AH.handleEvent(t)}}class st{constructor(t,e,i){this.element=t,this.type=6,this._$AN=void 0,this._$AM=e,this.options=i}get _$AU(){return this._$AM._$AU}_$AI(t){X(this,t)}}const rt={I:tt},at=k.litHtmlPolyfillSupport;at?.(Y,tt),(k.litHtmlVersions??=[]).push("3.3.2");const lt=globalThis;let ht=class extends C{constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){const t=super.createRenderRoot();return this.renderOptions.renderBefore??=t.firstChild,t}update(t){const e=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(t),this._$Do=((t,e,i)=>{const n=i?.renderBefore??e;let o=n._$litPart$;if(void 0===o){const t=i?.renderBefore??null;n._$litPart$=o=new tt(e.insertBefore(I(),t),t,void 0,i??{})}return o._$AI(t),o})(e,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return V}};ht._$litElement$=!0,ht.finalized=!0,lt.litElementHydrateSupport?.({LitElement:ht});const ct=lt.litElementPolyfillSupport;ct?.({LitElement:ht}),(lt.litElementVersions??=[]).push("4.2.2");const dt=t=>(e,i)=>{void 0!==i?i.addInitializer(()=>{customElements.define(t,e)}):customElements.define(t,e)},ut={attribute:!0,type:String,converter:b,reflect:!1,hasChanged:x},pt=(t=ut,e,i)=>{const{kind:n,metadata:o}=i;let s=globalThis.litPropertyMetadata.get(o);if(void 0===s&&globalThis.litPropertyMetadata.set(o,s=new Map),"setter"===n&&((t=Object.create(t)).wrapped=!0),s.set(i.name,t),"accessor"===n){const{name:n}=i;return{set(i){const o=e.get.call(this);e.set.call(this,i),this.requestUpdate(n,o,t,!0,i)},init(e){return void 0!==e&&this.C(n,void 0,t,e),e}}}if("setter"===n){const{name:n}=i;return function(i){const o=this[n];e.call(this,i),this.requestUpdate(n,o,t,!0,i)}}throw Error("Unsupported decorator location: "+n)};function _t(t){return(e,i)=>"object"==typeof i?pt(t,e,i):((t,e,i)=>{const n=e.hasOwnProperty(i);return e.constructor.createProperty(i,t),n?Object.getOwnPropertyDescriptor(e,i):void 0})(t,e,i)}function mt(t){return _t({...t,state:!0,attribute:!1})}const ft=a`
  :host {
    display: block;
  }

  ha-card {
    height: 100%;
    overflow: hidden;
    /* Theme-aware CSS custom properties for consistent styling */
    --map-shadow-color: rgba(0, 0, 0, 0.15);
    --map-border-color: var(--divider-color, rgba(0, 0, 0, 0.12));
  }

  /* Dark theme adjustments */
  ha-card.theme-dark {
    --map-shadow-color: rgba(0, 0, 0, 0.4);
    --map-border-color: var(--divider-color, rgba(255, 255, 255, 0.12));
  }

  /* Light theme explicit styling (for clarity) */
  ha-card.theme-light {
    --map-shadow-color: rgba(0, 0, 0, 0.15);
    --map-border-color: var(--divider-color, rgba(0, 0, 0, 0.12));
  }

  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 16px 16px 0;
    font-size: 1.2em;
    font-weight: 500;
  }

  .header-title {
    flex: 1;
  }

  /* Incident count badge */
  .incident-badge {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 4px 10px;
    border-radius: 16px;
    background: var(--primary-color, #03a9f4);
    color: var(--text-primary-color, #000000);
    font-size: 13px;
    font-weight: 600;
    white-space: nowrap;
  }

  .incident-badge ha-icon {
    --mdc-icon-size: 16px;
  }

  .badge-count {
    font-weight: 700;
  }

  /* Dark theme: an opaque card-coloured badge with light text (#128). */
  ha-card.theme-dark .incident-badge {
    background: var(--card-background-color, #1c1c1c);
    color: var(--primary-text-color, #ffffff);
  }

  /* Badge placement over the map (#128). Stays above Leaflet panes and
     controls, and does not cover the attribution or zoom control. */
  .map-wrapper > .incident-badge {
    position: absolute;
    z-index: 800;
    pointer-events: none;
    max-width: calc(100% - 24px);
    overflow: hidden;
    text-overflow: ellipsis;
  }

  /* Leaflet zoom bar (top 10px, 60px tall) and Fit control (10px gap, 30px) sit
     at the top-left. The badge starts below them (#128). */
  .map-wrapper > .badge-top-left {
    top: 120px;
    left: 8px;
  }

  .map-wrapper > .badge-top-right {
    top: 8px;
    right: 8px;
  }

  .map-wrapper > .badge-bottom-left {
    bottom: 28px;
    left: 8px;
  }

  .map-wrapper > .badge-bottom-right {
    bottom: 28px;
    right: 8px;
  }

  .badge-new {
    font-size: 11px;
    font-weight: 400;
    opacity: 0.9;
    margin-left: 4px;
    padding-left: 6px;
    border-left: 1px solid rgba(255, 255, 255, 0.3);
  }

  .source-status {
    padding: 4px 16px;
    font-size: 0.9em;
  }

  .map-wrapper {
    position: relative;
    width: 100%;
    height: 400px;
    /* Own stacking context: Leaflet's panes and controls use z-index 400-1000
       and must not compete with page-level dialogs such as the sensor detail
       modal opened from tile card sensors (see #97). */
    isolation: isolate;
  }

  .map-container {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    height: 100%;
    width: 100%;
  }

  /* Ensure Leaflet container fills the map-container */
  .map-container .leaflet-container {
    height: 100% !important;
    width: 100% !important;
    border-radius: 0 0 var(--ha-card-border-radius, 12px)
      var(--ha-card-border-radius, 12px);
  }

  /* Loading state */
  .loading-container {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    height: 400px;
    gap: 16px;
    color: var(--primary-text-color, #333);
  }

  .loading-text {
    font-size: 14px;
    opacity: 0.7;
  }

  /* Error state */
  .error-container {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    height: 400px;
    gap: 16px;
    color: var(--error-color, #cc0000);
    padding: 16px;
    text-align: center;
  }

  .error-container ha-icon {
    --mdc-icon-size: 48px;
  }

  .error-text {
    font-size: 14px;
    max-width: 300px;
  }

  .error-hint {
    font-size: 12px;
    color: var(--secondary-text-color, #666);
    margin-top: 4px;
    max-width: 280px;
  }

  /* Australian Warning System legend */
  .legend {
    background: var(--card-background-color, white);
    padding: 8px;
    border-radius: 4px;
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.3);
  }

  .legend-item {
    display: flex;
    align-items: center;
    gap: 8px;
    margin: 4px 0;
    font-size: 12px;
  }

  .legend-color {
    width: 16px;
    height: 16px;
    border-radius: 2px;
  }

  /* Leaflet controls styling to match HA theme */
  .leaflet-control-zoom a {
    background: var(--card-background-color, white) !important;
    color: var(--primary-text-color, #333) !important;
  }

  .leaflet-control-zoom a:hover {
    background: var(--secondary-background-color, #f5f5f5) !important;
  }

  .leaflet-control-attribution {
    background: var(--card-background-color, rgba(255, 255, 255, 0.8)) !important;
    color: var(--secondary-text-color, #666) !important;
    font-size: 10px;
  }

  .leaflet-control-attribution a {
    color: var(--primary-color, #03a9f4) !important;
  }

  /* Entity marker styles */
  .entity-marker {
    background: transparent;
    border: none;
  }

  .entity-marker > div {
    transition: transform 0.2s ease;
  }

  .entity-marker:hover > div {
    transform: scale(1.1);
  }

  /* Hidden state for markers (zoom-based visibility) */
  .entity-marker.zoom-hidden {
    opacity: 0 !important;
    pointer-events: none !important;
    transition: opacity 0.2s ease;
  }

  .entity-marker:not(.zoom-hidden) {
    opacity: 1;
    transition: opacity 0.2s ease;
  }

  .entity-popup {
    font-size: 13px;
    line-height: 1.4;
  }

  .entity-popup-title {
    margin: 0 0 4px 0;
    font-size: 14px;
    font-weight: 600;
    color: var(--primary-text-color, #333);
  }

  .entity-popup-id {
    display: block;
    margin-bottom: 8px;
    color: var(--secondary-text-color, #666);
  }

  .entity-popup-details {
    margin: 0;
    display: grid;
    grid-template-columns: auto 1fr;
    gap: 4px 8px;
  }

  .entity-popup-details dt {
    font-weight: 500;
    color: var(--secondary-text-color, #666);
  }

  .entity-popup-details dd {
    margin: 0;
    color: var(--primary-text-color, #333);
  }

  .entity-popup strong {
    color: var(--primary-text-color, #333);
  }

  .entity-popup small {
    color: var(--secondary-text-color, #666);
  }

  /* Leaflet popup styling to match HA theme */
  .leaflet-popup-content-wrapper {
    background: var(--card-background-color, white);
    color: var(--primary-text-color, #333);
    border-radius: 8px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
  }

  .leaflet-popup-tip {
    background: var(--card-background-color, white);
  }

  /* Leaflet tooltip styling */
  .leaflet-tooltip {
    background: var(--card-background-color, white);
    color: var(--primary-text-color, #333);
    border: none;
    border-radius: 4px;
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.2);
    padding: 4px 8px;
    font-size: 12px;
  }

  .leaflet-tooltip-top:before {
    border-top-color: var(--card-background-color, white);
  }

  /* Zone popup styles */
  .zone-popup {
    font-size: 13px;
    line-height: 1.4;
  }

  .zone-popup strong {
    color: var(--primary-text-color, #333);
  }

  .zone-popup small {
    color: var(--secondary-text-color, #666);
  }

  .zone-popup em {
    color: var(--secondary-text-color, #888);
    font-style: italic;
  }

  /* Fit to entities control button */
  .fit-control {
    margin-top: 10px;
  }

  .fit-control-button {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 30px;
    height: 30px;
    background: var(--card-background-color, white) !important;
    color: var(--primary-text-color, #333) !important;
    text-decoration: none;
    cursor: pointer;
  }

  .fit-control-button:hover {
    background: var(--secondary-background-color, #f5f5f5) !important;
  }

  .fit-control-button ha-icon {
    display: flex;
    align-items: center;
    justify-content: center;
  }

  /* Incident popup styles */
  .incident-popup {
    font-size: 13px;
    line-height: 1.5;
    min-width: 180px;
    max-width: 300px;
  }

  .incident-popup-header {
    margin-bottom: 8px;
    padding-bottom: 6px;
    /* Reserve room for the 24px close control on a fine pointer (#98 r3). */
    padding-right: 28px;
    border-bottom: 1px solid var(--divider-color, #e0e0e0);
  }

  .incident-popup-header strong,
  .incident-popup-title {
    margin: 0;
    color: var(--primary-text-color, #333);
    font-size: 14px;
    font-weight: 600;
    word-wrap: break-word;
  }

  .incident-popup-body {
    color: var(--secondary-text-color, #666);
  }

  .incident-alert-badge {
    display: inline-block;
    padding: 3px 8px;
    border-radius: 4px;
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-bottom: 8px;
  }

  .incident-popup-row {
    margin: 4px 0;
    font-size: 12px;
  }

  .incident-popup-label {
    color: var(--secondary-text-color, #888);
    margin-right: 4px;
  }

  .incident-popup-advice {
    margin: 8px 0;
    padding: 8px;
    background: var(--secondary-background-color, #f5f5f5);
    border-radius: 4px;
    font-size: 12px;
    line-height: 1.4;
    max-height: 100px;
    overflow-y: auto;
  }

  .incident-popup-link {
    margin-top: 8px;
    padding-top: 8px;
    border-top: 1px solid var(--divider-color, #e0e0e0);
  }

  .incident-popup-link a {
    color: var(--primary-color, #03a9f4);
    text-decoration: none;
    font-size: 12px;
    font-weight: 500;
  }

  .incident-popup-link a:hover {
    text-decoration: underline;
  }

  /* Responsive popup container */
  .incident-popup-container .leaflet-popup-content {
    margin: 12px;
  }

  .incident-popup-container .leaflet-popup-content-wrapper {
    padding: 0;
  }

  /* Close control: a 24x24 target placed fully inside the popup white surface
     (top/right inset, not straddling its edge) so it never hangs over the top
     edge (#98 r3). Its colour is the HA theme secondary text colour, so it keeps
     contrast on a dark theme too; the fixed #595959 is removed (#98 r3).
     The glyph uses the primary text colour, not the secondary one: the
     secondary colour measured 3.7:1 on the dark popup surface (#98). Contrast
     is verified in a live browser against the dark and light popup surfaces. */
  .leaflet-container .incident-popup-container a.leaflet-popup-close-button {
    position: absolute;
    top: 4px;
    right: 4px;
    width: 24px;
    height: 24px;
    line-height: 24px;
    text-align: center;
    color: var(--primary-text-color, #212121);
    font: 16px/24px Tahoma, Verdana, sans-serif;
    text-decoration: none;
  }

  .leaflet-container .incident-popup-container a.leaflet-popup-close-button:hover,
  .leaflet-container .incident-popup-container a.leaflet-popup-close-button:focus {
    color: var(--primary-text-color, #333);
  }

  /* Dark theme close glyph (#202): #757575 on the #1c1c1c popup surface was
     3.70:1. #e0e0e0 on #1c1c1c is 12.91:1 (WCAG AA 4.5:1). Scoped to the dark card
     so the light theme rule above is unchanged. */
  ha-card.theme-dark .leaflet-container .incident-popup-container a.leaflet-popup-close-button {
    color: #e0e0e0;
  }

  ha-card.theme-dark .leaflet-container .incident-popup-container a.leaflet-popup-close-button:hover {
    color: #e0e0e0;
  }

  ha-card.theme-dark .leaflet-container .incident-popup-container a.leaflet-popup-close-button:focus {
    color: #e0e0e0;
  }

  /* Marker popup close control (#202): entity-markers.ts binds its popup with the
     incident-popup-container class, so the incident rules above also match it.
     This later rule has the same specificity and overrides their 4px inset to 6px,
     so the marker close control stays inset from the top and right edges. */
  .leaflet-container .leaflet-popup a.leaflet-popup-close-button {
    position: absolute;
    top: 6px;
    right: 6px;
    width: 24px;
    height: 24px;
    line-height: 24px;
    text-align: center;
    color: var(--primary-text-color, #212121);
    font: 16px/24px Tahoma, Verdana, sans-serif;
    text-decoration: none;
  }

  /* Marker popup close glyph dark theme (#202). */
  ha-card.theme-dark .leaflet-container .leaflet-popup a.leaflet-popup-close-button {
    color: #e0e0e0;
  }

  ha-card.theme-dark .leaflet-container .leaflet-popup a.leaflet-popup-close-button:hover {
    color: #e0e0e0;
  }

  ha-card.theme-dark .leaflet-container .leaflet-popup a.leaflet-popup-close-button:focus {
    color: #e0e0e0;
  }

  /* Incident animation keyframes */
  @keyframes incident-appear {
    0% {
      opacity: 0;
      filter: drop-shadow(0 0 0 transparent);
    }
    30% {
      opacity: 1;
      filter: drop-shadow(0 0 12px var(--incident-glow-color, rgba(255, 102, 0, 0.8)));
    }
    100% {
      opacity: 1;
      filter: drop-shadow(0 0 0 transparent);
    }
  }

  @keyframes incident-pulse {
    0%, 100% {
      filter: drop-shadow(0 0 0 transparent);
    }
    25% {
      filter: drop-shadow(0 0 8px var(--incident-glow-color, rgba(255, 102, 0, 0.8)));
    }
    50% {
      filter: drop-shadow(0 0 0 transparent);
    }
    75% {
      filter: drop-shadow(0 0 8px var(--incident-glow-color, rgba(255, 102, 0, 0.8)));
    }
  }

  @keyframes incident-glow-extreme {
    0%, 100% {
      filter: drop-shadow(0 0 4px rgba(204, 0, 0, 0.6));
    }
    50% {
      filter: drop-shadow(0 0 12px rgba(204, 0, 0, 0.9));
    }
  }

  /* Incident animation classes */
  .incident-layer-new {
    animation: incident-appear var(--incident-animation-duration, 2s) ease-out forwards;
  }

  .incident-layer-updated {
    animation: incident-pulse var(--incident-animation-duration, 2s) ease-in-out;
  }

  .incident-layer-extreme {
    animation: incident-glow-extreme 2s ease-in-out infinite;
  }

  /* Respect prefers-reduced-motion */
  @media (prefers-reduced-motion: reduce) {
    .incident-layer-new,
    .incident-layer-updated,
    .incident-layer-extreme {
      animation: none !important;
    }
  }

  /* Animation disabled via config */
  .animations-disabled .incident-layer-new,
  .animations-disabled .incident-layer-updated,
  .animations-disabled .incident-layer-extreme {
    animation: none !important;
  }

  /* ============================================
   * RESPONSIVE DESIGN
   * ============================================ */

  /* Responsive map height based on container size */
  @media (max-height: 500px) {
    .map-wrapper,
    .loading-container,
    .error-container {
      height: 250px;
    }
  }

  @media (min-height: 501px) and (max-height: 700px) {
    .map-wrapper,
    .loading-container,
    .error-container {
      height: 350px;
    }
  }

  @media (min-height: 701px) {
    .map-wrapper,
    .loading-container,
    .error-container {
      height: 400px;
    }
  }

  /* Mobile-specific adjustments */
  @media (max-width: 480px) {
    .card-header {
      padding: 12px 12px 0;
      font-size: 1em;
    }

    .incident-badge {
      padding: 3px 8px;
      font-size: 12px;
    }

    .badge-new {
      display: none; /* Hide "new" indicator on very small screens */
    }

    .incident-popup {
      min-width: 150px;
      max-width: 250px;
    }

    .incident-popup-advice {
      max-height: 80px;
    }
  }

  /* Tablet adjustments */
  @media (min-width: 481px) and (max-width: 768px) {
    .card-header {
      padding: 14px 14px 0;
    }
  }

  /* ============================================
   * ACCESSIBILITY - FOCUS INDICATORS
   * ============================================ */

  /* Global focus visible style for keyboard navigation */
  *:focus-visible {
    outline: 2px solid var(--primary-color, #03a9f4);
    outline-offset: 2px;
  }

  /* Leaflet control focus styles */
  .leaflet-control-zoom a:focus-visible {
    outline: 2px solid var(--primary-color, #03a9f4) !important;
    outline-offset: -2px;
  }

  .fit-control-button:focus-visible {
    outline: 2px solid var(--primary-color, #03a9f4) !important;
    outline-offset: -2px;
  }

  /* Popup close button focus */
  .leaflet-popup-close-button:focus-visible {
    outline: 2px solid var(--primary-color, #03a9f4) !important;
    outline-offset: 2px;
  }

  /* Link focus within popups */
  .incident-popup-link a:focus-visible {
    outline: 2px solid var(--primary-color, #03a9f4);
    outline-offset: 2px;
  }

  /* ============================================
   * ACCESSIBILITY - TOUCH TARGETS (WCAG 2.1 AA)
   * ============================================ */

  /* Ensure minimum 44x44px touch targets for mobile */
  @media (pointer: coarse) {
    .map-wrapper > .badge-top-left {
      top: 160px; /* 44px controls: zoom bar plus Fit control end near 152px */
    }

    .leaflet-control-zoom a {
      width: 44px !important;
      height: 44px !important;
      line-height: 44px !important;
      font-size: 22px !important;
    }

    .fit-control-button {
      width: 44px !important;
      height: 44px !important;
    }

    .leaflet-popup-close-button {
      width: 44px !important;
      height: 44px !important;
      font-size: 24px !important;
      padding: 0 !important;
      right: 0 !important;
      top: 0 !important;
    }

    /* Coarse pointer: reserve 48px so the larger close target never covers the
       title (#98 r3). */
    .incident-popup-header {
      padding-right: 48px;
    }
  }

  /* ============================================
   * ACCESSIBILITY - HIGH CONTRAST MODE
   * ============================================ */

  @media (prefers-contrast: more) {
    ha-card {
      border: 2px solid var(--primary-text-color, #000) !important;
    }

    .card-header {
      border-bottom: 2px solid var(--divider-color, #000);
    }

    .incident-badge {
      border: 2px solid currentColor;
    }

    .leaflet-control-zoom a {
      border: 2px solid var(--primary-text-color, #000) !important;
    }

    .fit-control-button {
      border: 2px solid var(--primary-text-color, #000) !important;
    }

    /* Increase popup contrast */
    .leaflet-popup-content-wrapper {
      border: 2px solid var(--primary-text-color, #000);
    }

    /* Stronger focus indicators */
    *:focus-visible {
      outline-width: 3px;
    }
  }

  /* ============================================
   * ACCESSIBILITY - SCREEN READER UTILITIES
   * ============================================ */

  /* Visually hidden but accessible to screen readers */
  .sr-only {
    position: absolute;
    width: 1px;
    height: 1px;
    padding: 0;
    margin: -1px;
    overflow: hidden;
    clip: rect(0, 0, 0, 0);
    white-space: nowrap;
    border: 0;
  }

  /* Live region for announcements */
  .sr-live-region {
    position: absolute;
    width: 1px;
    height: 1px;
    padding: 0;
    margin: -1px;
    overflow: hidden;
    clip: rect(0, 0, 0, 0);
    white-space: nowrap;
    border: 0;
  }

  /* Skip link for keyboard navigation */
  .skip-link {
    position: absolute;
    top: -40px;
    left: 0;
    background: var(--primary-color, #03a9f4);
    color: white;
    padding: 8px 16px;
    z-index: 10000;
    text-decoration: none;
    font-weight: 500;
    border-radius: 0 0 4px 0;
    transition: top 0.2s ease;
  }

  .skip-link:focus {
    top: 0;
  }

  /* Incident list (#122): full card width, scrolls inside the card. */
  .incident-list {
    list-style: none;
    margin: 0;
    padding: 0;
    width: 100%;
    box-sizing: border-box;
    max-height: 148.7px;
    overflow-y: auto;
    /* Rest the scroll on row boundaries so no row is left cut at the list edge (#122). */
    scroll-snap-type: y mandatory;
    /* Bottom padding keeps the last visible row from being cut mid-line. */
    padding: 0 0 8px;
    /* Visible scrollbar so scrolling is obvious (Firefox and WebKit). */
    scrollbar-width: thin;
    scrollbar-color: var(--secondary-text-color, #727272) var(--divider-color, #e0e0e0);
  }

  .incident-list::-webkit-scrollbar {
    width: 8px;
  }

  .incident-list::-webkit-scrollbar-track {
    background: var(--divider-color, #e0e0e0);
  }

  .incident-list::-webkit-scrollbar-thumb {
    background: var(--secondary-text-color, #727272);
    border-radius: 4px;
  }

  .incident-list > li {
    margin: 0;
    padding: 0;
  }

  /* Severity is a small bold label, separate from the headline (#122). */
  .incident-row-severity {
    display: block;
    font-size: 0.85em;
    font-weight: 600;
  }

  /* Cue below the list, shown only when the list scrolls (#122). Not an overlay. */
  .incident-list-more {
    margin-top: 4px;
    font-size: 0.8em;
    color: var(--secondary-text-color, #727272);
  }

  /* Timestamp sits on its own smaller, muted line inside the row. */
  .incident-row-time {
    display: block;
    margin-top: 2px;
    font-size: 0.8em;
    color: var(--secondary-text-color, #727272);
  }

  /* Each row is a full-width button; text wraps inside the card. */
  .incident-row {
    display: block;
    width: 100%;
    box-sizing: border-box;
    margin: 0 0 4px 0;
    padding: 4px 8px;
    /* Each row is a snap point, so the list scroll stops on a whole row (#122). */
    scroll-snap-align: start;
    font: inherit;
    color: var(--primary-text-color, #212121);
    background: transparent;
    border: 1px solid var(--divider-color, #e0e0e0);
    border-radius: 4px;
    text-align: left;
    white-space: normal;
    word-break: break-word;
    cursor: pointer;
  }
`,gt="auto",vt={device_tracker:"mdi:cellphone",person:"mdi:account",geo_location:"mdi:map-marker"},yt={device_tracker:"#4CAF50",person:"#2196F3",geo_location:"#FF9800"},bt={extreme:"#cc0000",severe:"#ff6600",moderate:"#ffcc00",minor:"#3366cc"},xt={australian:{extreme:"#cc0000",severe:"#ff6600",moderate:"#ffcc00",minor:"#3366cc"},us_nws:{extreme:"#cc0000",severe:"#ff6600",moderate:"#ffcc00",minor:"#00bfff"},eu_meteo:{extreme:"#cc0000",severe:"#ff6600",moderate:"#ffcc00",minor:"#33cc33"},high_contrast:{extreme:"#990000",severe:"#cc5500",moderate:"#ccaa00",minor:"#003399"}};function wt(t,e){const i=["extreme","severe","moderate","minor"].includes(t)?t:"minor";return e?.alert_colors?.[i]?e.alert_colors[i]:e?.alert_color_preset&&xt[e.alert_color_preset]?xt[e.alert_color_preset][i]:bt[i]}const Ct=!0;function kt(t){const e=[];return!1===t.show_warning_levels&&!0===t.hide_markers_for_polygons&&e.push({id:"hide-markers-no-effect",severity:"warning",message:"'hide_markers_for_polygons' has no effect when 'show_warning_levels' is false.",suggestion:"Polygon entities will render as markers only. Remove 'hide_markers_for_polygons' or set 'show_warning_levels: true'."}),e}function Lt(t){if("string"!=typeof t)return;const e=t.trim();if(!e)return;if(/[\u0000-\u001f\u007f\s"'`\\]/.test(e))return;if(e.startsWith("/")){if(e.startsWith("//")||e.includes("\\"))return;return e}let i;try{i=new URL(e)}catch{return}return"http:"===i.protocol||"https:"===i.protocol?e:void 0}function Pt(t){return"number"==typeof t&&Number.isFinite(t)?t:void 0}function Tt(t,e,i){const n=document.createElement(t);return e&&(n.className=e),void 0!==i&&(n.textContent=i),n}const St=[8,8],Mt=new WeakMap;function At(t){return(t.getSize?.().x??1/0)<=480}function zt(t){const e=At(t);return{autoPanPaddingTopLeft:[79,e?24:16],autoPanPaddingBottomRight:St,...e?{autoPan:!1}:{}}}function Et(t,e){const i=e.getElement?.(),n=t.getContainer?.();if(!i||!n)return;const o=n.getBoundingClientRect(),s=79-(i.getBoundingClientRect().left-o.left);s>0&&t.panBy([-s,0],{animate:!1}),function(t,e){$t(t,e)}(t,i),function(t,e){if(At(t)||!t.on||!t.off)return;const i=Mt.get(t);i&&t.off("moveend",i);const n=()=>{t.off?.("moveend",n),Mt.get(t)===n&&Mt.delete(t),!1!==e.isConnected&&$t(t,e)};Mt.set(t,n),t.on("moveend",n)}(t,i)}function $t(t,e){const i=t.getContainer?.(),n=i?.querySelector?.(".fit-control");if(!i||!n)return;const o=n.getBoundingClientRect().bottom+12-e.getBoundingClientRect().top;o>0&&t.panBy([0,-o],{animate:!1})}const It=["device_tracker","person","geo_location"];function Ot(t){return It.includes(t)}function Bt(t){return t.split(".")[0]}function Zt(t,e){const i=Bt(t);if(!Ot(i))return null;if("geo_location"===i&&"unavailable"===e.state)return null;if(!function(t){const e=t.attributes.latitude,i=t.attributes.longitude;return"number"==typeof e&&"number"==typeof i&&!isNaN(e)&&!isNaN(i)&&e>=-90&&e<=90&&i>=-180&&i<=180}(e))return null;const n=e.attributes;return{entityId:t,domain:i,name:n.friendly_name||t,latitude:n.latitude,longitude:n.longitude,picture:n.entity_picture,state:e.state,gpsAccuracy:n.gps_accuracy,battery:n.battery,lastUpdated:e.last_updated}}function Nt(t,e){const i=[];for(const n of e){const e=t.states[n];if(!e){console.warn(`ABC Emergency Map: Source entity not found: ${n}`);continue}const o=e.attributes;Array.isArray(o.entity_ids)&&i.push(...o.entity_ids),Array.isArray(o.containing_entity_ids)&&i.push(...o.containing_entity_ids),o.entity_ids||o.containing_entity_ids||console.warn(`ABC Emergency Map: Source ${n} has no entity_ids or containing_entity_ids attribute`)}return[...new Set(i)]}class Dt{constructor(t){this._sourceByEntity=new Map,this._entitiesBySource=new Map;for(const[e,i]of Object.entries(t))this._set(e,i)}apply(t){t.entity_id.startsWith("geo_location.")&&(this._remove(t.entity_id),t.new_state&&this._set(t.entity_id,t.new_state))}getSourceNames(){return[...this._entitiesBySource.keys()].sort((t,e)=>t.localeCompare(e))}getEntityIds(t){const e=new Set;for(const i of t)for(const t of this._entitiesBySource.get(i)??[])e.add(t);return[...e]}_set(t,e){if(!t.startsWith("geo_location."))return;const i=e.attributes.source;if("string"!=typeof i||!i.trim())return;this._sourceByEntity.set(t,i);const n=this._entitiesBySource.get(i)??new Set;n.add(t),this._entitiesBySource.set(i,n)}_remove(t){const e=this._sourceByEntity.get(t);if(!e)return;this._sourceByEntity.delete(t);const i=this._entitiesBySource.get(e);i?.delete(t),0===i?.size&&this._entitiesBySource.delete(e)}}function Rt(t,e){return t.getEntityIds(e)}function Ht(t,e,i){const n=new Set,o=[],s=function(t,e){const i=[],n=new Set,o=[];e.entity&&o.push(e.entity),e.entities&&o.push(...e.entities);for(const e of o){if(n.has(e))continue;n.add(e);const o=t.states[e];if(!o)continue;const s=Zt(e,o);s&&i.push(s)}return i}(t,e);for(const t of s)n.has(t.entityId)||(n.add(t.entityId),o.push(t));if(e.geo_location_sources&&e.geo_location_sources.length>0){const i=Nt(t,e.geo_location_sources);for(const e of i){if(n.has(e))continue;n.add(e);const i=t.states[e];if(!i){console.warn(`ABC Emergency Map: Entity from source not found in hass.states: ${e}`);continue}const s=Zt(e,i);s?o.push(s):console.warn(`ABC Emergency Map: Entity ${e} has no valid coordinates`)}}const r=e.native_geo_location_sources??[];if(r.length>0&&i)for(const e of Rt(i,r)){if(n.has(e))continue;n.add(e);const i=t.states[e],s=i&&Zt(e,i);s&&o.push(s)}return o}const jt="data-prior-tabindex";function Ft(t){t.hasAttribute(jt)||t.setAttribute(jt,t.getAttribute("tabindex")??""),t.setAttribute("tabindex","-1"),t.setAttribute("aria-hidden","true");t.getRootNode().activeElement===t&&t.blur()}function Ut(t){if(t.classList.contains("zoom-hidden"))return;const e=t.getAttribute(jt);null!==e&&(""===e?t.removeAttribute("tabindex"):t.setAttribute("tabindex",e),t.removeAttribute(jt)),t.removeAttribute("aria-hidden")}function Wt(t,e){const i=yt[t.domain],n=Lt(t.picture),o=document.createElement("div");if(o.style.width=`${e}px`,o.style.height=`${e}px`,o.style.borderRadius="50%",o.style.boxShadow="0 2px 6px rgba(0,0,0,0.3)",n)return o.style.border=`3px solid ${i}`,o.style.backgroundSize="cover",o.style.backgroundPosition="center",o.style.backgroundImage=`url("${n}")`,o;o.style.backgroundColor=i,o.style.display="flex",o.style.alignItems="center",o.style.justifyContent="center",o.style.color="white",o.style.fontSize=.5*e+"px";const s=document.createElement("ha-icon");return s.setAttribute("icon",vt[t.domain]),s.style.setProperty("--mdc-icon-size",.6*e+"px"),o.appendChild(s),o}function Vt(t){const e=`popup-${t.entityId.replace(/\./g,"-")}`,i=document.createElement("article");i.className="entity-popup",i.setAttribute("role","dialog"),i.setAttribute("aria-labelledby",e);const n=Tt("h3","entity-popup-title",t.name);n.id=e,i.appendChild(n);const o=Tt("small","entity-popup-id",t.entityId);o.style.overflowWrap="anywhere",o.style.wordBreak="break-word",i.appendChild(o);const s=document.createElement("dl");s.className="entity-popup-details";const r=(t,e,i)=>{const n=Tt("dt",i,t),o=Tt("dd",void 0,e);s.appendChild(n),s.appendChild(o)};r("State",t.state,"sr-only");const a=Pt(t.battery);void 0!==a&&r("Battery",`${a}%`);const l=Pt(t.gpsAccuracy);return void 0!==l&&r("GPS Accuracy",`${l}m`),i.appendChild(s),i}class Gt{constructor(t){this._markers=new Map,this._markerSize=40,this._map=t}updateMarkers(t){const e=new Set(t.map(t=>t.entityId));for(const[t,i]of this._markers)e.has(t)||(i.remove(),this._markers.delete(t));for(const e of t)this._updateOrCreateMarker(e)}_updateOrCreateMarker(t){const e=[t.latitude,t.longitude],i=this._markers.get(t.entityId);if(i){i.setLatLng(e);const o=this._createIcon(t);i.setIcon(o);const s=i.getElement();s&&((n=s).classList.contains("zoom-hidden")?Ft(n):Ut(n)),i.setPopupContent(Vt(t))}else{const i=this._createIcon(t),n=L.marker(e,{icon:i}).bindPopup(Vt(t),{maxWidth:260,minWidth:200,className:"incident-popup-container",...zt(this._map)}).addTo(this._map);n.on("popupopen",t=>Et(this._map,t.popup)),n.bindTooltip(t.name,{permanent:!1,direction:"top",offset:[0,-this._markerSize/2]}),this._markers.set(t.entityId,n)}var n}_createIcon(t){return L.divIcon({className:"entity-marker",html:Wt(t,this._markerSize),iconSize:[this._markerSize,this._markerSize],iconAnchor:[this._markerSize/2,this._markerSize/2],popupAnchor:[0,-this._markerSize/2]})}getMarkerPositions(){const t=[];for(const e of this._markers.values()){const i=e.getLatLng();t.push([i.lat,i.lng])}return t}openMarkerPopup(t){const e=this._markers.get(t);return!!e&&(e.openPopup(),e.getElement()?.focus(),!0)}get markerCount(){return this._markers.size}setZoomVisibility(t){for(const e of this._markers.values()){const i=e.getElement();i&&(t?(i.classList.remove("zoom-hidden"),Ut(i)):(i.classList.add("zoom-hidden"),Ft(i)))}}clear(){for(const t of this._markers.values())t.remove();this._markers.clear()}destroy(){this.clear()}}function qt(t,e){return void 0===e||"unavailable"===e||!t.startsWith("geo_location.")&&"unknown"===e}const Kt=new class{constructor(){this._cache=new Map,this._debugLogging=!1}setDebugLogging(t){this._debugLogging=t}_hashGeometry(t){return t.coordinates?JSON.stringify(t.coordinates):JSON.stringify(t)}getExtent(t,e){if(!e)return 0;const i=this._hashGeometry(e),n=this._cache.get(t);if(n&&n.hash===i)return this._debugLogging&&console.debug(`ABC Emergency Map: Extent cache HIT for ${t}`),n.extent;const o=function(t){try{const e=L.geoJSON(t).getBounds();if(!e.isValid())return 0;const i=e.getNorthEast(),n=e.getSouthWest(),o=L.latLng(i.lat,n.lng).distanceTo(i),s=L.latLng(n.lat,i.lng).distanceTo(n);return Math.max(o,s)}catch{return console.warn("ABC Emergency Map: Failed to calculate polygon extent"),0}}(e);if(this._cache.set(t,{hash:i,extent:o}),this._debugLogging){console.debug(`ABC Emergency Map: Extent cache MISS for ${t} (${n?"geometry changed":"new entry"}), extent: ${Math.round(o)}m`)}return o}remove(t){this._cache.delete(t)}cleanup(t){let e=0;for(const i of this._cache.keys())t.has(i)||(this._cache.delete(i),e++);return e>0&&this._debugLogging&&console.debug(`ABC Emergency Map: Extent cache cleaned up ${e} stale entries`),e}clear(){this._cache.clear()}get size(){return this._cache.size}};function Jt(t){return Array.isArray(t)&&t.length>=2&&t.every(t=>"number"==typeof t&&Number.isFinite(t))}function Yt(t){return Array.isArray(t)&&t.length>=4&&t.every(Jt)}function Xt(t){return Array.isArray(t)&&t.length>0&&t.every(Yt)}function Qt(t){if(!t||"object"!=typeof t)return!1;const e=t;return"Polygon"===e.type?Xt(e.coordinates):"MultiPolygon"===e.type&&(Array.isArray(e.coordinates)&&e.coordinates.length>0&&e.coordinates.every(Xt))}let te=null;function ee(){if(null!==te)return te;const t=[],e="undefined"!=typeof window&&"cast"in window&&void 0!==window.cast?.framework;t.push(e);const i="undefined"!=typeof window&&"__onGCastApiAvailable"in window;t.push(i);const n="undefined"!=typeof navigator?navigator.userAgent:"",o=n.includes("CrKey")||n.includes("Chromecast");t.push(o);const s="undefined"!=typeof customElements&&void 0!==customElements.get("hc-main");t.push(s);const r="undefined"!=typeof window&&("cast.home-assistant.io"===window.location.hostname||window.location.pathname.includes("/cast"));return t.push(r),te=t.some(t=>t),te&&console.log("ABC Emergency Map: Cast environment detected",{hasCastFramework:e,hasGCastCallback:i,isChromecastUA:o,hasCastManager:s,isCastUrl:r}),te}var ie;function ne(t){return t&&t.__esModule&&Object.prototype.hasOwnProperty.call(t,"default")?t.default:t}!function(t){t.RESOURCE_LOAD_FAILED="RESOURCE_LOAD_FAILED",t.CORS_BLOCKED="CORS_BLOCKED",t.LITELEMENT_UNAVAILABLE="LITELEMENT_UNAVAILABLE",t.NETWORK_RESTRICTED="NETWORK_RESTRICTED",t.UNKNOWN="UNKNOWN"}(ie||(ie={}));var oe,se={exports:{}};var re=(oe||(oe=1,function(t){var e="1.9.4";function i(t){var e,i,n,o;for(i=1,n=arguments.length;i<n;i++)for(e in o=arguments[i])t[e]=o[e];return t}var n=Object.create||function(){function t(){}return function(e){return t.prototype=e,new t}}();function o(t,e){var i=Array.prototype.slice;if(t.bind)return t.bind.apply(t,i.call(arguments,1));var n=i.call(arguments,2);return function(){return t.apply(e,n.length?n.concat(i.call(arguments)):arguments)}}var s=0;function r(t){return"_leaflet_id"in t||(t._leaflet_id=++s),t._leaflet_id}function a(t,e,i){var n,o,s,r;return r=function(){n=!1,o&&(s.apply(i,o),o=!1)},s=function(){n?o=arguments:(t.apply(i,arguments),setTimeout(r,e),n=!0)},s}function l(t,e,i){var n=e[1],o=e[0],s=n-o;return t===n&&i?t:((t-o)%s+s)%s+o}function h(){return!1}function c(t,e){if(!1===e)return t;var i=Math.pow(10,void 0===e?6:e);return Math.round(t*i)/i}function d(t){return t.trim?t.trim():t.replace(/^\s+|\s+$/g,"")}function u(t){return d(t).split(/\s+/)}function p(t,e){for(var i in Object.prototype.hasOwnProperty.call(t,"options")||(t.options=t.options?n(t.options):{}),e)t.options[i]=e[i];return t.options}function _(t,e,i){var n=[];for(var o in t)n.push(encodeURIComponent(i?o.toUpperCase():o)+"="+encodeURIComponent(t[o]));return(e&&-1!==e.indexOf("?")?"&":"?")+n.join("&")}var m=/\{ *([\w_ -]+) *\}/g;function f(t,e){return t.replace(m,function(t,i){var n=e[i];if(void 0===n)throw new Error("No value provided for variable "+t);return"function"==typeof n&&(n=n(e)),n})}var g=Array.isArray||function(t){return"[object Array]"===Object.prototype.toString.call(t)};function v(t,e){for(var i=0;i<t.length;i++)if(t[i]===e)return i;return-1}var y="data:image/gif;base64,R0lGODlhAQABAAD/ACwAAAAAAQABAAACADs=";function b(t){return window["webkit"+t]||window["moz"+t]||window["ms"+t]}var x=0;function w(t){var e=+new Date,i=Math.max(0,16-(e-x));return x=e+i,window.setTimeout(t,i)}var C=window.requestAnimationFrame||b("RequestAnimationFrame")||w,k=window.cancelAnimationFrame||b("CancelAnimationFrame")||b("CancelRequestAnimationFrame")||function(t){window.clearTimeout(t)};function P(t,e,i){if(!i||C!==w)return C.call(window,o(t,e));t.call(e)}function T(t){t&&k.call(window,t)}var S={__proto__:null,extend:i,create:n,bind:o,get lastId(){return s},stamp:r,throttle:a,wrapNum:l,falseFn:h,formatNum:c,trim:d,splitWords:u,setOptions:p,getParamString:_,template:f,isArray:g,indexOf:v,emptyImageUrl:y,requestFn:C,cancelFn:k,requestAnimFrame:P,cancelAnimFrame:T};function M(){}function A(t){if("undefined"!=typeof L&&L&&L.Mixin){t=g(t)?t:[t];for(var e=0;e<t.length;e++)t[e]===L.Mixin.Events&&console.warn("Deprecated include of L.Mixin.Events: this property will be removed in future releases, please inherit from L.Evented instead.",(new Error).stack)}}M.extend=function(t){var e=function(){p(this),this.initialize&&this.initialize.apply(this,arguments),this.callInitHooks()},o=e.__super__=this.prototype,s=n(o);for(var r in s.constructor=e,e.prototype=s,this)Object.prototype.hasOwnProperty.call(this,r)&&"prototype"!==r&&"__super__"!==r&&(e[r]=this[r]);return t.statics&&i(e,t.statics),t.includes&&(A(t.includes),i.apply(null,[s].concat(t.includes))),i(s,t),delete s.statics,delete s.includes,s.options&&(s.options=o.options?n(o.options):{},i(s.options,t.options)),s._initHooks=[],s.callInitHooks=function(){if(!this._initHooksCalled){o.callInitHooks&&o.callInitHooks.call(this),this._initHooksCalled=!0;for(var t=0,e=s._initHooks.length;t<e;t++)s._initHooks[t].call(this)}},e},M.include=function(t){var e=this.prototype.options;return i(this.prototype,t),t.options&&(this.prototype.options=e,this.mergeOptions(t.options)),this},M.mergeOptions=function(t){return i(this.prototype.options,t),this},M.addInitHook=function(t){var e=Array.prototype.slice.call(arguments,1),i="function"==typeof t?t:function(){this[t].apply(this,e)};return this.prototype._initHooks=this.prototype._initHooks||[],this.prototype._initHooks.push(i),this};var z={on:function(t,e,i){if("object"==typeof t)for(var n in t)this._on(n,t[n],e);else for(var o=0,s=(t=u(t)).length;o<s;o++)this._on(t[o],e,i);return this},off:function(t,e,i){if(arguments.length)if("object"==typeof t)for(var n in t)this._off(n,t[n],e);else{t=u(t);for(var o=1===arguments.length,s=0,r=t.length;s<r;s++)o?this._off(t[s]):this._off(t[s],e,i)}else delete this._events;return this},_on:function(t,e,i,n){if("function"==typeof e){if(!1===this._listens(t,e,i)){i===this&&(i=void 0);var o={fn:e,ctx:i};n&&(o.once=!0),this._events=this._events||{},this._events[t]=this._events[t]||[],this._events[t].push(o)}}else console.warn("wrong listener type: "+typeof e)},_off:function(t,e,i){var n,o,s;if(this._events&&(n=this._events[t]))if(1!==arguments.length)if("function"==typeof e){var r=this._listens(t,e,i);!1!==r&&(this._firingCount&&(n[r].fn=h,this._events[t]=n=n.slice()),n.splice(r,1))}else console.warn("wrong listener type: "+typeof e);else{if(this._firingCount)for(o=0,s=n.length;o<s;o++)n[o].fn=h;delete this._events[t]}},fire:function(t,e,n){if(!this.listens(t,n))return this;var o=i({},e,{type:t,target:this,sourceTarget:e&&e.sourceTarget||this});if(this._events){var s=this._events[t];if(s){this._firingCount=this._firingCount+1||1;for(var r=0,a=s.length;r<a;r++){var l=s[r],h=l.fn;l.once&&this.off(t,h,l.ctx),h.call(l.ctx||this,o)}this._firingCount--}}return n&&this._propagateEvent(o),this},listens:function(t,e,i,n){"string"!=typeof t&&console.warn('"string" type argument expected');var o=e;"function"!=typeof e&&(n=!!e,o=void 0,i=void 0);var s=this._events&&this._events[t];if(s&&s.length&&!1!==this._listens(t,o,i))return!0;if(n)for(var r in this._eventParents)if(this._eventParents[r].listens(t,e,i,n))return!0;return!1},_listens:function(t,e,i){if(!this._events)return!1;var n=this._events[t]||[];if(!e)return!!n.length;i===this&&(i=void 0);for(var o=0,s=n.length;o<s;o++)if(n[o].fn===e&&n[o].ctx===i)return o;return!1},once:function(t,e,i){if("object"==typeof t)for(var n in t)this._on(n,t[n],e,!0);else for(var o=0,s=(t=u(t)).length;o<s;o++)this._on(t[o],e,i,!0);return this},addEventParent:function(t){return this._eventParents=this._eventParents||{},this._eventParents[r(t)]=t,this},removeEventParent:function(t){return this._eventParents&&delete this._eventParents[r(t)],this},_propagateEvent:function(t){for(var e in this._eventParents)this._eventParents[e].fire(t.type,i({layer:t.target,propagatedFrom:t.target},t),!0)}};z.addEventListener=z.on,z.removeEventListener=z.clearAllEventListeners=z.off,z.addOneTimeEventListener=z.once,z.fireEvent=z.fire,z.hasEventListeners=z.listens;var E=M.extend(z);function $(t,e,i){this.x=i?Math.round(t):t,this.y=i?Math.round(e):e}var I=Math.trunc||function(t){return t>0?Math.floor(t):Math.ceil(t)};function O(t,e,i){return t instanceof $?t:g(t)?new $(t[0],t[1]):null==t?t:"object"==typeof t&&"x"in t&&"y"in t?new $(t.x,t.y):new $(t,e,i)}function B(t,e){if(t)for(var i=e?[t,e]:t,n=0,o=i.length;n<o;n++)this.extend(i[n])}function Z(t,e){return!t||t instanceof B?t:new B(t,e)}function N(t,e){if(t)for(var i=e?[t,e]:t,n=0,o=i.length;n<o;n++)this.extend(i[n])}function D(t,e){return t instanceof N?t:new N(t,e)}function R(t,e,i){if(isNaN(t)||isNaN(e))throw new Error("Invalid LatLng object: ("+t+", "+e+")");this.lat=+t,this.lng=+e,void 0!==i&&(this.alt=+i)}function H(t,e,i){return t instanceof R?t:g(t)&&"object"!=typeof t[0]?3===t.length?new R(t[0],t[1],t[2]):2===t.length?new R(t[0],t[1]):null:null==t?t:"object"==typeof t&&"lat"in t?new R(t.lat,"lng"in t?t.lng:t.lon,t.alt):void 0===e?null:new R(t,e,i)}$.prototype={clone:function(){return new $(this.x,this.y)},add:function(t){return this.clone()._add(O(t))},_add:function(t){return this.x+=t.x,this.y+=t.y,this},subtract:function(t){return this.clone()._subtract(O(t))},_subtract:function(t){return this.x-=t.x,this.y-=t.y,this},divideBy:function(t){return this.clone()._divideBy(t)},_divideBy:function(t){return this.x/=t,this.y/=t,this},multiplyBy:function(t){return this.clone()._multiplyBy(t)},_multiplyBy:function(t){return this.x*=t,this.y*=t,this},scaleBy:function(t){return new $(this.x*t.x,this.y*t.y)},unscaleBy:function(t){return new $(this.x/t.x,this.y/t.y)},round:function(){return this.clone()._round()},_round:function(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this},floor:function(){return this.clone()._floor()},_floor:function(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this},ceil:function(){return this.clone()._ceil()},_ceil:function(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this},trunc:function(){return this.clone()._trunc()},_trunc:function(){return this.x=I(this.x),this.y=I(this.y),this},distanceTo:function(t){var e=(t=O(t)).x-this.x,i=t.y-this.y;return Math.sqrt(e*e+i*i)},equals:function(t){return(t=O(t)).x===this.x&&t.y===this.y},contains:function(t){return t=O(t),Math.abs(t.x)<=Math.abs(this.x)&&Math.abs(t.y)<=Math.abs(this.y)},toString:function(){return"Point("+c(this.x)+", "+c(this.y)+")"}},B.prototype={extend:function(t){var e,i;if(!t)return this;if(t instanceof $||"number"==typeof t[0]||"x"in t)e=i=O(t);else if(i=(t=Z(t)).max,!(e=t.min)||!i)return this;return this.min||this.max?(this.min.x=Math.min(e.x,this.min.x),this.max.x=Math.max(i.x,this.max.x),this.min.y=Math.min(e.y,this.min.y),this.max.y=Math.max(i.y,this.max.y)):(this.min=e.clone(),this.max=i.clone()),this},getCenter:function(t){return O((this.min.x+this.max.x)/2,(this.min.y+this.max.y)/2,t)},getBottomLeft:function(){return O(this.min.x,this.max.y)},getTopRight:function(){return O(this.max.x,this.min.y)},getTopLeft:function(){return this.min},getBottomRight:function(){return this.max},getSize:function(){return this.max.subtract(this.min)},contains:function(t){var e,i;return(t="number"==typeof t[0]||t instanceof $?O(t):Z(t))instanceof B?(e=t.min,i=t.max):e=i=t,e.x>=this.min.x&&i.x<=this.max.x&&e.y>=this.min.y&&i.y<=this.max.y},intersects:function(t){t=Z(t);var e=this.min,i=this.max,n=t.min,o=t.max;return o.x>=e.x&&n.x<=i.x&&o.y>=e.y&&n.y<=i.y},overlaps:function(t){t=Z(t);var e=this.min,i=this.max,n=t.min,o=t.max;return o.x>e.x&&n.x<i.x&&o.y>e.y&&n.y<i.y},isValid:function(){return!(!this.min||!this.max)},pad:function(t){var e=this.min,i=this.max,n=Math.abs(e.x-i.x)*t,o=Math.abs(e.y-i.y)*t;return Z(O(e.x-n,e.y-o),O(i.x+n,i.y+o))},equals:function(t){return!!t&&(t=Z(t),this.min.equals(t.getTopLeft())&&this.max.equals(t.getBottomRight()))}},N.prototype={extend:function(t){var e,i,n=this._southWest,o=this._northEast;if(t instanceof R)e=t,i=t;else{if(!(t instanceof N))return t?this.extend(H(t)||D(t)):this;if(i=t._northEast,!(e=t._southWest)||!i)return this}return n||o?(n.lat=Math.min(e.lat,n.lat),n.lng=Math.min(e.lng,n.lng),o.lat=Math.max(i.lat,o.lat),o.lng=Math.max(i.lng,o.lng)):(this._southWest=new R(e.lat,e.lng),this._northEast=new R(i.lat,i.lng)),this},pad:function(t){var e=this._southWest,i=this._northEast,n=Math.abs(e.lat-i.lat)*t,o=Math.abs(e.lng-i.lng)*t;return new N(new R(e.lat-n,e.lng-o),new R(i.lat+n,i.lng+o))},getCenter:function(){return new R((this._southWest.lat+this._northEast.lat)/2,(this._southWest.lng+this._northEast.lng)/2)},getSouthWest:function(){return this._southWest},getNorthEast:function(){return this._northEast},getNorthWest:function(){return new R(this.getNorth(),this.getWest())},getSouthEast:function(){return new R(this.getSouth(),this.getEast())},getWest:function(){return this._southWest.lng},getSouth:function(){return this._southWest.lat},getEast:function(){return this._northEast.lng},getNorth:function(){return this._northEast.lat},contains:function(t){t="number"==typeof t[0]||t instanceof R||"lat"in t?H(t):D(t);var e,i,n=this._southWest,o=this._northEast;return t instanceof N?(e=t.getSouthWest(),i=t.getNorthEast()):e=i=t,e.lat>=n.lat&&i.lat<=o.lat&&e.lng>=n.lng&&i.lng<=o.lng},intersects:function(t){t=D(t);var e=this._southWest,i=this._northEast,n=t.getSouthWest(),o=t.getNorthEast();return o.lat>=e.lat&&n.lat<=i.lat&&o.lng>=e.lng&&n.lng<=i.lng},overlaps:function(t){t=D(t);var e=this._southWest,i=this._northEast,n=t.getSouthWest(),o=t.getNorthEast();return o.lat>e.lat&&n.lat<i.lat&&o.lng>e.lng&&n.lng<i.lng},toBBoxString:function(){return[this.getWest(),this.getSouth(),this.getEast(),this.getNorth()].join(",")},equals:function(t,e){return!!t&&(t=D(t),this._southWest.equals(t.getSouthWest(),e)&&this._northEast.equals(t.getNorthEast(),e))},isValid:function(){return!(!this._southWest||!this._northEast)}},R.prototype={equals:function(t,e){return!!t&&(t=H(t),Math.max(Math.abs(this.lat-t.lat),Math.abs(this.lng-t.lng))<=(void 0===e?1e-9:e))},toString:function(t){return"LatLng("+c(this.lat,t)+", "+c(this.lng,t)+")"},distanceTo:function(t){return F.distance(this,H(t))},wrap:function(){return F.wrapLatLng(this)},toBounds:function(t){var e=180*t/40075017,i=e/Math.cos(Math.PI/180*this.lat);return D([this.lat-e,this.lng-i],[this.lat+e,this.lng+i])},clone:function(){return new R(this.lat,this.lng,this.alt)}};var j={latLngToPoint:function(t,e){var i=this.projection.project(t),n=this.scale(e);return this.transformation._transform(i,n)},pointToLatLng:function(t,e){var i=this.scale(e),n=this.transformation.untransform(t,i);return this.projection.unproject(n)},project:function(t){return this.projection.project(t)},unproject:function(t){return this.projection.unproject(t)},scale:function(t){return 256*Math.pow(2,t)},zoom:function(t){return Math.log(t/256)/Math.LN2},getProjectedBounds:function(t){if(this.infinite)return null;var e=this.projection.bounds,i=this.scale(t);return new B(this.transformation.transform(e.min,i),this.transformation.transform(e.max,i))},infinite:!1,wrapLatLng:function(t){var e=this.wrapLng?l(t.lng,this.wrapLng,!0):t.lng;return new R(this.wrapLat?l(t.lat,this.wrapLat,!0):t.lat,e,t.alt)},wrapLatLngBounds:function(t){var e=t.getCenter(),i=this.wrapLatLng(e),n=e.lat-i.lat,o=e.lng-i.lng;if(0===n&&0===o)return t;var s=t.getSouthWest(),r=t.getNorthEast();return new N(new R(s.lat-n,s.lng-o),new R(r.lat-n,r.lng-o))}},F=i({},j,{wrapLng:[-180,180],R:6371e3,distance:function(t,e){var i=Math.PI/180,n=t.lat*i,o=e.lat*i,s=Math.sin((e.lat-t.lat)*i/2),r=Math.sin((e.lng-t.lng)*i/2),a=s*s+Math.cos(n)*Math.cos(o)*r*r,l=2*Math.atan2(Math.sqrt(a),Math.sqrt(1-a));return this.R*l}}),U=6378137,W={R:U,MAX_LATITUDE:85.0511287798,project:function(t){var e=Math.PI/180,i=this.MAX_LATITUDE,n=Math.max(Math.min(i,t.lat),-i),o=Math.sin(n*e);return new $(this.R*t.lng*e,this.R*Math.log((1+o)/(1-o))/2)},unproject:function(t){var e=180/Math.PI;return new R((2*Math.atan(Math.exp(t.y/this.R))-Math.PI/2)*e,t.x*e/this.R)},bounds:function(){var t=U*Math.PI;return new B([-t,-t],[t,t])}()};function V(t,e,i,n){if(g(t))return this._a=t[0],this._b=t[1],this._c=t[2],void(this._d=t[3]);this._a=t,this._b=e,this._c=i,this._d=n}function G(t,e,i,n){return new V(t,e,i,n)}V.prototype={transform:function(t,e){return this._transform(t.clone(),e)},_transform:function(t,e){return t.x=(e=e||1)*(this._a*t.x+this._b),t.y=e*(this._c*t.y+this._d),t},untransform:function(t,e){return new $((t.x/(e=e||1)-this._b)/this._a,(t.y/e-this._d)/this._c)}};var q=i({},F,{code:"EPSG:3857",projection:W,transformation:function(){var t=.5/(Math.PI*W.R);return G(t,.5,-t,.5)}()}),K=i({},q,{code:"EPSG:900913"});function J(t){return document.createElementNS("http://www.w3.org/2000/svg",t)}function Y(t,e){var i,n,o,s,r,a,l="";for(i=0,o=t.length;i<o;i++){for(n=0,s=(r=t[i]).length;n<s;n++)l+=(n?"L":"M")+(a=r[n]).x+" "+a.y;l+=e?Zt.svg?"z":"x":""}return l||"M0 0"}var X,Q=document.documentElement.style,tt="ActiveXObject"in window,et=tt&&!document.addEventListener,it="msLaunchUri"in navigator&&!("documentMode"in document),nt=Bt("webkit"),ot=Bt("android"),st=Bt("android 2")||Bt("android 3"),rt=parseInt(/WebKit\/([0-9]+)|$/.exec(navigator.userAgent)[1],10),at=ot&&Bt("Google")&&rt<537&&!("AudioNode"in window),lt=!!window.opera,ht=!it&&Bt("chrome"),ct=Bt("gecko")&&!nt&&!lt&&!tt,dt=!ht&&Bt("safari"),ut=Bt("phantom"),pt="OTransition"in Q,_t=0===navigator.platform.indexOf("Win"),mt=tt&&"transition"in Q,ft="WebKitCSSMatrix"in window&&"m11"in new window.WebKitCSSMatrix&&!st,gt="MozPerspective"in Q,vt=!window.L_DISABLE_3D&&(mt||ft||gt)&&!pt&&!ut,yt="undefined"!=typeof orientation||Bt("mobile"),bt=yt&&nt,xt=yt&&ft,wt=!window.PointerEvent&&window.MSPointerEvent,Ct=!(!window.PointerEvent&&!wt),kt="ontouchstart"in window||!!window.TouchEvent,Lt=!window.L_NO_TOUCH&&(kt||Ct),Pt=yt&&lt,Tt=yt&&ct,St=(window.devicePixelRatio||window.screen.deviceXDPI/window.screen.logicalXDPI)>1,Mt=function(){var t=!1;try{var e=Object.defineProperty({},"passive",{get:function(){t=!0}});window.addEventListener("testPassiveEventSupport",h,e),window.removeEventListener("testPassiveEventSupport",h,e)}catch(t){}return t}(),At=!!document.createElement("canvas").getContext,zt=!(!document.createElementNS||!J("svg").createSVGRect),Et=!!zt&&((X=document.createElement("div")).innerHTML="<svg/>","http://www.w3.org/2000/svg"===(X.firstChild&&X.firstChild.namespaceURI)),$t=!zt&&function(){try{var t=document.createElement("div");t.innerHTML='<v:shape adj="1"/>';var e=t.firstChild;return e.style.behavior="url(#default#VML)",e&&"object"==typeof e.adj}catch(t){return!1}}(),It=0===navigator.platform.indexOf("Mac"),Ot=0===navigator.platform.indexOf("Linux");function Bt(t){return navigator.userAgent.toLowerCase().indexOf(t)>=0}var Zt={ie:tt,ielt9:et,edge:it,webkit:nt,android:ot,android23:st,androidStock:at,opera:lt,chrome:ht,gecko:ct,safari:dt,phantom:ut,opera12:pt,win:_t,ie3d:mt,webkit3d:ft,gecko3d:gt,any3d:vt,mobile:yt,mobileWebkit:bt,mobileWebkit3d:xt,msPointer:wt,pointer:Ct,touch:Lt,touchNative:kt,mobileOpera:Pt,mobileGecko:Tt,retina:St,passiveEvents:Mt,canvas:At,svg:zt,vml:$t,inlineSvg:Et,mac:It,linux:Ot},Nt=Zt.msPointer?"MSPointerDown":"pointerdown",Dt=Zt.msPointer?"MSPointerMove":"pointermove",Rt=Zt.msPointer?"MSPointerUp":"pointerup",Ht=Zt.msPointer?"MSPointerCancel":"pointercancel",jt={touchstart:Nt,touchmove:Dt,touchend:Rt,touchcancel:Ht},Ft={touchstart:Qt,touchmove:Xt,touchend:Xt,touchcancel:Xt},Ut={},Wt=!1;function Vt(t,e,i){return"touchstart"===e&&Yt(),Ft[e]?(i=Ft[e].bind(this,i),t.addEventListener(jt[e],i,!1),i):(console.warn("wrong event specified:",e),h)}function Gt(t,e,i){jt[e]?t.removeEventListener(jt[e],i,!1):console.warn("wrong event specified:",e)}function qt(t){Ut[t.pointerId]=t}function Kt(t){Ut[t.pointerId]&&(Ut[t.pointerId]=t)}function Jt(t){delete Ut[t.pointerId]}function Yt(){Wt||(document.addEventListener(Nt,qt,!0),document.addEventListener(Dt,Kt,!0),document.addEventListener(Rt,Jt,!0),document.addEventListener(Ht,Jt,!0),Wt=!0)}function Xt(t,e){if(e.pointerType!==(e.MSPOINTER_TYPE_MOUSE||"mouse")){for(var i in e.touches=[],Ut)e.touches.push(Ut[i]);e.changedTouches=[e],t(e)}}function Qt(t,e){e.MSPOINTER_TYPE_TOUCH&&e.pointerType===e.MSPOINTER_TYPE_TOUCH&&qe(e),Xt(t,e)}function te(t){var e,i,n={};for(i in t)n[i]=(e=t[i])&&e.bind?e.bind(t):e;return t=n,n.type="dblclick",n.detail=2,n.isTrusted=!1,n._simulated=!0,n}var ee=200;function ie(t,e){t.addEventListener("dblclick",e);var i,n=0;function o(t){if(1===t.detail){if("mouse"!==t.pointerType&&(!t.sourceCapabilities||t.sourceCapabilities.firesTouchEvents)){var o=Je(t);if(!o.some(function(t){return t instanceof HTMLLabelElement&&t.attributes.for})||o.some(function(t){return t instanceof HTMLInputElement||t instanceof HTMLSelectElement})){var s=Date.now();s-n<=ee?2===++i&&e(te(t)):i=1,n=s}}}else i=t.detail}return t.addEventListener("click",o),{dblclick:e,simDblclick:o}}function ne(t,e){t.removeEventListener("dblclick",e.dblclick),t.removeEventListener("click",e.simDblclick)}var oe,se,re,ae,le,he=Pe(["transform","webkitTransform","OTransform","MozTransform","msTransform"]),ce=Pe(["webkitTransition","transition","OTransition","MozTransition","msTransition"]),de="webkitTransition"===ce||"OTransition"===ce?ce+"End":"transitionend";function ue(t){return"string"==typeof t?document.getElementById(t):t}function pe(t,e){var i=t.style[e]||t.currentStyle&&t.currentStyle[e];if((!i||"auto"===i)&&document.defaultView){var n=document.defaultView.getComputedStyle(t,null);i=n?n[e]:null}return"auto"===i?null:i}function _e(t,e,i){var n=document.createElement(t);return n.className=e||"",i&&i.appendChild(n),n}function me(t){var e=t.parentNode;e&&e.removeChild(t)}function fe(t){for(;t.firstChild;)t.removeChild(t.firstChild)}function ge(t){var e=t.parentNode;e&&e.lastChild!==t&&e.appendChild(t)}function ve(t){var e=t.parentNode;e&&e.firstChild!==t&&e.insertBefore(t,e.firstChild)}function ye(t,e){if(void 0!==t.classList)return t.classList.contains(e);var i=Ce(t);return i.length>0&&new RegExp("(^|\\s)"+e+"(\\s|$)").test(i)}function be(t,e){if(void 0!==t.classList)for(var i=u(e),n=0,o=i.length;n<o;n++)t.classList.add(i[n]);else if(!ye(t,e)){var s=Ce(t);we(t,(s?s+" ":"")+e)}}function xe(t,e){void 0!==t.classList?t.classList.remove(e):we(t,d((" "+Ce(t)+" ").replace(" "+e+" "," ")))}function we(t,e){void 0===t.className.baseVal?t.className=e:t.className.baseVal=e}function Ce(t){return t.correspondingElement&&(t=t.correspondingElement),void 0===t.className.baseVal?t.className:t.className.baseVal}function ke(t,e){"opacity"in t.style?t.style.opacity=e:"filter"in t.style&&Le(t,e)}function Le(t,e){var i=!1,n="DXImageTransform.Microsoft.Alpha";try{i=t.filters.item(n)}catch(t){if(1===e)return}e=Math.round(100*e),i?(i.Enabled=100!==e,i.Opacity=e):t.style.filter+=" progid:"+n+"(opacity="+e+")"}function Pe(t){for(var e=document.documentElement.style,i=0;i<t.length;i++)if(t[i]in e)return t[i];return!1}function Te(t,e,i){var n=e||new $(0,0);t.style[he]=(Zt.ie3d?"translate("+n.x+"px,"+n.y+"px)":"translate3d("+n.x+"px,"+n.y+"px,0)")+(i?" scale("+i+")":"")}function Se(t,e){t._leaflet_pos=e,Zt.any3d?Te(t,e):(t.style.left=e.x+"px",t.style.top=e.y+"px")}function Me(t){return t._leaflet_pos||new $(0,0)}if("onselectstart"in document)oe=function(){Ne(window,"selectstart",qe)},se=function(){Re(window,"selectstart",qe)};else{var Ae=Pe(["userSelect","WebkitUserSelect","OUserSelect","MozUserSelect","msUserSelect"]);oe=function(){if(Ae){var t=document.documentElement.style;re=t[Ae],t[Ae]="none"}},se=function(){Ae&&(document.documentElement.style[Ae]=re,re=void 0)}}function ze(){Ne(window,"dragstart",qe)}function Ee(){Re(window,"dragstart",qe)}function $e(t){for(;-1===t.tabIndex;)t=t.parentNode;t.style&&(Ie(),ae=t,le=t.style.outlineStyle,t.style.outlineStyle="none",Ne(window,"keydown",Ie))}function Ie(){ae&&(ae.style.outlineStyle=le,ae=void 0,le=void 0,Re(window,"keydown",Ie))}function Oe(t){do{t=t.parentNode}while(!(t.offsetWidth&&t.offsetHeight||t===document.body));return t}function Be(t){var e=t.getBoundingClientRect();return{x:e.width/t.offsetWidth||1,y:e.height/t.offsetHeight||1,boundingClientRect:e}}var Ze={__proto__:null,TRANSFORM:he,TRANSITION:ce,TRANSITION_END:de,get:ue,getStyle:pe,create:_e,remove:me,empty:fe,toFront:ge,toBack:ve,hasClass:ye,addClass:be,removeClass:xe,setClass:we,getClass:Ce,setOpacity:ke,testProp:Pe,setTransform:Te,setPosition:Se,getPosition:Me,get disableTextSelection(){return oe},get enableTextSelection(){return se},disableImageDrag:ze,enableImageDrag:Ee,preventOutline:$e,restoreOutline:Ie,getSizedParentNode:Oe,getScale:Be};function Ne(t,e,i,n){if(e&&"object"==typeof e)for(var o in e)Fe(t,o,e[o],i);else for(var s=0,r=(e=u(e)).length;s<r;s++)Fe(t,e[s],i,n);return this}var De="_leaflet_events";function Re(t,e,i,n){if(1===arguments.length)He(t),delete t[De];else if(e&&"object"==typeof e)for(var o in e)Ue(t,o,e[o],i);else if(e=u(e),2===arguments.length)He(t,function(t){return-1!==v(e,t)});else for(var s=0,r=e.length;s<r;s++)Ue(t,e[s],i,n);return this}function He(t,e){for(var i in t[De]){var n=i.split(/\d/)[0];e&&!e(n)||Ue(t,n,null,null,i)}}var je={mouseenter:"mouseover",mouseleave:"mouseout",wheel:!("onwheel"in window)&&"mousewheel"};function Fe(t,e,i,n){var o=e+r(i)+(n?"_"+r(n):"");if(t[De]&&t[De][o])return this;var s=function(e){return i.call(n||t,e||window.event)},a=s;!Zt.touchNative&&Zt.pointer&&0===e.indexOf("touch")?s=Vt(t,e,s):Zt.touch&&"dblclick"===e?s=ie(t,s):"addEventListener"in t?"touchstart"===e||"touchmove"===e||"wheel"===e||"mousewheel"===e?t.addEventListener(je[e]||e,s,!!Zt.passiveEvents&&{passive:!1}):"mouseenter"===e||"mouseleave"===e?(s=function(e){e=e||window.event,ti(t,e)&&a(e)},t.addEventListener(je[e],s,!1)):t.addEventListener(e,a,!1):t.attachEvent("on"+e,s),t[De]=t[De]||{},t[De][o]=s}function Ue(t,e,i,n,o){o=o||e+r(i)+(n?"_"+r(n):"");var s=t[De]&&t[De][o];if(!s)return this;!Zt.touchNative&&Zt.pointer&&0===e.indexOf("touch")?Gt(t,e,s):Zt.touch&&"dblclick"===e?ne(t,s):"removeEventListener"in t?t.removeEventListener(je[e]||e,s,!1):t.detachEvent("on"+e,s),t[De][o]=null}function We(t){return t.stopPropagation?t.stopPropagation():t.originalEvent?t.originalEvent._stopped=!0:t.cancelBubble=!0,this}function Ve(t){return Fe(t,"wheel",We),this}function Ge(t){return Ne(t,"mousedown touchstart dblclick contextmenu",We),t._leaflet_disable_click=!0,this}function qe(t){return t.preventDefault?t.preventDefault():t.returnValue=!1,this}function Ke(t){return qe(t),We(t),this}function Je(t){if(t.composedPath)return t.composedPath();for(var e=[],i=t.target;i;)e.push(i),i=i.parentNode;return e}function Ye(t,e){if(!e)return new $(t.clientX,t.clientY);var i=Be(e),n=i.boundingClientRect;return new $((t.clientX-n.left)/i.x-e.clientLeft,(t.clientY-n.top)/i.y-e.clientTop)}var Xe=Zt.linux&&Zt.chrome?window.devicePixelRatio:Zt.mac?3*window.devicePixelRatio:window.devicePixelRatio>0?2*window.devicePixelRatio:1;function Qe(t){return Zt.edge?t.wheelDeltaY/2:t.deltaY&&0===t.deltaMode?-t.deltaY/Xe:t.deltaY&&1===t.deltaMode?20*-t.deltaY:t.deltaY&&2===t.deltaMode?60*-t.deltaY:t.deltaX||t.deltaZ?0:t.wheelDelta?(t.wheelDeltaY||t.wheelDelta)/2:t.detail&&Math.abs(t.detail)<32765?20*-t.detail:t.detail?t.detail/-32765*60:0}function ti(t,e){var i=e.relatedTarget;if(!i)return!0;try{for(;i&&i!==t;)i=i.parentNode}catch(t){return!1}return i!==t}var ei={__proto__:null,on:Ne,off:Re,stopPropagation:We,disableScrollPropagation:Ve,disableClickPropagation:Ge,preventDefault:qe,stop:Ke,getPropagationPath:Je,getMousePosition:Ye,getWheelDelta:Qe,isExternalTarget:ti,addListener:Ne,removeListener:Re},ii=E.extend({run:function(t,e,i,n){this.stop(),this._el=t,this._inProgress=!0,this._duration=i||.25,this._easeOutPower=1/Math.max(n||.5,.2),this._startPos=Me(t),this._offset=e.subtract(this._startPos),this._startTime=+new Date,this.fire("start"),this._animate()},stop:function(){this._inProgress&&(this._step(!0),this._complete())},_animate:function(){this._animId=P(this._animate,this),this._step()},_step:function(t){var e=+new Date-this._startTime,i=1e3*this._duration;e<i?this._runFrame(this._easeOut(e/i),t):(this._runFrame(1),this._complete())},_runFrame:function(t,e){var i=this._startPos.add(this._offset.multiplyBy(t));e&&i._round(),Se(this._el,i),this.fire("step")},_complete:function(){T(this._animId),this._inProgress=!1,this.fire("end")},_easeOut:function(t){return 1-Math.pow(1-t,this._easeOutPower)}}),ni=E.extend({options:{crs:q,center:void 0,zoom:void 0,minZoom:void 0,maxZoom:void 0,layers:[],maxBounds:void 0,renderer:void 0,zoomAnimation:!0,zoomAnimationThreshold:4,fadeAnimation:!0,markerZoomAnimation:!0,transform3DLimit:8388608,zoomSnap:1,zoomDelta:1,trackResize:!0},initialize:function(t,e){e=p(this,e),this._handlers=[],this._layers={},this._zoomBoundLayers={},this._sizeChanged=!0,this._initContainer(t),this._initLayout(),this._onResize=o(this._onResize,this),this._initEvents(),e.maxBounds&&this.setMaxBounds(e.maxBounds),void 0!==e.zoom&&(this._zoom=this._limitZoom(e.zoom)),e.center&&void 0!==e.zoom&&this.setView(H(e.center),e.zoom,{reset:!0}),this.callInitHooks(),this._zoomAnimated=ce&&Zt.any3d&&!Zt.mobileOpera&&this.options.zoomAnimation,this._zoomAnimated&&(this._createAnimProxy(),Ne(this._proxy,de,this._catchTransitionEnd,this)),this._addLayers(this.options.layers)},setView:function(t,e,n){return e=void 0===e?this._zoom:this._limitZoom(e),t=this._limitCenter(H(t),e,this.options.maxBounds),n=n||{},this._stop(),this._loaded&&!n.reset&&!0!==n&&(void 0!==n.animate&&(n.zoom=i({animate:n.animate},n.zoom),n.pan=i({animate:n.animate,duration:n.duration},n.pan)),this._zoom!==e?this._tryAnimatedZoom&&this._tryAnimatedZoom(t,e,n.zoom):this._tryAnimatedPan(t,n.pan))?(clearTimeout(this._sizeTimer),this):(this._resetView(t,e,n.pan&&n.pan.noMoveStart),this)},setZoom:function(t,e){return this._loaded?this.setView(this.getCenter(),t,{zoom:e}):(this._zoom=t,this)},zoomIn:function(t,e){return this.setZoom(this._zoom+(t=t||(Zt.any3d?this.options.zoomDelta:1)),e)},zoomOut:function(t,e){return this.setZoom(this._zoom-(t=t||(Zt.any3d?this.options.zoomDelta:1)),e)},setZoomAround:function(t,e,i){var n=this.getZoomScale(e),o=this.getSize().divideBy(2),s=(t instanceof $?t:this.latLngToContainerPoint(t)).subtract(o).multiplyBy(1-1/n),r=this.containerPointToLatLng(o.add(s));return this.setView(r,e,{zoom:i})},_getBoundsCenterZoom:function(t,e){e=e||{},t=t.getBounds?t.getBounds():D(t);var i=O(e.paddingTopLeft||e.padding||[0,0]),n=O(e.paddingBottomRight||e.padding||[0,0]),o=this.getBoundsZoom(t,!1,i.add(n));if((o="number"==typeof e.maxZoom?Math.min(e.maxZoom,o):o)===1/0)return{center:t.getCenter(),zoom:o};var s=n.subtract(i).divideBy(2),r=this.project(t.getSouthWest(),o),a=this.project(t.getNorthEast(),o);return{center:this.unproject(r.add(a).divideBy(2).add(s),o),zoom:o}},fitBounds:function(t,e){if(!(t=D(t)).isValid())throw new Error("Bounds are not valid.");var i=this._getBoundsCenterZoom(t,e);return this.setView(i.center,i.zoom,e)},fitWorld:function(t){return this.fitBounds([[-90,-180],[90,180]],t)},panTo:function(t,e){return this.setView(t,this._zoom,{pan:e})},panBy:function(t,e){if(e=e||{},!(t=O(t).round()).x&&!t.y)return this.fire("moveend");if(!0!==e.animate&&!this.getSize().contains(t))return this._resetView(this.unproject(this.project(this.getCenter()).add(t)),this.getZoom()),this;if(this._panAnim||(this._panAnim=new ii,this._panAnim.on({step:this._onPanTransitionStep,end:this._onPanTransitionEnd},this)),e.noMoveStart||this.fire("movestart"),!1!==e.animate){be(this._mapPane,"leaflet-pan-anim");var i=this._getMapPanePos().subtract(t).round();this._panAnim.run(this._mapPane,i,e.duration||.25,e.easeLinearity)}else this._rawPanBy(t),this.fire("move").fire("moveend");return this},flyTo:function(t,e,i){if(!1===(i=i||{}).animate||!Zt.any3d)return this.setView(t,e,i);this._stop();var n=this.project(this.getCenter()),o=this.project(t),s=this.getSize(),r=this._zoom;t=H(t),e=void 0===e?r:e;var a=Math.max(s.x,s.y),l=a*this.getZoomScale(r,e),h=o.distanceTo(n)||1,c=1.42,d=c*c;function u(t){var e=(l*l-a*a+(t?-1:1)*d*d*h*h)/(2*(t?l:a)*d*h),i=Math.sqrt(e*e+1)-e;return i<1e-9?-18:Math.log(i)}function p(t){return(Math.exp(t)-Math.exp(-t))/2}function _(t){return(Math.exp(t)+Math.exp(-t))/2}function m(t){return p(t)/_(t)}var f=u(0);function g(t){return a*(_(f)/_(f+c*t))}function v(t){return a*(_(f)*m(f+c*t)-p(f))/d}function y(t){return 1-Math.pow(1-t,1.5)}var b=Date.now(),x=(u(1)-f)/c,w=i.duration?1e3*i.duration:1e3*x*.8;function C(){var i=(Date.now()-b)/w,s=y(i)*x;i<=1?(this._flyToFrame=P(C,this),this._move(this.unproject(n.add(o.subtract(n).multiplyBy(v(s)/h)),r),this.getScaleZoom(a/g(s),r),{flyTo:!0})):this._move(t,e)._moveEnd(!0)}return this._moveStart(!0,i.noMoveStart),C.call(this),this},flyToBounds:function(t,e){var i=this._getBoundsCenterZoom(t,e);return this.flyTo(i.center,i.zoom,e)},setMaxBounds:function(t){return t=D(t),this.listens("moveend",this._panInsideMaxBounds)&&this.off("moveend",this._panInsideMaxBounds),t.isValid()?(this.options.maxBounds=t,this._loaded&&this._panInsideMaxBounds(),this.on("moveend",this._panInsideMaxBounds)):(this.options.maxBounds=null,this)},setMinZoom:function(t){var e=this.options.minZoom;return this.options.minZoom=t,this._loaded&&e!==t&&(this.fire("zoomlevelschange"),this.getZoom()<this.options.minZoom)?this.setZoom(t):this},setMaxZoom:function(t){var e=this.options.maxZoom;return this.options.maxZoom=t,this._loaded&&e!==t&&(this.fire("zoomlevelschange"),this.getZoom()>this.options.maxZoom)?this.setZoom(t):this},panInsideBounds:function(t,e){this._enforcingBounds=!0;var i=this.getCenter(),n=this._limitCenter(i,this._zoom,D(t));return i.equals(n)||this.panTo(n,e),this._enforcingBounds=!1,this},panInside:function(t,e){var i=O((e=e||{}).paddingTopLeft||e.padding||[0,0]),n=O(e.paddingBottomRight||e.padding||[0,0]),o=this.project(this.getCenter()),s=this.project(t),r=this.getPixelBounds(),a=Z([r.min.add(i),r.max.subtract(n)]),l=a.getSize();if(!a.contains(s)){this._enforcingBounds=!0;var h=s.subtract(a.getCenter()),c=a.extend(s).getSize().subtract(l);o.x+=h.x<0?-c.x:c.x,o.y+=h.y<0?-c.y:c.y,this.panTo(this.unproject(o),e),this._enforcingBounds=!1}return this},invalidateSize:function(t){if(!this._loaded)return this;t=i({animate:!1,pan:!0},!0===t?{animate:!0}:t);var e=this.getSize();this._sizeChanged=!0,this._lastCenter=null;var n=this.getSize(),s=e.divideBy(2).round(),r=n.divideBy(2).round(),a=s.subtract(r);return a.x||a.y?(t.animate&&t.pan?this.panBy(a):(t.pan&&this._rawPanBy(a),this.fire("move"),t.debounceMoveend?(clearTimeout(this._sizeTimer),this._sizeTimer=setTimeout(o(this.fire,this,"moveend"),200)):this.fire("moveend")),this.fire("resize",{oldSize:e,newSize:n})):this},stop:function(){return this.setZoom(this._limitZoom(this._zoom)),this.options.zoomSnap||this.fire("viewreset"),this._stop()},locate:function(t){if(t=this._locateOptions=i({timeout:1e4,watch:!1},t),!("geolocation"in navigator))return this._handleGeolocationError({code:0,message:"Geolocation not supported."}),this;var e=o(this._handleGeolocationResponse,this),n=o(this._handleGeolocationError,this);return t.watch?this._locationWatchId=navigator.geolocation.watchPosition(e,n,t):navigator.geolocation.getCurrentPosition(e,n,t),this},stopLocate:function(){return navigator.geolocation&&navigator.geolocation.clearWatch&&navigator.geolocation.clearWatch(this._locationWatchId),this._locateOptions&&(this._locateOptions.setView=!1),this},_handleGeolocationError:function(t){if(this._container._leaflet_id){var e=t.code,i=t.message||(1===e?"permission denied":2===e?"position unavailable":"timeout");this._locateOptions.setView&&!this._loaded&&this.fitWorld(),this.fire("locationerror",{code:e,message:"Geolocation error: "+i+"."})}},_handleGeolocationResponse:function(t){if(this._container._leaflet_id){var e=new R(t.coords.latitude,t.coords.longitude),i=e.toBounds(2*t.coords.accuracy),n=this._locateOptions;if(n.setView){var o=this.getBoundsZoom(i);this.setView(e,n.maxZoom?Math.min(o,n.maxZoom):o)}var s={latlng:e,bounds:i,timestamp:t.timestamp};for(var r in t.coords)"number"==typeof t.coords[r]&&(s[r]=t.coords[r]);this.fire("locationfound",s)}},addHandler:function(t,e){if(!e)return this;var i=this[t]=new e(this);return this._handlers.push(i),this.options[t]&&i.enable(),this},remove:function(){if(this._initEvents(!0),this.options.maxBounds&&this.off("moveend",this._panInsideMaxBounds),this._containerId!==this._container._leaflet_id)throw new Error("Map container is being reused by another instance");try{delete this._container._leaflet_id,delete this._containerId}catch(t){this._container._leaflet_id=void 0,this._containerId=void 0}var t;for(t in void 0!==this._locationWatchId&&this.stopLocate(),this._stop(),me(this._mapPane),this._clearControlPos&&this._clearControlPos(),this._resizeRequest&&(T(this._resizeRequest),this._resizeRequest=null),this._clearHandlers(),this._loaded&&this.fire("unload"),this._layers)this._layers[t].remove();for(t in this._panes)me(this._panes[t]);return this._layers=[],this._panes=[],delete this._mapPane,delete this._renderer,this},createPane:function(t,e){var i=_e("div","leaflet-pane"+(t?" leaflet-"+t.replace("Pane","")+"-pane":""),e||this._mapPane);return t&&(this._panes[t]=i),i},getCenter:function(){return this._checkIfLoaded(),this._lastCenter&&!this._moved()?this._lastCenter.clone():this.layerPointToLatLng(this._getCenterLayerPoint())},getZoom:function(){return this._zoom},getBounds:function(){var t=this.getPixelBounds();return new N(this.unproject(t.getBottomLeft()),this.unproject(t.getTopRight()))},getMinZoom:function(){return void 0===this.options.minZoom?this._layersMinZoom||0:this.options.minZoom},getMaxZoom:function(){return void 0===this.options.maxZoom?void 0===this._layersMaxZoom?1/0:this._layersMaxZoom:this.options.maxZoom},getBoundsZoom:function(t,e,i){t=D(t),i=O(i||[0,0]);var n=this.getZoom()||0,o=this.getMinZoom(),s=this.getMaxZoom(),r=t.getNorthWest(),a=t.getSouthEast(),l=this.getSize().subtract(i),h=Z(this.project(a,n),this.project(r,n)).getSize(),c=Zt.any3d?this.options.zoomSnap:1,d=l.x/h.x,u=l.y/h.y,p=e?Math.max(d,u):Math.min(d,u);return n=this.getScaleZoom(p,n),c&&(n=Math.round(n/(c/100))*(c/100),n=e?Math.ceil(n/c)*c:Math.floor(n/c)*c),Math.max(o,Math.min(s,n))},getSize:function(){return this._size&&!this._sizeChanged||(this._size=new $(this._container.clientWidth||0,this._container.clientHeight||0),this._sizeChanged=!1),this._size.clone()},getPixelBounds:function(t,e){var i=this._getTopLeftPoint(t,e);return new B(i,i.add(this.getSize()))},getPixelOrigin:function(){return this._checkIfLoaded(),this._pixelOrigin},getPixelWorldBounds:function(t){return this.options.crs.getProjectedBounds(void 0===t?this.getZoom():t)},getPane:function(t){return"string"==typeof t?this._panes[t]:t},getPanes:function(){return this._panes},getContainer:function(){return this._container},getZoomScale:function(t,e){var i=this.options.crs;return e=void 0===e?this._zoom:e,i.scale(t)/i.scale(e)},getScaleZoom:function(t,e){var i=this.options.crs,n=i.zoom(t*i.scale(e=void 0===e?this._zoom:e));return isNaN(n)?1/0:n},project:function(t,e){return e=void 0===e?this._zoom:e,this.options.crs.latLngToPoint(H(t),e)},unproject:function(t,e){return e=void 0===e?this._zoom:e,this.options.crs.pointToLatLng(O(t),e)},layerPointToLatLng:function(t){var e=O(t).add(this.getPixelOrigin());return this.unproject(e)},latLngToLayerPoint:function(t){return this.project(H(t))._round()._subtract(this.getPixelOrigin())},wrapLatLng:function(t){return this.options.crs.wrapLatLng(H(t))},wrapLatLngBounds:function(t){return this.options.crs.wrapLatLngBounds(D(t))},distance:function(t,e){return this.options.crs.distance(H(t),H(e))},containerPointToLayerPoint:function(t){return O(t).subtract(this._getMapPanePos())},layerPointToContainerPoint:function(t){return O(t).add(this._getMapPanePos())},containerPointToLatLng:function(t){var e=this.containerPointToLayerPoint(O(t));return this.layerPointToLatLng(e)},latLngToContainerPoint:function(t){return this.layerPointToContainerPoint(this.latLngToLayerPoint(H(t)))},mouseEventToContainerPoint:function(t){return Ye(t,this._container)},mouseEventToLayerPoint:function(t){return this.containerPointToLayerPoint(this.mouseEventToContainerPoint(t))},mouseEventToLatLng:function(t){return this.layerPointToLatLng(this.mouseEventToLayerPoint(t))},_initContainer:function(t){var e=this._container=ue(t);if(!e)throw new Error("Map container not found.");if(e._leaflet_id)throw new Error("Map container is already initialized.");Ne(e,"scroll",this._onScroll,this),this._containerId=r(e)},_initLayout:function(){var t=this._container;this._fadeAnimated=this.options.fadeAnimation&&Zt.any3d,be(t,"leaflet-container"+(Zt.touch?" leaflet-touch":"")+(Zt.retina?" leaflet-retina":"")+(Zt.ielt9?" leaflet-oldie":"")+(Zt.safari?" leaflet-safari":"")+(this._fadeAnimated?" leaflet-fade-anim":""));var e=pe(t,"position");"absolute"!==e&&"relative"!==e&&"fixed"!==e&&"sticky"!==e&&(t.style.position="relative"),this._initPanes(),this._initControlPos&&this._initControlPos()},_initPanes:function(){var t=this._panes={};this._paneRenderers={},this._mapPane=this.createPane("mapPane",this._container),Se(this._mapPane,new $(0,0)),this.createPane("tilePane"),this.createPane("overlayPane"),this.createPane("shadowPane"),this.createPane("markerPane"),this.createPane("tooltipPane"),this.createPane("popupPane"),this.options.markerZoomAnimation||(be(t.markerPane,"leaflet-zoom-hide"),be(t.shadowPane,"leaflet-zoom-hide"))},_resetView:function(t,e,i){Se(this._mapPane,new $(0,0));var n=!this._loaded;this._loaded=!0,e=this._limitZoom(e),this.fire("viewprereset");var o=this._zoom!==e;this._moveStart(o,i)._move(t,e)._moveEnd(o),this.fire("viewreset"),n&&this.fire("load")},_moveStart:function(t,e){return t&&this.fire("zoomstart"),e||this.fire("movestart"),this},_move:function(t,e,i,n){void 0===e&&(e=this._zoom);var o=this._zoom!==e;return this._zoom=e,this._lastCenter=t,this._pixelOrigin=this._getNewPixelOrigin(t),n?i&&i.pinch&&this.fire("zoom",i):((o||i&&i.pinch)&&this.fire("zoom",i),this.fire("move",i)),this},_moveEnd:function(t){return t&&this.fire("zoomend"),this.fire("moveend")},_stop:function(){return T(this._flyToFrame),this._panAnim&&this._panAnim.stop(),this},_rawPanBy:function(t){Se(this._mapPane,this._getMapPanePos().subtract(t))},_getZoomSpan:function(){return this.getMaxZoom()-this.getMinZoom()},_panInsideMaxBounds:function(){this._enforcingBounds||this.panInsideBounds(this.options.maxBounds)},_checkIfLoaded:function(){if(!this._loaded)throw new Error("Set map center and zoom first.")},_initEvents:function(t){this._targets={},this._targets[r(this._container)]=this;var e=t?Re:Ne;e(this._container,"click dblclick mousedown mouseup mouseover mouseout mousemove contextmenu keypress keydown keyup",this._handleDOMEvent,this),this.options.trackResize&&e(window,"resize",this._onResize,this),Zt.any3d&&this.options.transform3DLimit&&(t?this.off:this.on).call(this,"moveend",this._onMoveEnd)},_onResize:function(){T(this._resizeRequest),this._resizeRequest=P(function(){this.invalidateSize({debounceMoveend:!0})},this)},_onScroll:function(){this._container.scrollTop=0,this._container.scrollLeft=0},_onMoveEnd:function(){var t=this._getMapPanePos();Math.max(Math.abs(t.x),Math.abs(t.y))>=this.options.transform3DLimit&&this._resetView(this.getCenter(),this.getZoom())},_findEventTargets:function(t,e){for(var i,n=[],o="mouseout"===e||"mouseover"===e,s=t.target||t.srcElement,a=!1;s;){if((i=this._targets[r(s)])&&("click"===e||"preclick"===e)&&this._draggableMoved(i)){a=!0;break}if(i&&i.listens(e,!0)){if(o&&!ti(s,t))break;if(n.push(i),o)break}if(s===this._container)break;s=s.parentNode}return n.length||a||o||!this.listens(e,!0)||(n=[this]),n},_isClickDisabled:function(t){for(;t&&t!==this._container;){if(t._leaflet_disable_click)return!0;t=t.parentNode}},_handleDOMEvent:function(t){var e=t.target||t.srcElement;if(!(!this._loaded||e._leaflet_disable_events||"click"===t.type&&this._isClickDisabled(e))){var i=t.type;"mousedown"===i&&$e(e),this._fireDOMEvent(t,i)}},_mouseEvents:["click","dblclick","mouseover","mouseout","contextmenu"],_fireDOMEvent:function(t,e,n){if("click"===t.type){var o=i({},t);o.type="preclick",this._fireDOMEvent(o,o.type,n)}var s=this._findEventTargets(t,e);if(n){for(var r=[],a=0;a<n.length;a++)n[a].listens(e,!0)&&r.push(n[a]);s=r.concat(s)}if(s.length){"contextmenu"===e&&qe(t);var l=s[0],h={originalEvent:t};if("keypress"!==t.type&&"keydown"!==t.type&&"keyup"!==t.type){var c=l.getLatLng&&(!l._radius||l._radius<=10);h.containerPoint=c?this.latLngToContainerPoint(l.getLatLng()):this.mouseEventToContainerPoint(t),h.layerPoint=this.containerPointToLayerPoint(h.containerPoint),h.latlng=c?l.getLatLng():this.layerPointToLatLng(h.layerPoint)}for(a=0;a<s.length;a++)if(s[a].fire(e,h,!0),h.originalEvent._stopped||!1===s[a].options.bubblingMouseEvents&&-1!==v(this._mouseEvents,e))return}},_draggableMoved:function(t){return(t=t.dragging&&t.dragging.enabled()?t:this).dragging&&t.dragging.moved()||this.boxZoom&&this.boxZoom.moved()},_clearHandlers:function(){for(var t=0,e=this._handlers.length;t<e;t++)this._handlers[t].disable()},whenReady:function(t,e){return this._loaded?t.call(e||this,{target:this}):this.on("load",t,e),this},_getMapPanePos:function(){return Me(this._mapPane)||new $(0,0)},_moved:function(){var t=this._getMapPanePos();return t&&!t.equals([0,0])},_getTopLeftPoint:function(t,e){return(t&&void 0!==e?this._getNewPixelOrigin(t,e):this.getPixelOrigin()).subtract(this._getMapPanePos())},_getNewPixelOrigin:function(t,e){var i=this.getSize()._divideBy(2);return this.project(t,e)._subtract(i)._add(this._getMapPanePos())._round()},_latLngToNewLayerPoint:function(t,e,i){var n=this._getNewPixelOrigin(i,e);return this.project(t,e)._subtract(n)},_latLngBoundsToNewLayerBounds:function(t,e,i){var n=this._getNewPixelOrigin(i,e);return Z([this.project(t.getSouthWest(),e)._subtract(n),this.project(t.getNorthWest(),e)._subtract(n),this.project(t.getSouthEast(),e)._subtract(n),this.project(t.getNorthEast(),e)._subtract(n)])},_getCenterLayerPoint:function(){return this.containerPointToLayerPoint(this.getSize()._divideBy(2))},_getCenterOffset:function(t){return this.latLngToLayerPoint(t).subtract(this._getCenterLayerPoint())},_limitCenter:function(t,e,i){if(!i)return t;var n=this.project(t,e),o=this.getSize().divideBy(2),s=new B(n.subtract(o),n.add(o)),r=this._getBoundsOffset(s,i,e);return Math.abs(r.x)<=1&&Math.abs(r.y)<=1?t:this.unproject(n.add(r),e)},_limitOffset:function(t,e){if(!e)return t;var i=this.getPixelBounds(),n=new B(i.min.add(t),i.max.add(t));return t.add(this._getBoundsOffset(n,e))},_getBoundsOffset:function(t,e,i){var n=Z(this.project(e.getNorthEast(),i),this.project(e.getSouthWest(),i)),o=n.min.subtract(t.min),s=n.max.subtract(t.max);return new $(this._rebound(o.x,-s.x),this._rebound(o.y,-s.y))},_rebound:function(t,e){return t+e>0?Math.round(t-e)/2:Math.max(0,Math.ceil(t))-Math.max(0,Math.floor(e))},_limitZoom:function(t){var e=this.getMinZoom(),i=this.getMaxZoom(),n=Zt.any3d?this.options.zoomSnap:1;return n&&(t=Math.round(t/n)*n),Math.max(e,Math.min(i,t))},_onPanTransitionStep:function(){this.fire("move")},_onPanTransitionEnd:function(){xe(this._mapPane,"leaflet-pan-anim"),this.fire("moveend")},_tryAnimatedPan:function(t,e){var i=this._getCenterOffset(t)._trunc();return!(!0!==(e&&e.animate)&&!this.getSize().contains(i)||(this.panBy(i,e),0))},_createAnimProxy:function(){var t=this._proxy=_e("div","leaflet-proxy leaflet-zoom-animated");this._panes.mapPane.appendChild(t),this.on("zoomanim",function(t){var e=he,i=this._proxy.style[e];Te(this._proxy,this.project(t.center,t.zoom),this.getZoomScale(t.zoom,1)),i===this._proxy.style[e]&&this._animatingZoom&&this._onZoomTransitionEnd()},this),this.on("load moveend",this._animMoveEnd,this),this._on("unload",this._destroyAnimProxy,this)},_destroyAnimProxy:function(){me(this._proxy),this.off("load moveend",this._animMoveEnd,this),delete this._proxy},_animMoveEnd:function(){var t=this.getCenter(),e=this.getZoom();Te(this._proxy,this.project(t,e),this.getZoomScale(e,1))},_catchTransitionEnd:function(t){this._animatingZoom&&t.propertyName.indexOf("transform")>=0&&this._onZoomTransitionEnd()},_nothingToAnimate:function(){return!this._container.getElementsByClassName("leaflet-zoom-animated").length},_tryAnimatedZoom:function(t,e,i){if(this._animatingZoom)return!0;if(i=i||{},!this._zoomAnimated||!1===i.animate||this._nothingToAnimate()||Math.abs(e-this._zoom)>this.options.zoomAnimationThreshold)return!1;var n=this.getZoomScale(e),o=this._getCenterOffset(t)._divideBy(1-1/n);return!(!0!==i.animate&&!this.getSize().contains(o)||(P(function(){this._moveStart(!0,i.noMoveStart||!1)._animateZoom(t,e,!0)},this),0))},_animateZoom:function(t,e,i,n){this._mapPane&&(i&&(this._animatingZoom=!0,this._animateToCenter=t,this._animateToZoom=e,be(this._mapPane,"leaflet-zoom-anim")),this.fire("zoomanim",{center:t,zoom:e,noUpdate:n}),this._tempFireZoomEvent||(this._tempFireZoomEvent=this._zoom!==this._animateToZoom),this._move(this._animateToCenter,this._animateToZoom,void 0,!0),setTimeout(o(this._onZoomTransitionEnd,this),250))},_onZoomTransitionEnd:function(){this._animatingZoom&&(this._mapPane&&xe(this._mapPane,"leaflet-zoom-anim"),this._animatingZoom=!1,this._move(this._animateToCenter,this._animateToZoom,void 0,!0),this._tempFireZoomEvent&&this.fire("zoom"),delete this._tempFireZoomEvent,this.fire("move"),this._moveEnd(!0))}});function oi(t,e){return new ni(t,e)}var si=M.extend({options:{position:"topright"},initialize:function(t){p(this,t)},getPosition:function(){return this.options.position},setPosition:function(t){var e=this._map;return e&&e.removeControl(this),this.options.position=t,e&&e.addControl(this),this},getContainer:function(){return this._container},addTo:function(t){this.remove(),this._map=t;var e=this._container=this.onAdd(t),i=this.getPosition(),n=t._controlCorners[i];return be(e,"leaflet-control"),-1!==i.indexOf("bottom")?n.insertBefore(e,n.firstChild):n.appendChild(e),this._map.on("unload",this.remove,this),this},remove:function(){return this._map?(me(this._container),this.onRemove&&this.onRemove(this._map),this._map.off("unload",this.remove,this),this._map=null,this):this},_refocusOnMap:function(t){this._map&&t&&t.screenX>0&&t.screenY>0&&this._map.getContainer().focus()}}),ri=function(t){return new si(t)};ni.include({addControl:function(t){return t.addTo(this),this},removeControl:function(t){return t.remove(),this},_initControlPos:function(){var t=this._controlCorners={},e="leaflet-",i=this._controlContainer=_e("div",e+"control-container",this._container);function n(n,o){t[n+o]=_e("div",e+n+" "+e+o,i)}n("top","left"),n("top","right"),n("bottom","left"),n("bottom","right")},_clearControlPos:function(){for(var t in this._controlCorners)me(this._controlCorners[t]);me(this._controlContainer),delete this._controlCorners,delete this._controlContainer}});var ai=si.extend({options:{collapsed:!0,position:"topright",autoZIndex:!0,hideSingleBase:!1,sortLayers:!1,sortFunction:function(t,e,i,n){return i<n?-1:n<i?1:0}},initialize:function(t,e,i){for(var n in p(this,i),this._layerControlInputs=[],this._layers=[],this._lastZIndex=0,this._handlingClick=!1,this._preventClick=!1,t)this._addLayer(t[n],n);for(n in e)this._addLayer(e[n],n,!0)},onAdd:function(t){this._initLayout(),this._update(),this._map=t,t.on("zoomend",this._checkDisabledLayers,this);for(var e=0;e<this._layers.length;e++)this._layers[e].layer.on("add remove",this._onLayerChange,this);return this._container},addTo:function(t){return si.prototype.addTo.call(this,t),this._expandIfNotCollapsed()},onRemove:function(){this._map.off("zoomend",this._checkDisabledLayers,this);for(var t=0;t<this._layers.length;t++)this._layers[t].layer.off("add remove",this._onLayerChange,this)},addBaseLayer:function(t,e){return this._addLayer(t,e),this._map?this._update():this},addOverlay:function(t,e){return this._addLayer(t,e,!0),this._map?this._update():this},removeLayer:function(t){t.off("add remove",this._onLayerChange,this);var e=this._getLayer(r(t));return e&&this._layers.splice(this._layers.indexOf(e),1),this._map?this._update():this},expand:function(){be(this._container,"leaflet-control-layers-expanded"),this._section.style.height=null;var t=this._map.getSize().y-(this._container.offsetTop+50);return t<this._section.clientHeight?(be(this._section,"leaflet-control-layers-scrollbar"),this._section.style.height=t+"px"):xe(this._section,"leaflet-control-layers-scrollbar"),this._checkDisabledLayers(),this},collapse:function(){return xe(this._container,"leaflet-control-layers-expanded"),this},_initLayout:function(){var t="leaflet-control-layers",e=this._container=_e("div",t),i=this.options.collapsed;e.setAttribute("aria-haspopup",!0),Ge(e),Ve(e);var n=this._section=_e("section",t+"-list");i&&(this._map.on("click",this.collapse,this),Ne(e,{mouseenter:this._expandSafely,mouseleave:this.collapse},this));var o=this._layersLink=_e("a",t+"-toggle",e);o.href="#",o.title="Layers",o.setAttribute("role","button"),Ne(o,{keydown:function(t){13===t.keyCode&&this._expandSafely()},click:function(t){qe(t),this._expandSafely()}},this),i||this.expand(),this._baseLayersList=_e("div",t+"-base",n),this._separator=_e("div",t+"-separator",n),this._overlaysList=_e("div",t+"-overlays",n),e.appendChild(n)},_getLayer:function(t){for(var e=0;e<this._layers.length;e++)if(this._layers[e]&&r(this._layers[e].layer)===t)return this._layers[e]},_addLayer:function(t,e,i){this._map&&t.on("add remove",this._onLayerChange,this),this._layers.push({layer:t,name:e,overlay:i}),this.options.sortLayers&&this._layers.sort(o(function(t,e){return this.options.sortFunction(t.layer,e.layer,t.name,e.name)},this)),this.options.autoZIndex&&t.setZIndex&&(this._lastZIndex++,t.setZIndex(this._lastZIndex)),this._expandIfNotCollapsed()},_update:function(){if(!this._container)return this;fe(this._baseLayersList),fe(this._overlaysList),this._layerControlInputs=[];var t,e,i,n,o=0;for(i=0;i<this._layers.length;i++)this._addItem(n=this._layers[i]),e=e||n.overlay,t=t||!n.overlay,o+=n.overlay?0:1;return this.options.hideSingleBase&&(this._baseLayersList.style.display=(t=t&&o>1)?"":"none"),this._separator.style.display=e&&t?"":"none",this},_onLayerChange:function(t){this._handlingClick||this._update();var e=this._getLayer(r(t.target)),i=e.overlay?"add"===t.type?"overlayadd":"overlayremove":"add"===t.type?"baselayerchange":null;i&&this._map.fire(i,e)},_createRadioElement:function(t,e){var i='<input type="radio" class="leaflet-control-layers-selector" name="'+t+'"'+(e?' checked="checked"':"")+"/>",n=document.createElement("div");return n.innerHTML=i,n.firstChild},_addItem:function(t){var e,i=document.createElement("label"),n=this._map.hasLayer(t.layer);t.overlay?((e=document.createElement("input")).type="checkbox",e.className="leaflet-control-layers-selector",e.defaultChecked=n):e=this._createRadioElement("leaflet-base-layers_"+r(this),n),this._layerControlInputs.push(e),e.layerId=r(t.layer),Ne(e,"click",this._onInputClick,this);var o=document.createElement("span");o.innerHTML=" "+t.name;var s=document.createElement("span");return i.appendChild(s),s.appendChild(e),s.appendChild(o),(t.overlay?this._overlaysList:this._baseLayersList).appendChild(i),this._checkDisabledLayers(),i},_onInputClick:function(){if(!this._preventClick){var t,e,i=this._layerControlInputs,n=[],o=[];this._handlingClick=!0;for(var s=i.length-1;s>=0;s--)e=this._getLayer((t=i[s]).layerId).layer,t.checked?n.push(e):t.checked||o.push(e);for(s=0;s<o.length;s++)this._map.hasLayer(o[s])&&this._map.removeLayer(o[s]);for(s=0;s<n.length;s++)this._map.hasLayer(n[s])||this._map.addLayer(n[s]);this._handlingClick=!1,this._refocusOnMap()}},_checkDisabledLayers:function(){for(var t,e,i=this._layerControlInputs,n=this._map.getZoom(),o=i.length-1;o>=0;o--)e=this._getLayer((t=i[o]).layerId).layer,t.disabled=void 0!==e.options.minZoom&&n<e.options.minZoom||void 0!==e.options.maxZoom&&n>e.options.maxZoom},_expandIfNotCollapsed:function(){return this._map&&!this.options.collapsed&&this.expand(),this},_expandSafely:function(){var t=this._section;this._preventClick=!0,Ne(t,"click",qe),this.expand();var e=this;setTimeout(function(){Re(t,"click",qe),e._preventClick=!1})}}),li=function(t,e,i){return new ai(t,e,i)},hi=si.extend({options:{position:"topleft",zoomInText:'<span aria-hidden="true">+</span>',zoomInTitle:"Zoom in",zoomOutText:'<span aria-hidden="true">&#x2212;</span>',zoomOutTitle:"Zoom out"},onAdd:function(t){var e="leaflet-control-zoom",i=_e("div",e+" leaflet-bar"),n=this.options;return this._zoomInButton=this._createButton(n.zoomInText,n.zoomInTitle,e+"-in",i,this._zoomIn),this._zoomOutButton=this._createButton(n.zoomOutText,n.zoomOutTitle,e+"-out",i,this._zoomOut),this._updateDisabled(),t.on("zoomend zoomlevelschange",this._updateDisabled,this),i},onRemove:function(t){t.off("zoomend zoomlevelschange",this._updateDisabled,this)},disable:function(){return this._disabled=!0,this._updateDisabled(),this},enable:function(){return this._disabled=!1,this._updateDisabled(),this},_zoomIn:function(t){!this._disabled&&this._map._zoom<this._map.getMaxZoom()&&this._map.zoomIn(this._map.options.zoomDelta*(t.shiftKey?3:1))},_zoomOut:function(t){!this._disabled&&this._map._zoom>this._map.getMinZoom()&&this._map.zoomOut(this._map.options.zoomDelta*(t.shiftKey?3:1))},_createButton:function(t,e,i,n,o){var s=_e("a",i,n);return s.innerHTML=t,s.href="#",s.title=e,s.setAttribute("role","button"),s.setAttribute("aria-label",e),Ge(s),Ne(s,"click",Ke),Ne(s,"click",o,this),Ne(s,"click",this._refocusOnMap,this),s},_updateDisabled:function(){var t=this._map,e="leaflet-disabled";xe(this._zoomInButton,e),xe(this._zoomOutButton,e),this._zoomInButton.setAttribute("aria-disabled","false"),this._zoomOutButton.setAttribute("aria-disabled","false"),(this._disabled||t._zoom===t.getMinZoom())&&(be(this._zoomOutButton,e),this._zoomOutButton.setAttribute("aria-disabled","true")),(this._disabled||t._zoom===t.getMaxZoom())&&(be(this._zoomInButton,e),this._zoomInButton.setAttribute("aria-disabled","true"))}});ni.mergeOptions({zoomControl:!0}),ni.addInitHook(function(){this.options.zoomControl&&(this.zoomControl=new hi,this.addControl(this.zoomControl))});var ci=function(t){return new hi(t)},di=si.extend({options:{position:"bottomleft",maxWidth:100,metric:!0,imperial:!0},onAdd:function(t){var e="leaflet-control-scale",i=_e("div",e),n=this.options;return this._addScales(n,e+"-line",i),t.on(n.updateWhenIdle?"moveend":"move",this._update,this),t.whenReady(this._update,this),i},onRemove:function(t){t.off(this.options.updateWhenIdle?"moveend":"move",this._update,this)},_addScales:function(t,e,i){t.metric&&(this._mScale=_e("div",e,i)),t.imperial&&(this._iScale=_e("div",e,i))},_update:function(){var t=this._map,e=t.getSize().y/2,i=t.distance(t.containerPointToLatLng([0,e]),t.containerPointToLatLng([this.options.maxWidth,e]));this._updateScales(i)},_updateScales:function(t){this.options.metric&&t&&this._updateMetric(t),this.options.imperial&&t&&this._updateImperial(t)},_updateMetric:function(t){var e=this._getRoundNum(t);this._updateScale(this._mScale,e<1e3?e+" m":e/1e3+" km",e/t)},_updateImperial:function(t){var e,i,n,o=3.2808399*t;o>5280?(i=this._getRoundNum(e=o/5280),this._updateScale(this._iScale,i+" mi",i/e)):(n=this._getRoundNum(o),this._updateScale(this._iScale,n+" ft",n/o))},_updateScale:function(t,e,i){t.style.width=Math.round(this.options.maxWidth*i)+"px",t.innerHTML=e},_getRoundNum:function(t){var e=Math.pow(10,(Math.floor(t)+"").length-1),i=t/e;return e*(i=i>=10?10:i>=5?5:i>=3?3:i>=2?2:1)}}),ui=function(t){return new di(t)},pi='<svg aria-hidden="true" xmlns="http://www.w3.org/2000/svg" width="12" height="8" viewBox="0 0 12 8" class="leaflet-attribution-flag"><path fill="#4C7BE1" d="M0 0h12v4H0z"/><path fill="#FFD500" d="M0 4h12v3H0z"/><path fill="#E0BC00" d="M0 7h12v1H0z"/></svg>',_i=si.extend({options:{position:"bottomright",prefix:'<a href="https://leafletjs.com" title="A JavaScript library for interactive maps">'+(Zt.inlineSvg?pi+" ":"")+"Leaflet</a>"},initialize:function(t){p(this,t),this._attributions={}},onAdd:function(t){for(var e in t.attributionControl=this,this._container=_e("div","leaflet-control-attribution"),Ge(this._container),t._layers)t._layers[e].getAttribution&&this.addAttribution(t._layers[e].getAttribution());return this._update(),t.on("layeradd",this._addAttribution,this),this._container},onRemove:function(t){t.off("layeradd",this._addAttribution,this)},_addAttribution:function(t){t.layer.getAttribution&&(this.addAttribution(t.layer.getAttribution()),t.layer.once("remove",function(){this.removeAttribution(t.layer.getAttribution())},this))},setPrefix:function(t){return this.options.prefix=t,this._update(),this},addAttribution:function(t){return t?(this._attributions[t]||(this._attributions[t]=0),this._attributions[t]++,this._update(),this):this},removeAttribution:function(t){return t?(this._attributions[t]&&(this._attributions[t]--,this._update()),this):this},_update:function(){if(this._map){var t=[];for(var e in this._attributions)this._attributions[e]&&t.push(e);var i=[];this.options.prefix&&i.push(this.options.prefix),t.length&&i.push(t.join(", ")),this._container.innerHTML=i.join(' <span aria-hidden="true">|</span> ')}}});ni.mergeOptions({attributionControl:!0}),ni.addInitHook(function(){this.options.attributionControl&&(new _i).addTo(this)});var mi=function(t){return new _i(t)};si.Layers=ai,si.Zoom=hi,si.Scale=di,si.Attribution=_i,ri.layers=li,ri.zoom=ci,ri.scale=ui,ri.attribution=mi;var fi=M.extend({initialize:function(t){this._map=t},enable:function(){return this._enabled||(this._enabled=!0,this.addHooks()),this},disable:function(){return this._enabled?(this._enabled=!1,this.removeHooks(),this):this},enabled:function(){return!!this._enabled}});fi.addTo=function(t,e){return t.addHandler(e,this),this};var gi={Events:z},vi=Zt.touch?"touchstart mousedown":"mousedown",yi=E.extend({options:{clickTolerance:3},initialize:function(t,e,i,n){p(this,n),this._element=t,this._dragStartTarget=e||t,this._preventOutline=i},enable:function(){this._enabled||(Ne(this._dragStartTarget,vi,this._onDown,this),this._enabled=!0)},disable:function(){this._enabled&&(yi._dragging===this&&this.finishDrag(!0),Re(this._dragStartTarget,vi,this._onDown,this),this._enabled=!1,this._moved=!1)},_onDown:function(t){if(this._enabled&&(this._moved=!1,!ye(this._element,"leaflet-zoom-anim")))if(t.touches&&1!==t.touches.length)yi._dragging===this&&this.finishDrag();else if(!(yi._dragging||t.shiftKey||1!==t.which&&1!==t.button&&!t.touches||(yi._dragging=this,this._preventOutline&&$e(this._element),ze(),oe(),this._moving))){this.fire("down");var e=t.touches?t.touches[0]:t,i=Oe(this._element);this._startPoint=new $(e.clientX,e.clientY),this._startPos=Me(this._element),this._parentScale=Be(i);var n="mousedown"===t.type;Ne(document,n?"mousemove":"touchmove",this._onMove,this),Ne(document,n?"mouseup":"touchend touchcancel",this._onUp,this)}},_onMove:function(t){if(this._enabled)if(t.touches&&t.touches.length>1)this._moved=!0;else{var e=t.touches&&1===t.touches.length?t.touches[0]:t,i=new $(e.clientX,e.clientY)._subtract(this._startPoint);(i.x||i.y)&&(Math.abs(i.x)+Math.abs(i.y)<this.options.clickTolerance||(i.x/=this._parentScale.x,i.y/=this._parentScale.y,qe(t),this._moved||(this.fire("dragstart"),this._moved=!0,be(document.body,"leaflet-dragging"),this._lastTarget=t.target||t.srcElement,window.SVGElementInstance&&this._lastTarget instanceof window.SVGElementInstance&&(this._lastTarget=this._lastTarget.correspondingUseElement),be(this._lastTarget,"leaflet-drag-target")),this._newPos=this._startPos.add(i),this._moving=!0,this._lastEvent=t,this._updatePosition()))}},_updatePosition:function(){var t={originalEvent:this._lastEvent};this.fire("predrag",t),Se(this._element,this._newPos),this.fire("drag",t)},_onUp:function(){this._enabled&&this.finishDrag()},finishDrag:function(t){xe(document.body,"leaflet-dragging"),this._lastTarget&&(xe(this._lastTarget,"leaflet-drag-target"),this._lastTarget=null),Re(document,"mousemove touchmove",this._onMove,this),Re(document,"mouseup touchend touchcancel",this._onUp,this),Ee(),se();var e=this._moved&&this._moving;this._moving=!1,yi._dragging=!1,e&&this.fire("dragend",{noInertia:t,distance:this._newPos.distanceTo(this._startPos)})}});function bi(t,e,i){var n,o,s,r,a,l,h,c,d,u=[1,4,2,8];for(o=0,h=t.length;o<h;o++)t[o]._code=$i(t[o],e);for(r=0;r<4;r++){for(c=u[r],n=[],o=0,s=(h=t.length)-1;o<h;s=o++)l=t[s],(a=t[o])._code&c?l._code&c||((d=Ei(l,a,c,e,i))._code=$i(d,e),n.push(d)):(l._code&c&&((d=Ei(l,a,c,e,i))._code=$i(d,e),n.push(d)),n.push(a));t=n}return t}function xi(t,e){var i,n,o,s,r,a,l,h;if(!t||0===t.length)throw new Error("latlngs not passed");Bi(t)||(console.warn("latlngs are not flat! Only the first ring will be used"),t=t[0]);var c=H([0,0]),d=D(t);d.getNorthWest().distanceTo(d.getSouthWest())*d.getNorthEast().distanceTo(d.getNorthWest())<1700&&(c=wi(t));var u=t.length,p=[];for(i=0;i<u;i++){var _=H(t[i]);p.push(e.project(H([_.lat-c.lat,_.lng-c.lng])))}for(a=l=h=0,i=0,n=u-1;i<u;n=i++)l+=((o=p[i]).x+(s=p[n]).x)*(r=o.y*s.x-s.y*o.x),h+=(o.y+s.y)*r,a+=3*r;var m=e.unproject(O(0===a?p[0]:[l/a,h/a]));return H([m.lat+c.lat,m.lng+c.lng])}function wi(t){for(var e=0,i=0,n=0,o=0;o<t.length;o++){var s=H(t[o]);e+=s.lat,i+=s.lng,n++}return H([e/n,i/n])}var Ci,ki={__proto__:null,clipPolygon:bi,polygonCenter:xi,centroid:wi};function Li(t,e){if(!e||!t.length)return t.slice();var i=e*e;return t=Si(t=Ai(t,i),i)}function Pi(t,e,i){return Math.sqrt(Oi(t,e,i,!0))}function Ti(t,e,i){return Oi(t,e,i)}function Si(t,e){var i=t.length,n=new(typeof Uint8Array!=void 0+""?Uint8Array:Array)(i);n[0]=n[i-1]=1,Mi(t,n,e,0,i-1);var o,s=[];for(o=0;o<i;o++)n[o]&&s.push(t[o]);return s}function Mi(t,e,i,n,o){var s,r,a,l=0;for(r=n+1;r<=o-1;r++)(a=Oi(t[r],t[n],t[o],!0))>l&&(s=r,l=a);l>i&&(e[s]=1,Mi(t,e,i,n,s),Mi(t,e,i,s,o))}function Ai(t,e){for(var i=[t[0]],n=1,o=0,s=t.length;n<s;n++)Ii(t[n],t[o])>e&&(i.push(t[n]),o=n);return o<s-1&&i.push(t[s-1]),i}function zi(t,e,i,n,o){var s,r,a,l=n?Ci:$i(t,i),h=$i(e,i);for(Ci=h;;){if(!(l|h))return[t,e];if(l&h)return!1;a=$i(r=Ei(t,e,s=l||h,i,o),i),s===l?(t=r,l=a):(e=r,h=a)}}function Ei(t,e,i,n,o){var s,r,a=e.x-t.x,l=e.y-t.y,h=n.min,c=n.max;return 8&i?(s=t.x+a*(c.y-t.y)/l,r=c.y):4&i?(s=t.x+a*(h.y-t.y)/l,r=h.y):2&i?(s=c.x,r=t.y+l*(c.x-t.x)/a):1&i&&(s=h.x,r=t.y+l*(h.x-t.x)/a),new $(s,r,o)}function $i(t,e){var i=0;return t.x<e.min.x?i|=1:t.x>e.max.x&&(i|=2),t.y<e.min.y?i|=4:t.y>e.max.y&&(i|=8),i}function Ii(t,e){var i=e.x-t.x,n=e.y-t.y;return i*i+n*n}function Oi(t,e,i,n){var o,s=e.x,r=e.y,a=i.x-s,l=i.y-r,h=a*a+l*l;return h>0&&((o=((t.x-s)*a+(t.y-r)*l)/h)>1?(s=i.x,r=i.y):o>0&&(s+=a*o,r+=l*o)),a=t.x-s,l=t.y-r,n?a*a+l*l:new $(s,r)}function Bi(t){return!g(t[0])||"object"!=typeof t[0][0]&&void 0!==t[0][0]}function Zi(t){return console.warn("Deprecated use of _flat, please use L.LineUtil.isFlat instead."),Bi(t)}function Ni(t,e){var i,n,o,s,r,a,l,h;if(!t||0===t.length)throw new Error("latlngs not passed");Bi(t)||(console.warn("latlngs are not flat! Only the first ring will be used"),t=t[0]);var c=H([0,0]),d=D(t);d.getNorthWest().distanceTo(d.getSouthWest())*d.getNorthEast().distanceTo(d.getNorthWest())<1700&&(c=wi(t));var u=t.length,p=[];for(i=0;i<u;i++){var _=H(t[i]);p.push(e.project(H([_.lat-c.lat,_.lng-c.lng])))}for(i=0,n=0;i<u-1;i++)n+=p[i].distanceTo(p[i+1])/2;if(0===n)h=p[0];else for(i=0,s=0;i<u-1;i++)if((s+=o=(r=p[i]).distanceTo(a=p[i+1]))>n){h=[a.x-(l=(s-n)/o)*(a.x-r.x),a.y-l*(a.y-r.y)];break}var m=e.unproject(O(h));return H([m.lat+c.lat,m.lng+c.lng])}var Di={__proto__:null,simplify:Li,pointToSegmentDistance:Pi,closestPointOnSegment:Ti,clipSegment:zi,_getEdgeIntersection:Ei,_getBitCode:$i,_sqClosestPointOnSegment:Oi,isFlat:Bi,_flat:Zi,polylineCenter:Ni},Ri={project:function(t){return new $(t.lng,t.lat)},unproject:function(t){return new R(t.y,t.x)},bounds:new B([-180,-90],[180,90])},Hi={R:6378137,R_MINOR:6356752.314245179,bounds:new B([-20037508.34279,-15496570.73972],[20037508.34279,18764656.23138]),project:function(t){var e=Math.PI/180,i=this.R,n=t.lat*e,o=this.R_MINOR/i,s=Math.sqrt(1-o*o),r=s*Math.sin(n),a=Math.tan(Math.PI/4-n/2)/Math.pow((1-r)/(1+r),s/2);return n=-i*Math.log(Math.max(a,1e-10)),new $(t.lng*e*i,n)},unproject:function(t){for(var e,i=180/Math.PI,n=this.R,o=this.R_MINOR/n,s=Math.sqrt(1-o*o),r=Math.exp(-t.y/n),a=Math.PI/2-2*Math.atan(r),l=0,h=.1;l<15&&Math.abs(h)>1e-7;l++)e=s*Math.sin(a),e=Math.pow((1-e)/(1+e),s/2),a+=h=Math.PI/2-2*Math.atan(r*e)-a;return new R(a*i,t.x*i/n)}},ji={__proto__:null,LonLat:Ri,Mercator:Hi,SphericalMercator:W},Fi=i({},F,{code:"EPSG:3395",projection:Hi,transformation:function(){var t=.5/(Math.PI*Hi.R);return G(t,.5,-t,.5)}()}),Ui=i({},F,{code:"EPSG:4326",projection:Ri,transformation:G(1/180,1,-1/180,.5)}),Wi=i({},j,{projection:Ri,transformation:G(1,0,-1,0),scale:function(t){return Math.pow(2,t)},zoom:function(t){return Math.log(t)/Math.LN2},distance:function(t,e){var i=e.lng-t.lng,n=e.lat-t.lat;return Math.sqrt(i*i+n*n)},infinite:!0});j.Earth=F,j.EPSG3395=Fi,j.EPSG3857=q,j.EPSG900913=K,j.EPSG4326=Ui,j.Simple=Wi;var Vi=E.extend({options:{pane:"overlayPane",attribution:null,bubblingMouseEvents:!0},addTo:function(t){return t.addLayer(this),this},remove:function(){return this.removeFrom(this._map||this._mapToAdd)},removeFrom:function(t){return t&&t.removeLayer(this),this},getPane:function(t){return this._map.getPane(t?this.options[t]||t:this.options.pane)},addInteractiveTarget:function(t){return this._map._targets[r(t)]=this,this},removeInteractiveTarget:function(t){return delete this._map._targets[r(t)],this},getAttribution:function(){return this.options.attribution},_layerAdd:function(t){var e=t.target;if(e.hasLayer(this)){if(this._map=e,this._zoomAnimated=e._zoomAnimated,this.getEvents){var i=this.getEvents();e.on(i,this),this.once("remove",function(){e.off(i,this)},this)}this.onAdd(e),this.fire("add"),e.fire("layeradd",{layer:this})}}});ni.include({addLayer:function(t){if(!t._layerAdd)throw new Error("The provided object is not a Layer.");var e=r(t);return this._layers[e]||(this._layers[e]=t,t._mapToAdd=this,t.beforeAdd&&t.beforeAdd(this),this.whenReady(t._layerAdd,t)),this},removeLayer:function(t){var e=r(t);return this._layers[e]?(this._loaded&&t.onRemove(this),delete this._layers[e],this._loaded&&(this.fire("layerremove",{layer:t}),t.fire("remove")),t._map=t._mapToAdd=null,this):this},hasLayer:function(t){return r(t)in this._layers},eachLayer:function(t,e){for(var i in this._layers)t.call(e,this._layers[i]);return this},_addLayers:function(t){for(var e=0,i=(t=t?g(t)?t:[t]:[]).length;e<i;e++)this.addLayer(t[e])},_addZoomLimit:function(t){isNaN(t.options.maxZoom)&&isNaN(t.options.minZoom)||(this._zoomBoundLayers[r(t)]=t,this._updateZoomLevels())},_removeZoomLimit:function(t){var e=r(t);this._zoomBoundLayers[e]&&(delete this._zoomBoundLayers[e],this._updateZoomLevels())},_updateZoomLevels:function(){var t=1/0,e=-1/0,i=this._getZoomSpan();for(var n in this._zoomBoundLayers){var o=this._zoomBoundLayers[n].options;t=void 0===o.minZoom?t:Math.min(t,o.minZoom),e=void 0===o.maxZoom?e:Math.max(e,o.maxZoom)}this._layersMaxZoom=e===-1/0?void 0:e,this._layersMinZoom=t===1/0?void 0:t,i!==this._getZoomSpan()&&this.fire("zoomlevelschange"),void 0===this.options.maxZoom&&this._layersMaxZoom&&this.getZoom()>this._layersMaxZoom&&this.setZoom(this._layersMaxZoom),void 0===this.options.minZoom&&this._layersMinZoom&&this.getZoom()<this._layersMinZoom&&this.setZoom(this._layersMinZoom)}});var Gi=Vi.extend({initialize:function(t,e){var i,n;if(p(this,e),this._layers={},t)for(i=0,n=t.length;i<n;i++)this.addLayer(t[i])},addLayer:function(t){var e=this.getLayerId(t);return this._layers[e]=t,this._map&&this._map.addLayer(t),this},removeLayer:function(t){var e=t in this._layers?t:this.getLayerId(t);return this._map&&this._layers[e]&&this._map.removeLayer(this._layers[e]),delete this._layers[e],this},hasLayer:function(t){return("number"==typeof t?t:this.getLayerId(t))in this._layers},clearLayers:function(){return this.eachLayer(this.removeLayer,this)},invoke:function(t){var e,i,n=Array.prototype.slice.call(arguments,1);for(e in this._layers)(i=this._layers[e])[t]&&i[t].apply(i,n);return this},onAdd:function(t){this.eachLayer(t.addLayer,t)},onRemove:function(t){this.eachLayer(t.removeLayer,t)},eachLayer:function(t,e){for(var i in this._layers)t.call(e,this._layers[i]);return this},getLayer:function(t){return this._layers[t]},getLayers:function(){var t=[];return this.eachLayer(t.push,t),t},setZIndex:function(t){return this.invoke("setZIndex",t)},getLayerId:function(t){return r(t)}}),qi=function(t,e){return new Gi(t,e)},Ki=Gi.extend({addLayer:function(t){return this.hasLayer(t)?this:(t.addEventParent(this),Gi.prototype.addLayer.call(this,t),this.fire("layeradd",{layer:t}))},removeLayer:function(t){return this.hasLayer(t)?(t in this._layers&&(t=this._layers[t]),t.removeEventParent(this),Gi.prototype.removeLayer.call(this,t),this.fire("layerremove",{layer:t})):this},setStyle:function(t){return this.invoke("setStyle",t)},bringToFront:function(){return this.invoke("bringToFront")},bringToBack:function(){return this.invoke("bringToBack")},getBounds:function(){var t=new N;for(var e in this._layers){var i=this._layers[e];t.extend(i.getBounds?i.getBounds():i.getLatLng())}return t}}),Ji=function(t,e){return new Ki(t,e)},Yi=M.extend({options:{popupAnchor:[0,0],tooltipAnchor:[0,0],crossOrigin:!1},initialize:function(t){p(this,t)},createIcon:function(t){return this._createIcon("icon",t)},createShadow:function(t){return this._createIcon("shadow",t)},_createIcon:function(t,e){var i=this._getIconUrl(t);if(!i){if("icon"===t)throw new Error("iconUrl not set in Icon options (see the docs).");return null}var n=this._createImg(i,e&&"IMG"===e.tagName?e:null);return this._setIconStyles(n,t),(this.options.crossOrigin||""===this.options.crossOrigin)&&(n.crossOrigin=!0===this.options.crossOrigin?"":this.options.crossOrigin),n},_setIconStyles:function(t,e){var i=this.options,n=i[e+"Size"];"number"==typeof n&&(n=[n,n]);var o=O(n),s=O("shadow"===e&&i.shadowAnchor||i.iconAnchor||o&&o.divideBy(2,!0));t.className="leaflet-marker-"+e+" "+(i.className||""),s&&(t.style.marginLeft=-s.x+"px",t.style.marginTop=-s.y+"px"),o&&(t.style.width=o.x+"px",t.style.height=o.y+"px")},_createImg:function(t,e){return(e=e||document.createElement("img")).src=t,e},_getIconUrl:function(t){return Zt.retina&&this.options[t+"RetinaUrl"]||this.options[t+"Url"]}});function Xi(t){return new Yi(t)}var Qi=Yi.extend({options:{iconUrl:"marker-icon.png",iconRetinaUrl:"marker-icon-2x.png",shadowUrl:"marker-shadow.png",iconSize:[25,41],iconAnchor:[12,41],popupAnchor:[1,-34],tooltipAnchor:[16,-28],shadowSize:[41,41]},_getIconUrl:function(t){return"string"!=typeof Qi.imagePath&&(Qi.imagePath=this._detectIconPath()),(this.options.imagePath||Qi.imagePath)+Yi.prototype._getIconUrl.call(this,t)},_stripUrl:function(t){var e=function(t,e,i){var n=e.exec(t);return n&&n[i]};return(t=e(t,/^url\((['"])?(.+)\1\)$/,2))&&e(t,/^(.*)marker-icon\.png$/,1)},_detectIconPath:function(){var t=_e("div","leaflet-default-icon-path",document.body),e=pe(t,"background-image")||pe(t,"backgroundImage");if(document.body.removeChild(t),e=this._stripUrl(e))return e;var i=document.querySelector('link[href$="leaflet.css"]');return i?i.href.substring(0,i.href.length-11-1):""}}),tn=fi.extend({initialize:function(t){this._marker=t},addHooks:function(){var t=this._marker._icon;this._draggable||(this._draggable=new yi(t,t,!0)),this._draggable.on({dragstart:this._onDragStart,predrag:this._onPreDrag,drag:this._onDrag,dragend:this._onDragEnd},this).enable(),be(t,"leaflet-marker-draggable")},removeHooks:function(){this._draggable.off({dragstart:this._onDragStart,predrag:this._onPreDrag,drag:this._onDrag,dragend:this._onDragEnd},this).disable(),this._marker._icon&&xe(this._marker._icon,"leaflet-marker-draggable")},moved:function(){return this._draggable&&this._draggable._moved},_adjustPan:function(t){var e=this._marker,i=e._map,n=this._marker.options.autoPanSpeed,o=this._marker.options.autoPanPadding,s=Me(e._icon),r=i.getPixelBounds(),a=i.getPixelOrigin(),l=Z(r.min._subtract(a).add(o),r.max._subtract(a).subtract(o));if(!l.contains(s)){var h=O((Math.max(l.max.x,s.x)-l.max.x)/(r.max.x-l.max.x)-(Math.min(l.min.x,s.x)-l.min.x)/(r.min.x-l.min.x),(Math.max(l.max.y,s.y)-l.max.y)/(r.max.y-l.max.y)-(Math.min(l.min.y,s.y)-l.min.y)/(r.min.y-l.min.y)).multiplyBy(n);i.panBy(h,{animate:!1}),this._draggable._newPos._add(h),this._draggable._startPos._add(h),Se(e._icon,this._draggable._newPos),this._onDrag(t),this._panRequest=P(this._adjustPan.bind(this,t))}},_onDragStart:function(){this._oldLatLng=this._marker.getLatLng(),this._marker.closePopup&&this._marker.closePopup(),this._marker.fire("movestart").fire("dragstart")},_onPreDrag:function(t){this._marker.options.autoPan&&(T(this._panRequest),this._panRequest=P(this._adjustPan.bind(this,t)))},_onDrag:function(t){var e=this._marker,i=e._shadow,n=Me(e._icon),o=e._map.layerPointToLatLng(n);i&&Se(i,n),e._latlng=o,t.latlng=o,t.oldLatLng=this._oldLatLng,e.fire("move",t).fire("drag",t)},_onDragEnd:function(t){T(this._panRequest),delete this._oldLatLng,this._marker.fire("moveend").fire("dragend",t)}}),en=Vi.extend({options:{icon:new Qi,interactive:!0,keyboard:!0,title:"",alt:"Marker",zIndexOffset:0,opacity:1,riseOnHover:!1,riseOffset:250,pane:"markerPane",shadowPane:"shadowPane",bubblingMouseEvents:!1,autoPanOnFocus:!0,draggable:!1,autoPan:!1,autoPanPadding:[50,50],autoPanSpeed:10},initialize:function(t,e){p(this,e),this._latlng=H(t)},onAdd:function(t){this._zoomAnimated=this._zoomAnimated&&t.options.markerZoomAnimation,this._zoomAnimated&&t.on("zoomanim",this._animateZoom,this),this._initIcon(),this.update()},onRemove:function(t){this.dragging&&this.dragging.enabled()&&(this.options.draggable=!0,this.dragging.removeHooks()),delete this.dragging,this._zoomAnimated&&t.off("zoomanim",this._animateZoom,this),this._removeIcon(),this._removeShadow()},getEvents:function(){return{zoom:this.update,viewreset:this.update}},getLatLng:function(){return this._latlng},setLatLng:function(t){var e=this._latlng;return this._latlng=H(t),this.update(),this.fire("move",{oldLatLng:e,latlng:this._latlng})},setZIndexOffset:function(t){return this.options.zIndexOffset=t,this.update()},getIcon:function(){return this.options.icon},setIcon:function(t){return this.options.icon=t,this._map&&(this._initIcon(),this.update()),this._popup&&this.bindPopup(this._popup,this._popup.options),this},getElement:function(){return this._icon},update:function(){if(this._icon&&this._map){var t=this._map.latLngToLayerPoint(this._latlng).round();this._setPos(t)}return this},_initIcon:function(){var t=this.options,e="leaflet-zoom-"+(this._zoomAnimated?"animated":"hide"),i=t.icon.createIcon(this._icon),n=!1;i!==this._icon&&(this._icon&&this._removeIcon(),n=!0,t.title&&(i.title=t.title),"IMG"===i.tagName&&(i.alt=t.alt||"")),be(i,e),t.keyboard&&(i.tabIndex="0",i.setAttribute("role","button")),this._icon=i,t.riseOnHover&&this.on({mouseover:this._bringToFront,mouseout:this._resetZIndex}),this.options.autoPanOnFocus&&Ne(i,"focus",this._panOnFocus,this);var o=t.icon.createShadow(this._shadow),s=!1;o!==this._shadow&&(this._removeShadow(),s=!0),o&&(be(o,e),o.alt=""),this._shadow=o,t.opacity<1&&this._updateOpacity(),n&&this.getPane().appendChild(this._icon),this._initInteraction(),o&&s&&this.getPane(t.shadowPane).appendChild(this._shadow)},_removeIcon:function(){this.options.riseOnHover&&this.off({mouseover:this._bringToFront,mouseout:this._resetZIndex}),this.options.autoPanOnFocus&&Re(this._icon,"focus",this._panOnFocus,this),me(this._icon),this.removeInteractiveTarget(this._icon),this._icon=null},_removeShadow:function(){this._shadow&&me(this._shadow),this._shadow=null},_setPos:function(t){this._icon&&Se(this._icon,t),this._shadow&&Se(this._shadow,t),this._zIndex=t.y+this.options.zIndexOffset,this._resetZIndex()},_updateZIndex:function(t){this._icon&&(this._icon.style.zIndex=this._zIndex+t)},_animateZoom:function(t){var e=this._map._latLngToNewLayerPoint(this._latlng,t.zoom,t.center).round();this._setPos(e)},_initInteraction:function(){if(this.options.interactive&&(be(this._icon,"leaflet-interactive"),this.addInteractiveTarget(this._icon),tn)){var t=this.options.draggable;this.dragging&&(t=this.dragging.enabled(),this.dragging.disable()),this.dragging=new tn(this),t&&this.dragging.enable()}},setOpacity:function(t){return this.options.opacity=t,this._map&&this._updateOpacity(),this},_updateOpacity:function(){var t=this.options.opacity;this._icon&&ke(this._icon,t),this._shadow&&ke(this._shadow,t)},_bringToFront:function(){this._updateZIndex(this.options.riseOffset)},_resetZIndex:function(){this._updateZIndex(0)},_panOnFocus:function(){var t=this._map;if(t){var e=this.options.icon.options,i=e.iconSize?O(e.iconSize):O(0,0),n=e.iconAnchor?O(e.iconAnchor):O(0,0);t.panInside(this._latlng,{paddingTopLeft:n,paddingBottomRight:i.subtract(n)})}},_getPopupAnchor:function(){return this.options.icon.options.popupAnchor},_getTooltipAnchor:function(){return this.options.icon.options.tooltipAnchor}});function nn(t,e){return new en(t,e)}var on=Vi.extend({options:{stroke:!0,color:"#3388ff",weight:3,opacity:1,lineCap:"round",lineJoin:"round",dashArray:null,dashOffset:null,fill:!1,fillColor:null,fillOpacity:.2,fillRule:"evenodd",interactive:!0,bubblingMouseEvents:!0},beforeAdd:function(t){this._renderer=t.getRenderer(this)},onAdd:function(){this._renderer._initPath(this),this._reset(),this._renderer._addPath(this)},onRemove:function(){this._renderer._removePath(this)},redraw:function(){return this._map&&this._renderer._updatePath(this),this},setStyle:function(t){return p(this,t),this._renderer&&(this._renderer._updateStyle(this),this.options.stroke&&t&&Object.prototype.hasOwnProperty.call(t,"weight")&&this._updateBounds()),this},bringToFront:function(){return this._renderer&&this._renderer._bringToFront(this),this},bringToBack:function(){return this._renderer&&this._renderer._bringToBack(this),this},getElement:function(){return this._path},_reset:function(){this._project(),this._update()},_clickTolerance:function(){return(this.options.stroke?this.options.weight/2:0)+(this._renderer.options.tolerance||0)}}),sn=on.extend({options:{fill:!0,radius:10},initialize:function(t,e){p(this,e),this._latlng=H(t),this._radius=this.options.radius},setLatLng:function(t){var e=this._latlng;return this._latlng=H(t),this.redraw(),this.fire("move",{oldLatLng:e,latlng:this._latlng})},getLatLng:function(){return this._latlng},setRadius:function(t){return this.options.radius=this._radius=t,this.redraw()},getRadius:function(){return this._radius},setStyle:function(t){var e=t&&t.radius||this._radius;return on.prototype.setStyle.call(this,t),this.setRadius(e),this},_project:function(){this._point=this._map.latLngToLayerPoint(this._latlng),this._updateBounds()},_updateBounds:function(){var t=this._radius,e=this._radiusY||t,i=this._clickTolerance(),n=[t+i,e+i];this._pxBounds=new B(this._point.subtract(n),this._point.add(n))},_update:function(){this._map&&this._updatePath()},_updatePath:function(){this._renderer._updateCircle(this)},_empty:function(){return this._radius&&!this._renderer._bounds.intersects(this._pxBounds)},_containsPoint:function(t){return t.distanceTo(this._point)<=this._radius+this._clickTolerance()}});function rn(t,e){return new sn(t,e)}var an=sn.extend({initialize:function(t,e,n){if("number"==typeof e&&(e=i({},n,{radius:e})),p(this,e),this._latlng=H(t),isNaN(this.options.radius))throw new Error("Circle radius cannot be NaN");this._mRadius=this.options.radius},setRadius:function(t){return this._mRadius=t,this.redraw()},getRadius:function(){return this._mRadius},getBounds:function(){var t=[this._radius,this._radiusY||this._radius];return new N(this._map.layerPointToLatLng(this._point.subtract(t)),this._map.layerPointToLatLng(this._point.add(t)))},setStyle:on.prototype.setStyle,_project:function(){var t=this._latlng.lng,e=this._latlng.lat,i=this._map,n=i.options.crs;if(n.distance===F.distance){var o=Math.PI/180,s=this._mRadius/F.R/o,r=i.project([e+s,t]),a=i.project([e-s,t]),l=r.add(a).divideBy(2),h=i.unproject(l).lat,c=Math.acos((Math.cos(s*o)-Math.sin(e*o)*Math.sin(h*o))/(Math.cos(e*o)*Math.cos(h*o)))/o;(isNaN(c)||0===c)&&(c=s/Math.cos(Math.PI/180*e)),this._point=l.subtract(i.getPixelOrigin()),this._radius=isNaN(c)?0:l.x-i.project([h,t-c]).x,this._radiusY=l.y-r.y}else{var d=n.unproject(n.project(this._latlng).subtract([this._mRadius,0]));this._point=i.latLngToLayerPoint(this._latlng),this._radius=this._point.x-i.latLngToLayerPoint(d).x}this._updateBounds()}});function ln(t,e,i){return new an(t,e,i)}var hn=on.extend({options:{smoothFactor:1,noClip:!1},initialize:function(t,e){p(this,e),this._setLatLngs(t)},getLatLngs:function(){return this._latlngs},setLatLngs:function(t){return this._setLatLngs(t),this.redraw()},isEmpty:function(){return!this._latlngs.length},closestLayerPoint:function(t){for(var e,i,n=1/0,o=null,s=Oi,r=0,a=this._parts.length;r<a;r++)for(var l=this._parts[r],h=1,c=l.length;h<c;h++){var d=s(t,e=l[h-1],i=l[h],!0);d<n&&(n=d,o=s(t,e,i))}return o&&(o.distance=Math.sqrt(n)),o},getCenter:function(){if(!this._map)throw new Error("Must add layer to map before using getCenter()");return Ni(this._defaultShape(),this._map.options.crs)},getBounds:function(){return this._bounds},addLatLng:function(t,e){return e=e||this._defaultShape(),t=H(t),e.push(t),this._bounds.extend(t),this.redraw()},_setLatLngs:function(t){this._bounds=new N,this._latlngs=this._convertLatLngs(t)},_defaultShape:function(){return Bi(this._latlngs)?this._latlngs:this._latlngs[0]},_convertLatLngs:function(t){for(var e=[],i=Bi(t),n=0,o=t.length;n<o;n++)i?(e[n]=H(t[n]),this._bounds.extend(e[n])):e[n]=this._convertLatLngs(t[n]);return e},_project:function(){var t=new B;this._rings=[],this._projectLatlngs(this._latlngs,this._rings,t),this._bounds.isValid()&&t.isValid()&&(this._rawPxBounds=t,this._updateBounds())},_updateBounds:function(){var t=this._clickTolerance(),e=new $(t,t);this._rawPxBounds&&(this._pxBounds=new B([this._rawPxBounds.min.subtract(e),this._rawPxBounds.max.add(e)]))},_projectLatlngs:function(t,e,i){var n,o,s=t.length;if(t[0]instanceof R){for(o=[],n=0;n<s;n++)o[n]=this._map.latLngToLayerPoint(t[n]),i.extend(o[n]);e.push(o)}else for(n=0;n<s;n++)this._projectLatlngs(t[n],e,i)},_clipPoints:function(){var t=this._renderer._bounds;if(this._parts=[],this._pxBounds&&this._pxBounds.intersects(t))if(this.options.noClip)this._parts=this._rings;else{var e,i,n,o,s,r,a,l=this._parts;for(e=0,n=0,o=this._rings.length;e<o;e++)for(i=0,s=(a=this._rings[e]).length;i<s-1;i++)(r=zi(a[i],a[i+1],t,i,!0))&&(l[n]=l[n]||[],l[n].push(r[0]),r[1]===a[i+1]&&i!==s-2||(l[n].push(r[1]),n++))}},_simplifyPoints:function(){for(var t=this._parts,e=this.options.smoothFactor,i=0,n=t.length;i<n;i++)t[i]=Li(t[i],e)},_update:function(){this._map&&(this._clipPoints(),this._simplifyPoints(),this._updatePath())},_updatePath:function(){this._renderer._updatePoly(this)},_containsPoint:function(t,e){var i,n,o,s,r,a,l=this._clickTolerance();if(!this._pxBounds||!this._pxBounds.contains(t))return!1;for(i=0,s=this._parts.length;i<s;i++)for(n=0,o=(r=(a=this._parts[i]).length)-1;n<r;o=n++)if((e||0!==n)&&Pi(t,a[o],a[n])<=l)return!0;return!1}});function cn(t,e){return new hn(t,e)}hn._flat=Zi;var dn=hn.extend({options:{fill:!0},isEmpty:function(){return!this._latlngs.length||!this._latlngs[0].length},getCenter:function(){if(!this._map)throw new Error("Must add layer to map before using getCenter()");return xi(this._defaultShape(),this._map.options.crs)},_convertLatLngs:function(t){var e=hn.prototype._convertLatLngs.call(this,t),i=e.length;return i>=2&&e[0]instanceof R&&e[0].equals(e[i-1])&&e.pop(),e},_setLatLngs:function(t){hn.prototype._setLatLngs.call(this,t),Bi(this._latlngs)&&(this._latlngs=[this._latlngs])},_defaultShape:function(){return Bi(this._latlngs[0])?this._latlngs[0]:this._latlngs[0][0]},_clipPoints:function(){var t=this._renderer._bounds,e=this.options.weight,i=new $(e,e);if(t=new B(t.min.subtract(i),t.max.add(i)),this._parts=[],this._pxBounds&&this._pxBounds.intersects(t))if(this.options.noClip)this._parts=this._rings;else for(var n,o=0,s=this._rings.length;o<s;o++)(n=bi(this._rings[o],t,!0)).length&&this._parts.push(n)},_updatePath:function(){this._renderer._updatePoly(this,!0)},_containsPoint:function(t){var e,i,n,o,s,r,a,l,h=!1;if(!this._pxBounds||!this._pxBounds.contains(t))return!1;for(o=0,a=this._parts.length;o<a;o++)for(s=0,r=(l=(e=this._parts[o]).length)-1;s<l;r=s++)(i=e[s]).y>t.y!=(n=e[r]).y>t.y&&t.x<(n.x-i.x)*(t.y-i.y)/(n.y-i.y)+i.x&&(h=!h);return h||hn.prototype._containsPoint.call(this,t,!0)}});function un(t,e){return new dn(t,e)}var pn=Ki.extend({initialize:function(t,e){p(this,e),this._layers={},t&&this.addData(t)},addData:function(t){var e,i,n,o=g(t)?t:t.features;if(o){for(e=0,i=o.length;e<i;e++)((n=o[e]).geometries||n.geometry||n.features||n.coordinates)&&this.addData(n);return this}var s=this.options;if(s.filter&&!s.filter(t))return this;var r=_n(t,s);return r?(r.feature=xn(t),r.defaultOptions=r.options,this.resetStyle(r),s.onEachFeature&&s.onEachFeature(t,r),this.addLayer(r)):this},resetStyle:function(t){return void 0===t?this.eachLayer(this.resetStyle,this):(t.options=i({},t.defaultOptions),this._setLayerStyle(t,this.options.style),this)},setStyle:function(t){return this.eachLayer(function(e){this._setLayerStyle(e,t)},this)},_setLayerStyle:function(t,e){t.setStyle&&("function"==typeof e&&(e=e(t.feature)),t.setStyle(e))}});function _n(t,e){var i,n,o,s,r="Feature"===t.type?t.geometry:t,a=r?r.coordinates:null,l=[],h=e&&e.pointToLayer,c=e&&e.coordsToLatLng||fn;if(!a&&!r)return null;switch(r.type){case"Point":return mn(h,t,i=c(a),e);case"MultiPoint":for(o=0,s=a.length;o<s;o++)i=c(a[o]),l.push(mn(h,t,i,e));return new Ki(l);case"LineString":case"MultiLineString":return n=gn(a,"LineString"===r.type?0:1,c),new hn(n,e);case"Polygon":case"MultiPolygon":return n=gn(a,"Polygon"===r.type?1:2,c),new dn(n,e);case"GeometryCollection":for(o=0,s=r.geometries.length;o<s;o++){var d=_n({geometry:r.geometries[o],type:"Feature",properties:t.properties},e);d&&l.push(d)}return new Ki(l);case"FeatureCollection":for(o=0,s=r.features.length;o<s;o++){var u=_n(r.features[o],e);u&&l.push(u)}return new Ki(l);default:throw new Error("Invalid GeoJSON object.")}}function mn(t,e,i,n){return t?t(e,i):new en(i,n&&n.markersInheritOptions&&n)}function fn(t){return new R(t[1],t[0],t[2])}function gn(t,e,i){for(var n,o=[],s=0,r=t.length;s<r;s++)n=e?gn(t[s],e-1,i):(i||fn)(t[s]),o.push(n);return o}function vn(t,e){return void 0!==(t=H(t)).alt?[c(t.lng,e),c(t.lat,e),c(t.alt,e)]:[c(t.lng,e),c(t.lat,e)]}function yn(t,e,i,n){for(var o=[],s=0,r=t.length;s<r;s++)o.push(e?yn(t[s],Bi(t[s])?0:e-1,i,n):vn(t[s],n));return!e&&i&&o.length>0&&o.push(o[0].slice()),o}function bn(t,e){return t.feature?i({},t.feature,{geometry:e}):xn(e)}function xn(t){return"Feature"===t.type||"FeatureCollection"===t.type?t:{type:"Feature",properties:{},geometry:t}}var wn={toGeoJSON:function(t){return bn(this,{type:"Point",coordinates:vn(this.getLatLng(),t)})}};function Cn(t,e){return new pn(t,e)}en.include(wn),an.include(wn),sn.include(wn),hn.include({toGeoJSON:function(t){var e=!Bi(this._latlngs);return bn(this,{type:(e?"Multi":"")+"LineString",coordinates:yn(this._latlngs,e?1:0,!1,t)})}}),dn.include({toGeoJSON:function(t){var e=!Bi(this._latlngs),i=e&&!Bi(this._latlngs[0]),n=yn(this._latlngs,i?2:e?1:0,!0,t);return e||(n=[n]),bn(this,{type:(i?"Multi":"")+"Polygon",coordinates:n})}}),Gi.include({toMultiPoint:function(t){var e=[];return this.eachLayer(function(i){e.push(i.toGeoJSON(t).geometry.coordinates)}),bn(this,{type:"MultiPoint",coordinates:e})},toGeoJSON:function(t){var e=this.feature&&this.feature.geometry&&this.feature.geometry.type;if("MultiPoint"===e)return this.toMultiPoint(t);var i="GeometryCollection"===e,n=[];return this.eachLayer(function(e){if(e.toGeoJSON){var o=e.toGeoJSON(t);if(i)n.push(o.geometry);else{var s=xn(o);"FeatureCollection"===s.type?n.push.apply(n,s.features):n.push(s)}}}),i?bn(this,{geometries:n,type:"GeometryCollection"}):{type:"FeatureCollection",features:n}}});var kn=Cn,Ln=Vi.extend({options:{opacity:1,alt:"",interactive:!1,crossOrigin:!1,errorOverlayUrl:"",zIndex:1,className:""},initialize:function(t,e,i){this._url=t,this._bounds=D(e),p(this,i)},onAdd:function(){this._image||(this._initImage(),this.options.opacity<1&&this._updateOpacity()),this.options.interactive&&(be(this._image,"leaflet-interactive"),this.addInteractiveTarget(this._image)),this.getPane().appendChild(this._image),this._reset()},onRemove:function(){me(this._image),this.options.interactive&&this.removeInteractiveTarget(this._image)},setOpacity:function(t){return this.options.opacity=t,this._image&&this._updateOpacity(),this},setStyle:function(t){return t.opacity&&this.setOpacity(t.opacity),this},bringToFront:function(){return this._map&&ge(this._image),this},bringToBack:function(){return this._map&&ve(this._image),this},setUrl:function(t){return this._url=t,this._image&&(this._image.src=t),this},setBounds:function(t){return this._bounds=D(t),this._map&&this._reset(),this},getEvents:function(){var t={zoom:this._reset,viewreset:this._reset};return this._zoomAnimated&&(t.zoomanim=this._animateZoom),t},setZIndex:function(t){return this.options.zIndex=t,this._updateZIndex(),this},getBounds:function(){return this._bounds},getElement:function(){return this._image},_initImage:function(){var t="IMG"===this._url.tagName,e=this._image=t?this._url:_e("img");be(e,"leaflet-image-layer"),this._zoomAnimated&&be(e,"leaflet-zoom-animated"),this.options.className&&be(e,this.options.className),e.onselectstart=h,e.onmousemove=h,e.onload=o(this.fire,this,"load"),e.onerror=o(this._overlayOnError,this,"error"),(this.options.crossOrigin||""===this.options.crossOrigin)&&(e.crossOrigin=!0===this.options.crossOrigin?"":this.options.crossOrigin),this.options.zIndex&&this._updateZIndex(),t?this._url=e.src:(e.src=this._url,e.alt=this.options.alt)},_animateZoom:function(t){var e=this._map.getZoomScale(t.zoom),i=this._map._latLngBoundsToNewLayerBounds(this._bounds,t.zoom,t.center).min;Te(this._image,i,e)},_reset:function(){var t=this._image,e=new B(this._map.latLngToLayerPoint(this._bounds.getNorthWest()),this._map.latLngToLayerPoint(this._bounds.getSouthEast())),i=e.getSize();Se(t,e.min),t.style.width=i.x+"px",t.style.height=i.y+"px"},_updateOpacity:function(){ke(this._image,this.options.opacity)},_updateZIndex:function(){this._image&&null!=this.options.zIndex&&(this._image.style.zIndex=this.options.zIndex)},_overlayOnError:function(){this.fire("error");var t=this.options.errorOverlayUrl;t&&this._url!==t&&(this._url=t,this._image.src=t)},getCenter:function(){return this._bounds.getCenter()}}),Pn=function(t,e,i){return new Ln(t,e,i)},Tn=Ln.extend({options:{autoplay:!0,loop:!0,keepAspectRatio:!0,muted:!1,playsInline:!0},_initImage:function(){var t="VIDEO"===this._url.tagName,e=this._image=t?this._url:_e("video");if(be(e,"leaflet-image-layer"),this._zoomAnimated&&be(e,"leaflet-zoom-animated"),this.options.className&&be(e,this.options.className),e.onselectstart=h,e.onmousemove=h,e.onloadeddata=o(this.fire,this,"load"),t){for(var i=e.getElementsByTagName("source"),n=[],s=0;s<i.length;s++)n.push(i[s].src);this._url=i.length>0?n:[e.src]}else{g(this._url)||(this._url=[this._url]),!this.options.keepAspectRatio&&Object.prototype.hasOwnProperty.call(e.style,"objectFit")&&(e.style.objectFit="fill"),e.autoplay=!!this.options.autoplay,e.loop=!!this.options.loop,e.muted=!!this.options.muted,e.playsInline=!!this.options.playsInline;for(var r=0;r<this._url.length;r++){var a=_e("source");a.src=this._url[r],e.appendChild(a)}}}});function Sn(t,e,i){return new Tn(t,e,i)}var Mn=Ln.extend({_initImage:function(){var t=this._image=this._url;be(t,"leaflet-image-layer"),this._zoomAnimated&&be(t,"leaflet-zoom-animated"),this.options.className&&be(t,this.options.className),t.onselectstart=h,t.onmousemove=h}});function An(t,e,i){return new Mn(t,e,i)}var zn=Vi.extend({options:{interactive:!1,offset:[0,0],className:"",pane:void 0,content:""},initialize:function(t,e){t&&(t instanceof R||g(t))?(this._latlng=H(t),p(this,e)):(p(this,t),this._source=e),this.options.content&&(this._content=this.options.content)},openOn:function(t){return(t=arguments.length?t:this._source._map).hasLayer(this)||t.addLayer(this),this},close:function(){return this._map&&this._map.removeLayer(this),this},toggle:function(t){return this._map?this.close():(arguments.length?this._source=t:t=this._source,this._prepareOpen(),this.openOn(t._map)),this},onAdd:function(t){this._zoomAnimated=t._zoomAnimated,this._container||this._initLayout(),t._fadeAnimated&&ke(this._container,0),clearTimeout(this._removeTimeout),this.getPane().appendChild(this._container),this.update(),t._fadeAnimated&&ke(this._container,1),this.bringToFront(),this.options.interactive&&(be(this._container,"leaflet-interactive"),this.addInteractiveTarget(this._container))},onRemove:function(t){t._fadeAnimated?(ke(this._container,0),this._removeTimeout=setTimeout(o(me,void 0,this._container),200)):me(this._container),this.options.interactive&&(xe(this._container,"leaflet-interactive"),this.removeInteractiveTarget(this._container))},getLatLng:function(){return this._latlng},setLatLng:function(t){return this._latlng=H(t),this._map&&(this._updatePosition(),this._adjustPan()),this},getContent:function(){return this._content},setContent:function(t){return this._content=t,this.update(),this},getElement:function(){return this._container},update:function(){this._map&&(this._container.style.visibility="hidden",this._updateContent(),this._updateLayout(),this._updatePosition(),this._container.style.visibility="",this._adjustPan())},getEvents:function(){var t={zoom:this._updatePosition,viewreset:this._updatePosition};return this._zoomAnimated&&(t.zoomanim=this._animateZoom),t},isOpen:function(){return!!this._map&&this._map.hasLayer(this)},bringToFront:function(){return this._map&&ge(this._container),this},bringToBack:function(){return this._map&&ve(this._container),this},_prepareOpen:function(t){var e=this._source;if(!e._map)return!1;if(e instanceof Ki){e=null;var i=this._source._layers;for(var n in i)if(i[n]._map){e=i[n];break}if(!e)return!1;this._source=e}if(!t)if(e.getCenter)t=e.getCenter();else if(e.getLatLng)t=e.getLatLng();else{if(!e.getBounds)throw new Error("Unable to get source layer LatLng.");t=e.getBounds().getCenter()}return this.setLatLng(t),this._map&&this.update(),!0},_updateContent:function(){if(this._content){var t=this._contentNode,e="function"==typeof this._content?this._content(this._source||this):this._content;if("string"==typeof e)t.innerHTML=e;else{for(;t.hasChildNodes();)t.removeChild(t.firstChild);t.appendChild(e)}this.fire("contentupdate")}},_updatePosition:function(){if(this._map){var t=this._map.latLngToLayerPoint(this._latlng),e=O(this.options.offset),i=this._getAnchor();this._zoomAnimated?Se(this._container,t.add(i)):e=e.add(t).add(i);var n=this._containerBottom=-e.y,o=this._containerLeft=-Math.round(this._containerWidth/2)+e.x;this._container.style.bottom=n+"px",this._container.style.left=o+"px"}},_getAnchor:function(){return[0,0]}});ni.include({_initOverlay:function(t,e,i,n){var o=e;return o instanceof t||(o=new t(n).setContent(e)),i&&o.setLatLng(i),o}}),Vi.include({_initOverlay:function(t,e,i,n){var o=i;return o instanceof t?(p(o,n),o._source=this):(o=e&&!n?e:new t(n,this)).setContent(i),o}});var En=zn.extend({options:{pane:"popupPane",offset:[0,7],maxWidth:300,minWidth:50,maxHeight:null,autoPan:!0,autoPanPaddingTopLeft:null,autoPanPaddingBottomRight:null,autoPanPadding:[5,5],keepInView:!1,closeButton:!0,autoClose:!0,closeOnEscapeKey:!0,className:""},openOn:function(t){return!(t=arguments.length?t:this._source._map).hasLayer(this)&&t._popup&&t._popup.options.autoClose&&t.removeLayer(t._popup),t._popup=this,zn.prototype.openOn.call(this,t)},onAdd:function(t){zn.prototype.onAdd.call(this,t),t.fire("popupopen",{popup:this}),this._source&&(this._source.fire("popupopen",{popup:this},!0),this._source instanceof on||this._source.on("preclick",We))},onRemove:function(t){zn.prototype.onRemove.call(this,t),t.fire("popupclose",{popup:this}),this._source&&(this._source.fire("popupclose",{popup:this},!0),this._source instanceof on||this._source.off("preclick",We))},getEvents:function(){var t=zn.prototype.getEvents.call(this);return(void 0!==this.options.closeOnClick?this.options.closeOnClick:this._map.options.closePopupOnClick)&&(t.preclick=this.close),this.options.keepInView&&(t.moveend=this._adjustPan),t},_initLayout:function(){var t="leaflet-popup",e=this._container=_e("div",t+" "+(this.options.className||"")+" leaflet-zoom-animated"),i=this._wrapper=_e("div",t+"-content-wrapper",e);if(this._contentNode=_e("div",t+"-content",i),Ge(e),Ve(this._contentNode),Ne(e,"contextmenu",We),this._tipContainer=_e("div",t+"-tip-container",e),this._tip=_e("div",t+"-tip",this._tipContainer),this.options.closeButton){var n=this._closeButton=_e("a",t+"-close-button",e);n.setAttribute("role","button"),n.setAttribute("aria-label","Close popup"),n.href="#close",n.innerHTML='<span aria-hidden="true">&#215;</span>',Ne(n,"click",function(t){qe(t),this.close()},this)}},_updateLayout:function(){var t=this._contentNode,e=t.style;e.width="",e.whiteSpace="nowrap";var i=t.offsetWidth;i=Math.min(i,this.options.maxWidth),i=Math.max(i,this.options.minWidth),e.width=i+1+"px",e.whiteSpace="",e.height="";var n=this.options.maxHeight,o="leaflet-popup-scrolled";n&&t.offsetHeight>n?(e.height=n+"px",be(t,o)):xe(t,o),this._containerWidth=this._container.offsetWidth},_animateZoom:function(t){var e=this._map._latLngToNewLayerPoint(this._latlng,t.zoom,t.center),i=this._getAnchor();Se(this._container,e.add(i))},_adjustPan:function(){if(this.options.autoPan)if(this._map._panAnim&&this._map._panAnim.stop(),this._autopanning)this._autopanning=!1;else{var t=this._map,e=parseInt(pe(this._container,"marginBottom"),10)||0,i=this._container.offsetHeight+e,n=this._containerWidth,o=new $(this._containerLeft,-i-this._containerBottom);o._add(Me(this._container));var s=t.layerPointToContainerPoint(o),r=O(this.options.autoPanPadding),a=O(this.options.autoPanPaddingTopLeft||r),l=O(this.options.autoPanPaddingBottomRight||r),h=t.getSize(),c=0,d=0;s.x+n+l.x>h.x&&(c=s.x+n-h.x+l.x),s.x-c-a.x<0&&(c=s.x-a.x),s.y+i+l.y>h.y&&(d=s.y+i-h.y+l.y),s.y-d-a.y<0&&(d=s.y-a.y),(c||d)&&(this.options.keepInView&&(this._autopanning=!0),t.fire("autopanstart").panBy([c,d]))}},_getAnchor:function(){return O(this._source&&this._source._getPopupAnchor?this._source._getPopupAnchor():[0,0])}}),$n=function(t,e){return new En(t,e)};ni.mergeOptions({closePopupOnClick:!0}),ni.include({openPopup:function(t,e,i){return this._initOverlay(En,t,e,i).openOn(this),this},closePopup:function(t){return(t=arguments.length?t:this._popup)&&t.close(),this}}),Vi.include({bindPopup:function(t,e){return this._popup=this._initOverlay(En,this._popup,t,e),this._popupHandlersAdded||(this.on({click:this._openPopup,keypress:this._onKeyPress,remove:this.closePopup,move:this._movePopup}),this._popupHandlersAdded=!0),this},unbindPopup:function(){return this._popup&&(this.off({click:this._openPopup,keypress:this._onKeyPress,remove:this.closePopup,move:this._movePopup}),this._popupHandlersAdded=!1,this._popup=null),this},openPopup:function(t){return this._popup&&(this instanceof Ki||(this._popup._source=this),this._popup._prepareOpen(t||this._latlng)&&this._popup.openOn(this._map)),this},closePopup:function(){return this._popup&&this._popup.close(),this},togglePopup:function(){return this._popup&&this._popup.toggle(this),this},isPopupOpen:function(){return!!this._popup&&this._popup.isOpen()},setPopupContent:function(t){return this._popup&&this._popup.setContent(t),this},getPopup:function(){return this._popup},_openPopup:function(t){if(this._popup&&this._map){Ke(t);var e=t.layer||t.target;this._popup._source!==e||e instanceof on?(this._popup._source=e,this.openPopup(t.latlng)):this._map.hasLayer(this._popup)?this.closePopup():this.openPopup(t.latlng)}},_movePopup:function(t){this._popup.setLatLng(t.latlng)},_onKeyPress:function(t){13===t.originalEvent.keyCode&&this._openPopup(t)}});var In=zn.extend({options:{pane:"tooltipPane",offset:[0,0],direction:"auto",permanent:!1,sticky:!1,opacity:.9},onAdd:function(t){zn.prototype.onAdd.call(this,t),this.setOpacity(this.options.opacity),t.fire("tooltipopen",{tooltip:this}),this._source&&(this.addEventParent(this._source),this._source.fire("tooltipopen",{tooltip:this},!0))},onRemove:function(t){zn.prototype.onRemove.call(this,t),t.fire("tooltipclose",{tooltip:this}),this._source&&(this.removeEventParent(this._source),this._source.fire("tooltipclose",{tooltip:this},!0))},getEvents:function(){var t=zn.prototype.getEvents.call(this);return this.options.permanent||(t.preclick=this.close),t},_initLayout:function(){this._contentNode=this._container=_e("div","leaflet-tooltip "+(this.options.className||"")+" leaflet-zoom-"+(this._zoomAnimated?"animated":"hide")),this._container.setAttribute("role","tooltip"),this._container.setAttribute("id","leaflet-tooltip-"+r(this))},_updateLayout:function(){},_adjustPan:function(){},_setPosition:function(t){var e,i,n=this._map,o=this._container,s=n.latLngToContainerPoint(n.getCenter()),r=n.layerPointToContainerPoint(t),a=this.options.direction,l=o.offsetWidth,h=o.offsetHeight,c=O(this.options.offset),d=this._getAnchor();"top"===a?(e=l/2,i=h):"bottom"===a?(e=l/2,i=0):"center"===a?(e=l/2,i=h/2):"right"===a?(e=0,i=h/2):"left"===a?(e=l,i=h/2):r.x<s.x?(a="right",e=0,i=h/2):(a="left",e=l+2*(c.x+d.x),i=h/2),t=t.subtract(O(e,i,!0)).add(c).add(d),xe(o,"leaflet-tooltip-right"),xe(o,"leaflet-tooltip-left"),xe(o,"leaflet-tooltip-top"),xe(o,"leaflet-tooltip-bottom"),be(o,"leaflet-tooltip-"+a),Se(o,t)},_updatePosition:function(){var t=this._map.latLngToLayerPoint(this._latlng);this._setPosition(t)},setOpacity:function(t){this.options.opacity=t,this._container&&ke(this._container,t)},_animateZoom:function(t){var e=this._map._latLngToNewLayerPoint(this._latlng,t.zoom,t.center);this._setPosition(e)},_getAnchor:function(){return O(this._source&&this._source._getTooltipAnchor&&!this.options.sticky?this._source._getTooltipAnchor():[0,0])}}),On=function(t,e){return new In(t,e)};ni.include({openTooltip:function(t,e,i){return this._initOverlay(In,t,e,i).openOn(this),this},closeTooltip:function(t){return t.close(),this}}),Vi.include({bindTooltip:function(t,e){return this._tooltip&&this.isTooltipOpen()&&this.unbindTooltip(),this._tooltip=this._initOverlay(In,this._tooltip,t,e),this._initTooltipInteractions(),this._tooltip.options.permanent&&this._map&&this._map.hasLayer(this)&&this.openTooltip(),this},unbindTooltip:function(){return this._tooltip&&(this._initTooltipInteractions(!0),this.closeTooltip(),this._tooltip=null),this},_initTooltipInteractions:function(t){if(t||!this._tooltipHandlersAdded){var e=t?"off":"on",i={remove:this.closeTooltip,move:this._moveTooltip};this._tooltip.options.permanent?i.add=this._openTooltip:(i.mouseover=this._openTooltip,i.mouseout=this.closeTooltip,i.click=this._openTooltip,this._map?this._addFocusListeners():i.add=this._addFocusListeners),this._tooltip.options.sticky&&(i.mousemove=this._moveTooltip),this[e](i),this._tooltipHandlersAdded=!t}},openTooltip:function(t){return this._tooltip&&(this instanceof Ki||(this._tooltip._source=this),this._tooltip._prepareOpen(t)&&(this._tooltip.openOn(this._map),this.getElement?this._setAriaDescribedByOnLayer(this):this.eachLayer&&this.eachLayer(this._setAriaDescribedByOnLayer,this))),this},closeTooltip:function(){if(this._tooltip)return this._tooltip.close()},toggleTooltip:function(){return this._tooltip&&this._tooltip.toggle(this),this},isTooltipOpen:function(){return this._tooltip.isOpen()},setTooltipContent:function(t){return this._tooltip&&this._tooltip.setContent(t),this},getTooltip:function(){return this._tooltip},_addFocusListeners:function(){this.getElement?this._addFocusListenersOnLayer(this):this.eachLayer&&this.eachLayer(this._addFocusListenersOnLayer,this)},_addFocusListenersOnLayer:function(t){var e="function"==typeof t.getElement&&t.getElement();e&&(Ne(e,"focus",function(){this._tooltip._source=t,this.openTooltip()},this),Ne(e,"blur",this.closeTooltip,this))},_setAriaDescribedByOnLayer:function(t){var e="function"==typeof t.getElement&&t.getElement();e&&e.setAttribute("aria-describedby",this._tooltip._container.id)},_openTooltip:function(t){if(this._tooltip&&this._map)if(this._map.dragging&&this._map.dragging.moving()&&!this._openOnceFlag){this._openOnceFlag=!0;var e=this;this._map.once("moveend",function(){e._openOnceFlag=!1,e._openTooltip(t)})}else this._tooltip._source=t.layer||t.target,this.openTooltip(this._tooltip.options.sticky?t.latlng:void 0)},_moveTooltip:function(t){var e,i,n=t.latlng;this._tooltip.options.sticky&&t.originalEvent&&(e=this._map.mouseEventToContainerPoint(t.originalEvent),i=this._map.containerPointToLayerPoint(e),n=this._map.layerPointToLatLng(i)),this._tooltip.setLatLng(n)}});var Bn=Yi.extend({options:{iconSize:[12,12],html:!1,bgPos:null,className:"leaflet-div-icon"},createIcon:function(t){var e=t&&"DIV"===t.tagName?t:document.createElement("div"),i=this.options;if(i.html instanceof Element?(fe(e),e.appendChild(i.html)):e.innerHTML=!1!==i.html?i.html:"",i.bgPos){var n=O(i.bgPos);e.style.backgroundPosition=-n.x+"px "+-n.y+"px"}return this._setIconStyles(e,"icon"),e},createShadow:function(){return null}});function Zn(t){return new Bn(t)}Yi.Default=Qi;var Nn=Vi.extend({options:{tileSize:256,opacity:1,updateWhenIdle:Zt.mobile,updateWhenZooming:!0,updateInterval:200,zIndex:1,bounds:null,minZoom:0,maxZoom:void 0,maxNativeZoom:void 0,minNativeZoom:void 0,noWrap:!1,pane:"tilePane",className:"",keepBuffer:2},initialize:function(t){p(this,t)},onAdd:function(){this._initContainer(),this._levels={},this._tiles={},this._resetView()},beforeAdd:function(t){t._addZoomLimit(this)},onRemove:function(t){this._removeAllTiles(),me(this._container),t._removeZoomLimit(this),this._container=null,this._tileZoom=void 0},bringToFront:function(){return this._map&&(ge(this._container),this._setAutoZIndex(Math.max)),this},bringToBack:function(){return this._map&&(ve(this._container),this._setAutoZIndex(Math.min)),this},getContainer:function(){return this._container},setOpacity:function(t){return this.options.opacity=t,this._updateOpacity(),this},setZIndex:function(t){return this.options.zIndex=t,this._updateZIndex(),this},isLoading:function(){return this._loading},redraw:function(){if(this._map){this._removeAllTiles();var t=this._clampZoom(this._map.getZoom());t!==this._tileZoom&&(this._tileZoom=t,this._updateLevels()),this._update()}return this},getEvents:function(){var t={viewprereset:this._invalidateAll,viewreset:this._resetView,zoom:this._resetView,moveend:this._onMoveEnd};return this.options.updateWhenIdle||(this._onMove||(this._onMove=a(this._onMoveEnd,this.options.updateInterval,this)),t.move=this._onMove),this._zoomAnimated&&(t.zoomanim=this._animateZoom),t},createTile:function(){return document.createElement("div")},getTileSize:function(){var t=this.options.tileSize;return t instanceof $?t:new $(t,t)},_updateZIndex:function(){this._container&&null!=this.options.zIndex&&(this._container.style.zIndex=this.options.zIndex)},_setAutoZIndex:function(t){for(var e,i=this.getPane().children,n=-t(-1/0,1/0),o=0,s=i.length;o<s;o++)e=i[o].style.zIndex,i[o]!==this._container&&e&&(n=t(n,+e));isFinite(n)&&(this.options.zIndex=n+t(-1,1),this._updateZIndex())},_updateOpacity:function(){if(this._map&&!Zt.ielt9){ke(this._container,this.options.opacity);var t=+new Date,e=!1,i=!1;for(var n in this._tiles){var o=this._tiles[n];if(o.current&&o.loaded){var s=Math.min(1,(t-o.loaded)/200);ke(o.el,s),s<1?e=!0:(o.active?i=!0:this._onOpaqueTile(o),o.active=!0)}}i&&!this._noPrune&&this._pruneTiles(),e&&(T(this._fadeFrame),this._fadeFrame=P(this._updateOpacity,this))}},_onOpaqueTile:h,_initContainer:function(){this._container||(this._container=_e("div","leaflet-layer "+(this.options.className||"")),this._updateZIndex(),this.options.opacity<1&&this._updateOpacity(),this.getPane().appendChild(this._container))},_updateLevels:function(){var t=this._tileZoom,e=this.options.maxZoom;if(void 0!==t){for(var i in this._levels)i=Number(i),this._levels[i].el.children.length||i===t?(this._levels[i].el.style.zIndex=e-Math.abs(t-i),this._onUpdateLevel(i)):(me(this._levels[i].el),this._removeTilesAtZoom(i),this._onRemoveLevel(i),delete this._levels[i]);var n=this._levels[t],o=this._map;return n||((n=this._levels[t]={}).el=_e("div","leaflet-tile-container leaflet-zoom-animated",this._container),n.el.style.zIndex=e,n.origin=o.project(o.unproject(o.getPixelOrigin()),t).round(),n.zoom=t,this._setZoomTransform(n,o.getCenter(),o.getZoom()),this._onCreateLevel(n)),this._level=n,n}},_onUpdateLevel:h,_onRemoveLevel:h,_onCreateLevel:h,_pruneTiles:function(){if(this._map){var t,e,i=this._map.getZoom();if(i>this.options.maxZoom||i<this.options.minZoom)this._removeAllTiles();else{for(t in this._tiles)(e=this._tiles[t]).retain=e.current;for(t in this._tiles)if((e=this._tiles[t]).current&&!e.active){var n=e.coords;this._retainParent(n.x,n.y,n.z,n.z-5)||this._retainChildren(n.x,n.y,n.z,n.z+2)}for(t in this._tiles)this._tiles[t].retain||this._removeTile(t)}}},_removeTilesAtZoom:function(t){for(var e in this._tiles)this._tiles[e].coords.z===t&&this._removeTile(e)},_removeAllTiles:function(){for(var t in this._tiles)this._removeTile(t)},_invalidateAll:function(){for(var t in this._levels)me(this._levels[t].el),this._onRemoveLevel(Number(t)),delete this._levels[t];this._removeAllTiles(),this._tileZoom=void 0},_retainParent:function(t,e,i,n){var o=Math.floor(t/2),s=Math.floor(e/2),r=i-1,a=new $(+o,+s);a.z=+r;var l=this._tileCoordsToKey(a),h=this._tiles[l];return h&&h.active?(h.retain=!0,!0):(h&&h.loaded&&(h.retain=!0),r>n&&this._retainParent(o,s,r,n))},_retainChildren:function(t,e,i,n){for(var o=2*t;o<2*t+2;o++)for(var s=2*e;s<2*e+2;s++){var r=new $(o,s);r.z=i+1;var a=this._tileCoordsToKey(r),l=this._tiles[a];l&&l.active?l.retain=!0:(l&&l.loaded&&(l.retain=!0),i+1<n&&this._retainChildren(o,s,i+1,n))}},_resetView:function(t){var e=t&&(t.pinch||t.flyTo);this._setView(this._map.getCenter(),this._map.getZoom(),e,e)},_animateZoom:function(t){this._setView(t.center,t.zoom,!0,t.noUpdate)},_clampZoom:function(t){var e=this.options;return void 0!==e.minNativeZoom&&t<e.minNativeZoom?e.minNativeZoom:void 0!==e.maxNativeZoom&&e.maxNativeZoom<t?e.maxNativeZoom:t},_setView:function(t,e,i,n){var o=Math.round(e);o=void 0!==this.options.maxZoom&&o>this.options.maxZoom||void 0!==this.options.minZoom&&o<this.options.minZoom?void 0:this._clampZoom(o),n&&!(this.options.updateWhenZooming&&o!==this._tileZoom)||(this._tileZoom=o,this._abortLoading&&this._abortLoading(),this._updateLevels(),this._resetGrid(),void 0!==o&&this._update(t),i||this._pruneTiles(),this._noPrune=!!i),this._setZoomTransforms(t,e)},_setZoomTransforms:function(t,e){for(var i in this._levels)this._setZoomTransform(this._levels[i],t,e)},_setZoomTransform:function(t,e,i){var n=this._map.getZoomScale(i,t.zoom),o=t.origin.multiplyBy(n).subtract(this._map._getNewPixelOrigin(e,i)).round();Zt.any3d?Te(t.el,o,n):Se(t.el,o)},_resetGrid:function(){var t=this._map,e=t.options.crs,i=this._tileSize=this.getTileSize(),n=this._tileZoom,o=this._map.getPixelWorldBounds(this._tileZoom);o&&(this._globalTileRange=this._pxBoundsToTileRange(o)),this._wrapX=e.wrapLng&&!this.options.noWrap&&[Math.floor(t.project([0,e.wrapLng[0]],n).x/i.x),Math.ceil(t.project([0,e.wrapLng[1]],n).x/i.y)],this._wrapY=e.wrapLat&&!this.options.noWrap&&[Math.floor(t.project([e.wrapLat[0],0],n).y/i.x),Math.ceil(t.project([e.wrapLat[1],0],n).y/i.y)]},_onMoveEnd:function(){this._map&&!this._map._animatingZoom&&this._update()},_getTiledPixelBounds:function(t){var e=this._map,i=e._animatingZoom?Math.max(e._animateToZoom,e.getZoom()):e.getZoom(),n=e.getZoomScale(i,this._tileZoom),o=e.project(t,this._tileZoom).floor(),s=e.getSize().divideBy(2*n);return new B(o.subtract(s),o.add(s))},_update:function(t){var e=this._map;if(e){var i=this._clampZoom(e.getZoom());if(void 0===t&&(t=e.getCenter()),void 0!==this._tileZoom){var n=this._getTiledPixelBounds(t),o=this._pxBoundsToTileRange(n),s=o.getCenter(),r=[],a=this.options.keepBuffer,l=new B(o.getBottomLeft().subtract([a,-a]),o.getTopRight().add([a,-a]));if(!(isFinite(o.min.x)&&isFinite(o.min.y)&&isFinite(o.max.x)&&isFinite(o.max.y)))throw new Error("Attempted to load an infinite number of tiles");for(var h in this._tiles){var c=this._tiles[h].coords;c.z===this._tileZoom&&l.contains(new $(c.x,c.y))||(this._tiles[h].current=!1)}if(Math.abs(i-this._tileZoom)>1)this._setView(t,i);else{for(var d=o.min.y;d<=o.max.y;d++)for(var u=o.min.x;u<=o.max.x;u++){var p=new $(u,d);if(p.z=this._tileZoom,this._isValidTile(p)){var _=this._tiles[this._tileCoordsToKey(p)];_?_.current=!0:r.push(p)}}if(r.sort(function(t,e){return t.distanceTo(s)-e.distanceTo(s)}),0!==r.length){this._loading||(this._loading=!0,this.fire("loading"));var m=document.createDocumentFragment();for(u=0;u<r.length;u++)this._addTile(r[u],m);this._level.el.appendChild(m)}}}}},_isValidTile:function(t){var e=this._map.options.crs;if(!e.infinite){var i=this._globalTileRange;if(!e.wrapLng&&(t.x<i.min.x||t.x>i.max.x)||!e.wrapLat&&(t.y<i.min.y||t.y>i.max.y))return!1}if(!this.options.bounds)return!0;var n=this._tileCoordsToBounds(t);return D(this.options.bounds).overlaps(n)},_keyToBounds:function(t){return this._tileCoordsToBounds(this._keyToTileCoords(t))},_tileCoordsToNwSe:function(t){var e=this._map,i=this.getTileSize(),n=t.scaleBy(i),o=n.add(i);return[e.unproject(n,t.z),e.unproject(o,t.z)]},_tileCoordsToBounds:function(t){var e=this._tileCoordsToNwSe(t),i=new N(e[0],e[1]);return this.options.noWrap||(i=this._map.wrapLatLngBounds(i)),i},_tileCoordsToKey:function(t){return t.x+":"+t.y+":"+t.z},_keyToTileCoords:function(t){var e=t.split(":"),i=new $(+e[0],+e[1]);return i.z=+e[2],i},_removeTile:function(t){var e=this._tiles[t];e&&(me(e.el),delete this._tiles[t],this.fire("tileunload",{tile:e.el,coords:this._keyToTileCoords(t)}))},_initTile:function(t){be(t,"leaflet-tile");var e=this.getTileSize();t.style.width=e.x+"px",t.style.height=e.y+"px",t.onselectstart=h,t.onmousemove=h,Zt.ielt9&&this.options.opacity<1&&ke(t,this.options.opacity)},_addTile:function(t,e){var i=this._getTilePos(t),n=this._tileCoordsToKey(t),s=this.createTile(this._wrapCoords(t),o(this._tileReady,this,t));this._initTile(s),this.createTile.length<2&&P(o(this._tileReady,this,t,null,s)),Se(s,i),this._tiles[n]={el:s,coords:t,current:!0},e.appendChild(s),this.fire("tileloadstart",{tile:s,coords:t})},_tileReady:function(t,e,i){e&&this.fire("tileerror",{error:e,tile:i,coords:t});var n=this._tileCoordsToKey(t);(i=this._tiles[n])&&(i.loaded=+new Date,this._map._fadeAnimated?(ke(i.el,0),T(this._fadeFrame),this._fadeFrame=P(this._updateOpacity,this)):(i.active=!0,this._pruneTiles()),e||(be(i.el,"leaflet-tile-loaded"),this.fire("tileload",{tile:i.el,coords:t})),this._noTilesToLoad()&&(this._loading=!1,this.fire("load"),Zt.ielt9||!this._map._fadeAnimated?P(this._pruneTiles,this):setTimeout(o(this._pruneTiles,this),250)))},_getTilePos:function(t){return t.scaleBy(this.getTileSize()).subtract(this._level.origin)},_wrapCoords:function(t){var e=new $(this._wrapX?l(t.x,this._wrapX):t.x,this._wrapY?l(t.y,this._wrapY):t.y);return e.z=t.z,e},_pxBoundsToTileRange:function(t){var e=this.getTileSize();return new B(t.min.unscaleBy(e).floor(),t.max.unscaleBy(e).ceil().subtract([1,1]))},_noTilesToLoad:function(){for(var t in this._tiles)if(!this._tiles[t].loaded)return!1;return!0}});function Dn(t){return new Nn(t)}var Rn=Nn.extend({options:{minZoom:0,maxZoom:18,subdomains:"abc",errorTileUrl:"",zoomOffset:0,tms:!1,zoomReverse:!1,detectRetina:!1,crossOrigin:!1,referrerPolicy:!1},initialize:function(t,e){this._url=t,(e=p(this,e)).detectRetina&&Zt.retina&&e.maxZoom>0?(e.tileSize=Math.floor(e.tileSize/2),e.zoomReverse?(e.zoomOffset--,e.minZoom=Math.min(e.maxZoom,e.minZoom+1)):(e.zoomOffset++,e.maxZoom=Math.max(e.minZoom,e.maxZoom-1)),e.minZoom=Math.max(0,e.minZoom)):e.zoomReverse?e.minZoom=Math.min(e.maxZoom,e.minZoom):e.maxZoom=Math.max(e.minZoom,e.maxZoom),"string"==typeof e.subdomains&&(e.subdomains=e.subdomains.split("")),this.on("tileunload",this._onTileRemove)},setUrl:function(t,e){return this._url===t&&void 0===e&&(e=!0),this._url=t,e||this.redraw(),this},createTile:function(t,e){var i=document.createElement("img");return Ne(i,"load",o(this._tileOnLoad,this,e,i)),Ne(i,"error",o(this._tileOnError,this,e,i)),(this.options.crossOrigin||""===this.options.crossOrigin)&&(i.crossOrigin=!0===this.options.crossOrigin?"":this.options.crossOrigin),"string"==typeof this.options.referrerPolicy&&(i.referrerPolicy=this.options.referrerPolicy),i.alt="",i.src=this.getTileUrl(t),i},getTileUrl:function(t){var e={r:Zt.retina?"@2x":"",s:this._getSubdomain(t),x:t.x,y:t.y,z:this._getZoomForUrl()};if(this._map&&!this._map.options.crs.infinite){var n=this._globalTileRange.max.y-t.y;this.options.tms&&(e.y=n),e["-y"]=n}return f(this._url,i(e,this.options))},_tileOnLoad:function(t,e){Zt.ielt9?setTimeout(o(t,this,null,e),0):t(null,e)},_tileOnError:function(t,e,i){var n=this.options.errorTileUrl;n&&e.getAttribute("src")!==n&&(e.src=n),t(i,e)},_onTileRemove:function(t){t.tile.onload=null},_getZoomForUrl:function(){var t=this._tileZoom;return this.options.zoomReverse&&(t=this.options.maxZoom-t),t+this.options.zoomOffset},_getSubdomain:function(t){var e=Math.abs(t.x+t.y)%this.options.subdomains.length;return this.options.subdomains[e]},_abortLoading:function(){var t,e;for(t in this._tiles)if(this._tiles[t].coords.z!==this._tileZoom&&((e=this._tiles[t].el).onload=h,e.onerror=h,!e.complete)){e.src=y;var i=this._tiles[t].coords;me(e),delete this._tiles[t],this.fire("tileabort",{tile:e,coords:i})}},_removeTile:function(t){var e=this._tiles[t];if(e)return e.el.setAttribute("src",y),Nn.prototype._removeTile.call(this,t)},_tileReady:function(t,e,i){if(this._map&&(!i||i.getAttribute("src")!==y))return Nn.prototype._tileReady.call(this,t,e,i)}});function Hn(t,e){return new Rn(t,e)}var jn=Rn.extend({defaultWmsParams:{service:"WMS",request:"GetMap",layers:"",styles:"",format:"image/jpeg",transparent:!1,version:"1.1.1"},options:{crs:null,uppercase:!1},initialize:function(t,e){this._url=t;var n=i({},this.defaultWmsParams);for(var o in e)o in this.options||(n[o]=e[o]);var s=(e=p(this,e)).detectRetina&&Zt.retina?2:1,r=this.getTileSize();n.width=r.x*s,n.height=r.y*s,this.wmsParams=n},onAdd:function(t){this._crs=this.options.crs||t.options.crs,this._wmsVersion=parseFloat(this.wmsParams.version),this.wmsParams[this._wmsVersion>=1.3?"crs":"srs"]=this._crs.code,Rn.prototype.onAdd.call(this,t)},getTileUrl:function(t){var e=this._tileCoordsToNwSe(t),i=this._crs,n=Z(i.project(e[0]),i.project(e[1])),o=n.min,s=n.max,r=(this._wmsVersion>=1.3&&this._crs===Ui?[o.y,o.x,s.y,s.x]:[o.x,o.y,s.x,s.y]).join(","),a=Rn.prototype.getTileUrl.call(this,t);return a+_(this.wmsParams,a,this.options.uppercase)+(this.options.uppercase?"&BBOX=":"&bbox=")+r},setParams:function(t,e){return i(this.wmsParams,t),e||this.redraw(),this}});function Fn(t,e){return new jn(t,e)}Rn.WMS=jn,Hn.wms=Fn;var Un=Vi.extend({options:{padding:.1},initialize:function(t){p(this,t),r(this),this._layers=this._layers||{}},onAdd:function(){this._container||(this._initContainer(),be(this._container,"leaflet-zoom-animated")),this.getPane().appendChild(this._container),this._update(),this.on("update",this._updatePaths,this)},onRemove:function(){this.off("update",this._updatePaths,this),this._destroyContainer()},getEvents:function(){var t={viewreset:this._reset,zoom:this._onZoom,moveend:this._update,zoomend:this._onZoomEnd};return this._zoomAnimated&&(t.zoomanim=this._onAnimZoom),t},_onAnimZoom:function(t){this._updateTransform(t.center,t.zoom)},_onZoom:function(){this._updateTransform(this._map.getCenter(),this._map.getZoom())},_updateTransform:function(t,e){var i=this._map.getZoomScale(e,this._zoom),n=this._map.getSize().multiplyBy(.5+this.options.padding),o=this._map.project(this._center,e),s=n.multiplyBy(-i).add(o).subtract(this._map._getNewPixelOrigin(t,e));Zt.any3d?Te(this._container,s,i):Se(this._container,s)},_reset:function(){for(var t in this._update(),this._updateTransform(this._center,this._zoom),this._layers)this._layers[t]._reset()},_onZoomEnd:function(){for(var t in this._layers)this._layers[t]._project()},_updatePaths:function(){for(var t in this._layers)this._layers[t]._update()},_update:function(){var t=this.options.padding,e=this._map.getSize(),i=this._map.containerPointToLayerPoint(e.multiplyBy(-t)).round();this._bounds=new B(i,i.add(e.multiplyBy(1+2*t)).round()),this._center=this._map.getCenter(),this._zoom=this._map.getZoom()}}),Wn=Un.extend({options:{tolerance:0},getEvents:function(){var t=Un.prototype.getEvents.call(this);return t.viewprereset=this._onViewPreReset,t},_onViewPreReset:function(){this._postponeUpdatePaths=!0},onAdd:function(){Un.prototype.onAdd.call(this),this._draw()},_initContainer:function(){var t=this._container=document.createElement("canvas");Ne(t,"mousemove",this._onMouseMove,this),Ne(t,"click dblclick mousedown mouseup contextmenu",this._onClick,this),Ne(t,"mouseout",this._handleMouseOut,this),t._leaflet_disable_events=!0,this._ctx=t.getContext("2d")},_destroyContainer:function(){T(this._redrawRequest),delete this._ctx,me(this._container),Re(this._container),delete this._container},_updatePaths:function(){if(!this._postponeUpdatePaths){for(var t in this._redrawBounds=null,this._layers)this._layers[t]._update();this._redraw()}},_update:function(){if(!this._map._animatingZoom||!this._bounds){Un.prototype._update.call(this);var t=this._bounds,e=this._container,i=t.getSize(),n=Zt.retina?2:1;Se(e,t.min),e.width=n*i.x,e.height=n*i.y,e.style.width=i.x+"px",e.style.height=i.y+"px",Zt.retina&&this._ctx.scale(2,2),this._ctx.translate(-t.min.x,-t.min.y),this.fire("update")}},_reset:function(){Un.prototype._reset.call(this),this._postponeUpdatePaths&&(this._postponeUpdatePaths=!1,this._updatePaths())},_initPath:function(t){this._updateDashArray(t),this._layers[r(t)]=t;var e=t._order={layer:t,prev:this._drawLast,next:null};this._drawLast&&(this._drawLast.next=e),this._drawLast=e,this._drawFirst=this._drawFirst||this._drawLast},_addPath:function(t){this._requestRedraw(t)},_removePath:function(t){var e=t._order,i=e.next,n=e.prev;i?i.prev=n:this._drawLast=n,n?n.next=i:this._drawFirst=i,delete t._order,delete this._layers[r(t)],this._requestRedraw(t)},_updatePath:function(t){this._extendRedrawBounds(t),t._project(),t._update(),this._requestRedraw(t)},_updateStyle:function(t){this._updateDashArray(t),this._requestRedraw(t)},_updateDashArray:function(t){if("string"==typeof t.options.dashArray){var e,i,n=t.options.dashArray.split(/[, ]+/),o=[];for(i=0;i<n.length;i++){if(e=Number(n[i]),isNaN(e))return;o.push(e)}t.options._dashArray=o}else t.options._dashArray=t.options.dashArray},_requestRedraw:function(t){this._map&&(this._extendRedrawBounds(t),this._redrawRequest=this._redrawRequest||P(this._redraw,this))},_extendRedrawBounds:function(t){if(t._pxBounds){var e=(t.options.weight||0)+1;this._redrawBounds=this._redrawBounds||new B,this._redrawBounds.extend(t._pxBounds.min.subtract([e,e])),this._redrawBounds.extend(t._pxBounds.max.add([e,e]))}},_redraw:function(){this._redrawRequest=null,this._redrawBounds&&(this._redrawBounds.min._floor(),this._redrawBounds.max._ceil()),this._clear(),this._draw(),this._redrawBounds=null},_clear:function(){var t=this._redrawBounds;if(t){var e=t.getSize();this._ctx.clearRect(t.min.x,t.min.y,e.x,e.y)}else this._ctx.save(),this._ctx.setTransform(1,0,0,1,0,0),this._ctx.clearRect(0,0,this._container.width,this._container.height),this._ctx.restore()},_draw:function(){var t,e=this._redrawBounds;if(this._ctx.save(),e){var i=e.getSize();this._ctx.beginPath(),this._ctx.rect(e.min.x,e.min.y,i.x,i.y),this._ctx.clip()}this._drawing=!0;for(var n=this._drawFirst;n;n=n.next)t=n.layer,(!e||t._pxBounds&&t._pxBounds.intersects(e))&&t._updatePath();this._drawing=!1,this._ctx.restore()},_updatePoly:function(t,e){if(this._drawing){var i,n,o,s,r=t._parts,a=r.length,l=this._ctx;if(a){for(l.beginPath(),i=0;i<a;i++){for(n=0,o=r[i].length;n<o;n++)l[n?"lineTo":"moveTo"]((s=r[i][n]).x,s.y);e&&l.closePath()}this._fillStroke(l,t)}}},_updateCircle:function(t){if(this._drawing&&!t._empty()){var e=t._point,i=this._ctx,n=Math.max(Math.round(t._radius),1),o=(Math.max(Math.round(t._radiusY),1)||n)/n;1!==o&&(i.save(),i.scale(1,o)),i.beginPath(),i.arc(e.x,e.y/o,n,0,2*Math.PI,!1),1!==o&&i.restore(),this._fillStroke(i,t)}},_fillStroke:function(t,e){var i=e.options;i.fill&&(t.globalAlpha=i.fillOpacity,t.fillStyle=i.fillColor||i.color,t.fill(i.fillRule||"evenodd")),i.stroke&&0!==i.weight&&(t.setLineDash&&t.setLineDash(e.options&&e.options._dashArray||[]),t.globalAlpha=i.opacity,t.lineWidth=i.weight,t.strokeStyle=i.color,t.lineCap=i.lineCap,t.lineJoin=i.lineJoin,t.stroke())},_onClick:function(t){for(var e,i,n=this._map.mouseEventToLayerPoint(t),o=this._drawFirst;o;o=o.next)(e=o.layer).options.interactive&&e._containsPoint(n)&&("click"!==t.type&&"preclick"!==t.type||!this._map._draggableMoved(e))&&(i=e);this._fireEvent(!!i&&[i],t)},_onMouseMove:function(t){if(this._map&&!this._map.dragging.moving()&&!this._map._animatingZoom){var e=this._map.mouseEventToLayerPoint(t);this._handleMouseHover(t,e)}},_handleMouseOut:function(t){var e=this._hoveredLayer;e&&(xe(this._container,"leaflet-interactive"),this._fireEvent([e],t,"mouseout"),this._hoveredLayer=null,this._mouseHoverThrottled=!1)},_handleMouseHover:function(t,e){if(!this._mouseHoverThrottled){for(var i,n,s=this._drawFirst;s;s=s.next)(i=s.layer).options.interactive&&i._containsPoint(e)&&(n=i);n!==this._hoveredLayer&&(this._handleMouseOut(t),n&&(be(this._container,"leaflet-interactive"),this._fireEvent([n],t,"mouseover"),this._hoveredLayer=n)),this._fireEvent(!!this._hoveredLayer&&[this._hoveredLayer],t),this._mouseHoverThrottled=!0,setTimeout(o(function(){this._mouseHoverThrottled=!1},this),32)}},_fireEvent:function(t,e,i){this._map._fireDOMEvent(e,i||e.type,t)},_bringToFront:function(t){var e=t._order;if(e){var i=e.next,n=e.prev;i&&(i.prev=n,n?n.next=i:i&&(this._drawFirst=i),e.prev=this._drawLast,this._drawLast.next=e,e.next=null,this._drawLast=e,this._requestRedraw(t))}},_bringToBack:function(t){var e=t._order;if(e){var i=e.next,n=e.prev;n&&(n.next=i,i?i.prev=n:n&&(this._drawLast=n),e.prev=null,e.next=this._drawFirst,this._drawFirst.prev=e,this._drawFirst=e,this._requestRedraw(t))}}});function Vn(t){return Zt.canvas?new Wn(t):null}var Gn=function(){try{return document.namespaces.add("lvml","urn:schemas-microsoft-com:vml"),function(t){return document.createElement("<lvml:"+t+' class="lvml">')}}catch(t){}return function(t){return document.createElement("<"+t+' xmlns="urn:schemas-microsoft.com:vml" class="lvml">')}}(),qn={_initContainer:function(){this._container=_e("div","leaflet-vml-container")},_update:function(){this._map._animatingZoom||(Un.prototype._update.call(this),this.fire("update"))},_initPath:function(t){var e=t._container=Gn("shape");be(e,"leaflet-vml-shape "+(this.options.className||"")),e.coordsize="1 1",t._path=Gn("path"),e.appendChild(t._path),this._updateStyle(t),this._layers[r(t)]=t},_addPath:function(t){var e=t._container;this._container.appendChild(e),t.options.interactive&&t.addInteractiveTarget(e)},_removePath:function(t){var e=t._container;me(e),t.removeInteractiveTarget(e),delete this._layers[r(t)]},_updateStyle:function(t){var e=t._stroke,i=t._fill,n=t.options,o=t._container;o.stroked=!!n.stroke,o.filled=!!n.fill,n.stroke?(e||(e=t._stroke=Gn("stroke")),o.appendChild(e),e.weight=n.weight+"px",e.color=n.color,e.opacity=n.opacity,e.dashStyle=n.dashArray?g(n.dashArray)?n.dashArray.join(" "):n.dashArray.replace(/( *, *)/g," "):"",e.endcap=n.lineCap.replace("butt","flat"),e.joinstyle=n.lineJoin):e&&(o.removeChild(e),t._stroke=null),n.fill?(i||(i=t._fill=Gn("fill")),o.appendChild(i),i.color=n.fillColor||n.color,i.opacity=n.fillOpacity):i&&(o.removeChild(i),t._fill=null)},_updateCircle:function(t){var e=t._point.round(),i=Math.round(t._radius),n=Math.round(t._radiusY||i);this._setPath(t,t._empty()?"M0 0":"AL "+e.x+","+e.y+" "+i+","+n+" 0,23592600")},_setPath:function(t,e){t._path.v=e},_bringToFront:function(t){ge(t._container)},_bringToBack:function(t){ve(t._container)}},Kn=Zt.vml?Gn:J,Jn=Un.extend({_initContainer:function(){this._container=Kn("svg"),this._container.setAttribute("pointer-events","none"),this._rootGroup=Kn("g"),this._container.appendChild(this._rootGroup)},_destroyContainer:function(){me(this._container),Re(this._container),delete this._container,delete this._rootGroup,delete this._svgSize},_update:function(){if(!this._map._animatingZoom||!this._bounds){Un.prototype._update.call(this);var t=this._bounds,e=t.getSize(),i=this._container;this._svgSize&&this._svgSize.equals(e)||(this._svgSize=e,i.setAttribute("width",e.x),i.setAttribute("height",e.y)),Se(i,t.min),i.setAttribute("viewBox",[t.min.x,t.min.y,e.x,e.y].join(" ")),this.fire("update")}},_initPath:function(t){var e=t._path=Kn("path");t.options.className&&be(e,t.options.className),t.options.interactive&&be(e,"leaflet-interactive"),this._updateStyle(t),this._layers[r(t)]=t},_addPath:function(t){this._rootGroup||this._initContainer(),this._rootGroup.appendChild(t._path),t.addInteractiveTarget(t._path)},_removePath:function(t){me(t._path),t.removeInteractiveTarget(t._path),delete this._layers[r(t)]},_updatePath:function(t){t._project(),t._update()},_updateStyle:function(t){var e=t._path,i=t.options;e&&(i.stroke?(e.setAttribute("stroke",i.color),e.setAttribute("stroke-opacity",i.opacity),e.setAttribute("stroke-width",i.weight),e.setAttribute("stroke-linecap",i.lineCap),e.setAttribute("stroke-linejoin",i.lineJoin),i.dashArray?e.setAttribute("stroke-dasharray",i.dashArray):e.removeAttribute("stroke-dasharray"),i.dashOffset?e.setAttribute("stroke-dashoffset",i.dashOffset):e.removeAttribute("stroke-dashoffset")):e.setAttribute("stroke","none"),i.fill?(e.setAttribute("fill",i.fillColor||i.color),e.setAttribute("fill-opacity",i.fillOpacity),e.setAttribute("fill-rule",i.fillRule||"evenodd")):e.setAttribute("fill","none"))},_updatePoly:function(t,e){this._setPath(t,Y(t._parts,e))},_updateCircle:function(t){var e=t._point,i=Math.max(Math.round(t._radius),1),n="a"+i+","+(Math.max(Math.round(t._radiusY),1)||i)+" 0 1,0 ",o=t._empty()?"M0 0":"M"+(e.x-i)+","+e.y+n+2*i+",0 "+n+2*-i+",0 ";this._setPath(t,o)},_setPath:function(t,e){t._path.setAttribute("d",e)},_bringToFront:function(t){ge(t._path)},_bringToBack:function(t){ve(t._path)}});function Yn(t){return Zt.svg||Zt.vml?new Jn(t):null}Zt.vml&&Jn.include(qn),ni.include({getRenderer:function(t){var e=t.options.renderer||this._getPaneRenderer(t.options.pane)||this.options.renderer||this._renderer;return e||(e=this._renderer=this._createRenderer()),this.hasLayer(e)||this.addLayer(e),e},_getPaneRenderer:function(t){if("overlayPane"===t||void 0===t)return!1;var e=this._paneRenderers[t];return void 0===e&&(e=this._createRenderer({pane:t}),this._paneRenderers[t]=e),e},_createRenderer:function(t){return this.options.preferCanvas&&Vn(t)||Yn(t)}});var Xn=dn.extend({initialize:function(t,e){dn.prototype.initialize.call(this,this._boundsToLatLngs(t),e)},setBounds:function(t){return this.setLatLngs(this._boundsToLatLngs(t))},_boundsToLatLngs:function(t){return[(t=D(t)).getSouthWest(),t.getNorthWest(),t.getNorthEast(),t.getSouthEast()]}});function Qn(t,e){return new Xn(t,e)}Jn.create=Kn,Jn.pointsToPath=Y,pn.geometryToLayer=_n,pn.coordsToLatLng=fn,pn.coordsToLatLngs=gn,pn.latLngToCoords=vn,pn.latLngsToCoords=yn,pn.getFeature=bn,pn.asFeature=xn,ni.mergeOptions({boxZoom:!0});var to=fi.extend({initialize:function(t){this._map=t,this._container=t._container,this._pane=t._panes.overlayPane,this._resetStateTimeout=0,t.on("unload",this._destroy,this)},addHooks:function(){Ne(this._container,"mousedown",this._onMouseDown,this)},removeHooks:function(){Re(this._container,"mousedown",this._onMouseDown,this)},moved:function(){return this._moved},_destroy:function(){me(this._pane),delete this._pane},_resetState:function(){this._resetStateTimeout=0,this._moved=!1},_clearDeferredResetState:function(){0!==this._resetStateTimeout&&(clearTimeout(this._resetStateTimeout),this._resetStateTimeout=0)},_onMouseDown:function(t){if(!t.shiftKey||1!==t.which&&1!==t.button)return!1;this._clearDeferredResetState(),this._resetState(),oe(),ze(),this._startPoint=this._map.mouseEventToContainerPoint(t),Ne(document,{contextmenu:Ke,mousemove:this._onMouseMove,mouseup:this._onMouseUp,keydown:this._onKeyDown},this)},_onMouseMove:function(t){this._moved||(this._moved=!0,this._box=_e("div","leaflet-zoom-box",this._container),be(this._container,"leaflet-crosshair"),this._map.fire("boxzoomstart")),this._point=this._map.mouseEventToContainerPoint(t);var e=new B(this._point,this._startPoint),i=e.getSize();Se(this._box,e.min),this._box.style.width=i.x+"px",this._box.style.height=i.y+"px"},_finish:function(){this._moved&&(me(this._box),xe(this._container,"leaflet-crosshair")),se(),Ee(),Re(document,{contextmenu:Ke,mousemove:this._onMouseMove,mouseup:this._onMouseUp,keydown:this._onKeyDown},this)},_onMouseUp:function(t){if((1===t.which||1===t.button)&&(this._finish(),this._moved)){this._clearDeferredResetState(),this._resetStateTimeout=setTimeout(o(this._resetState,this),0);var e=new N(this._map.containerPointToLatLng(this._startPoint),this._map.containerPointToLatLng(this._point));this._map.fitBounds(e).fire("boxzoomend",{boxZoomBounds:e})}},_onKeyDown:function(t){27===t.keyCode&&(this._finish(),this._clearDeferredResetState(),this._resetState())}});ni.addInitHook("addHandler","boxZoom",to),ni.mergeOptions({doubleClickZoom:!0});var eo=fi.extend({addHooks:function(){this._map.on("dblclick",this._onDoubleClick,this)},removeHooks:function(){this._map.off("dblclick",this._onDoubleClick,this)},_onDoubleClick:function(t){var e=this._map,i=e.getZoom(),n=e.options.zoomDelta,o=t.originalEvent.shiftKey?i-n:i+n;"center"===e.options.doubleClickZoom?e.setZoom(o):e.setZoomAround(t.containerPoint,o)}});ni.addInitHook("addHandler","doubleClickZoom",eo),ni.mergeOptions({dragging:!0,inertia:!0,inertiaDeceleration:3400,inertiaMaxSpeed:1/0,easeLinearity:.2,worldCopyJump:!1,maxBoundsViscosity:0});var io=fi.extend({addHooks:function(){if(!this._draggable){var t=this._map;this._draggable=new yi(t._mapPane,t._container),this._draggable.on({dragstart:this._onDragStart,drag:this._onDrag,dragend:this._onDragEnd},this),this._draggable.on("predrag",this._onPreDragLimit,this),t.options.worldCopyJump&&(this._draggable.on("predrag",this._onPreDragWrap,this),t.on("zoomend",this._onZoomEnd,this),t.whenReady(this._onZoomEnd,this))}be(this._map._container,"leaflet-grab leaflet-touch-drag"),this._draggable.enable(),this._positions=[],this._times=[]},removeHooks:function(){xe(this._map._container,"leaflet-grab"),xe(this._map._container,"leaflet-touch-drag"),this._draggable.disable()},moved:function(){return this._draggable&&this._draggable._moved},moving:function(){return this._draggable&&this._draggable._moving},_onDragStart:function(){var t=this._map;if(t._stop(),this._map.options.maxBounds&&this._map.options.maxBoundsViscosity){var e=D(this._map.options.maxBounds);this._offsetLimit=Z(this._map.latLngToContainerPoint(e.getNorthWest()).multiplyBy(-1),this._map.latLngToContainerPoint(e.getSouthEast()).multiplyBy(-1).add(this._map.getSize())),this._viscosity=Math.min(1,Math.max(0,this._map.options.maxBoundsViscosity))}else this._offsetLimit=null;t.fire("movestart").fire("dragstart"),t.options.inertia&&(this._positions=[],this._times=[])},_onDrag:function(t){if(this._map.options.inertia){var e=this._lastTime=+new Date,i=this._lastPos=this._draggable._absPos||this._draggable._newPos;this._positions.push(i),this._times.push(e),this._prunePositions(e)}this._map.fire("move",t).fire("drag",t)},_prunePositions:function(t){for(;this._positions.length>1&&t-this._times[0]>50;)this._positions.shift(),this._times.shift()},_onZoomEnd:function(){var t=this._map.getSize().divideBy(2),e=this._map.latLngToLayerPoint([0,0]);this._initialWorldOffset=e.subtract(t).x,this._worldWidth=this._map.getPixelWorldBounds().getSize().x},_viscousLimit:function(t,e){return t-(t-e)*this._viscosity},_onPreDragLimit:function(){if(this._viscosity&&this._offsetLimit){var t=this._draggable._newPos.subtract(this._draggable._startPos),e=this._offsetLimit;t.x<e.min.x&&(t.x=this._viscousLimit(t.x,e.min.x)),t.y<e.min.y&&(t.y=this._viscousLimit(t.y,e.min.y)),t.x>e.max.x&&(t.x=this._viscousLimit(t.x,e.max.x)),t.y>e.max.y&&(t.y=this._viscousLimit(t.y,e.max.y)),this._draggable._newPos=this._draggable._startPos.add(t)}},_onPreDragWrap:function(){var t=this._worldWidth,e=Math.round(t/2),i=this._initialWorldOffset,n=this._draggable._newPos.x,o=(n-e+i)%t+e-i,s=(n+e+i)%t-e-i,r=Math.abs(o+i)<Math.abs(s+i)?o:s;this._draggable._absPos=this._draggable._newPos.clone(),this._draggable._newPos.x=r},_onDragEnd:function(t){var e=this._map,i=e.options,n=!i.inertia||t.noInertia||this._times.length<2;if(e.fire("dragend",t),n)e.fire("moveend");else{this._prunePositions(+new Date);var o=this._lastPos.subtract(this._positions[0]),s=i.easeLinearity,r=o.multiplyBy(s/((this._lastTime-this._times[0])/1e3)),a=r.distanceTo([0,0]),l=Math.min(i.inertiaMaxSpeed,a),h=r.multiplyBy(l/a),c=l/(i.inertiaDeceleration*s),d=h.multiplyBy(-c/2).round();d.x||d.y?(d=e._limitOffset(d,e.options.maxBounds),P(function(){e.panBy(d,{duration:c,easeLinearity:s,noMoveStart:!0,animate:!0})})):e.fire("moveend")}}});ni.addInitHook("addHandler","dragging",io),ni.mergeOptions({keyboard:!0,keyboardPanDelta:80});var no=fi.extend({keyCodes:{left:[37],right:[39],down:[40],up:[38],zoomIn:[187,107,61,171],zoomOut:[189,109,54,173]},initialize:function(t){this._map=t,this._setPanDelta(t.options.keyboardPanDelta),this._setZoomDelta(t.options.zoomDelta)},addHooks:function(){var t=this._map._container;t.tabIndex<=0&&(t.tabIndex="0"),Ne(t,{focus:this._onFocus,blur:this._onBlur,mousedown:this._onMouseDown},this),this._map.on({focus:this._addHooks,blur:this._removeHooks},this)},removeHooks:function(){this._removeHooks(),Re(this._map._container,{focus:this._onFocus,blur:this._onBlur,mousedown:this._onMouseDown},this),this._map.off({focus:this._addHooks,blur:this._removeHooks},this)},_onMouseDown:function(){if(!this._focused){var t=document.body,e=document.documentElement,i=t.scrollTop||e.scrollTop,n=t.scrollLeft||e.scrollLeft;this._map._container.focus(),window.scrollTo(n,i)}},_onFocus:function(){this._focused=!0,this._map.fire("focus")},_onBlur:function(){this._focused=!1,this._map.fire("blur")},_setPanDelta:function(t){var e,i,n=this._panKeys={},o=this.keyCodes;for(e=0,i=o.left.length;e<i;e++)n[o.left[e]]=[-1*t,0];for(e=0,i=o.right.length;e<i;e++)n[o.right[e]]=[t,0];for(e=0,i=o.down.length;e<i;e++)n[o.down[e]]=[0,t];for(e=0,i=o.up.length;e<i;e++)n[o.up[e]]=[0,-1*t]},_setZoomDelta:function(t){var e,i,n=this._zoomKeys={},o=this.keyCodes;for(e=0,i=o.zoomIn.length;e<i;e++)n[o.zoomIn[e]]=t;for(e=0,i=o.zoomOut.length;e<i;e++)n[o.zoomOut[e]]=-t},_addHooks:function(){Ne(document,"keydown",this._onKeyDown,this)},_removeHooks:function(){Re(document,"keydown",this._onKeyDown,this)},_onKeyDown:function(t){if(!(t.altKey||t.ctrlKey||t.metaKey)){var e,i=t.keyCode,n=this._map;if(i in this._panKeys){if(!n._panAnim||!n._panAnim._inProgress)if(e=this._panKeys[i],t.shiftKey&&(e=O(e).multiplyBy(3)),n.options.maxBounds&&(e=n._limitOffset(O(e),n.options.maxBounds)),n.options.worldCopyJump){var o=n.wrapLatLng(n.unproject(n.project(n.getCenter()).add(e)));n.panTo(o)}else n.panBy(e)}else if(i in this._zoomKeys)n.setZoom(n.getZoom()+(t.shiftKey?3:1)*this._zoomKeys[i]);else{if(27!==i||!n._popup||!n._popup.options.closeOnEscapeKey)return;n.closePopup()}Ke(t)}}});ni.addInitHook("addHandler","keyboard",no),ni.mergeOptions({scrollWheelZoom:!0,wheelDebounceTime:40,wheelPxPerZoomLevel:60});var oo=fi.extend({addHooks:function(){Ne(this._map._container,"wheel",this._onWheelScroll,this),this._delta=0},removeHooks:function(){Re(this._map._container,"wheel",this._onWheelScroll,this)},_onWheelScroll:function(t){var e=Qe(t),i=this._map.options.wheelDebounceTime;this._delta+=e,this._lastMousePos=this._map.mouseEventToContainerPoint(t),this._startTime||(this._startTime=+new Date);var n=Math.max(i-(+new Date-this._startTime),0);clearTimeout(this._timer),this._timer=setTimeout(o(this._performZoom,this),n),Ke(t)},_performZoom:function(){var t=this._map,e=t.getZoom(),i=this._map.options.zoomSnap||0;t._stop();var n=4*Math.log(2/(1+Math.exp(-Math.abs(this._delta/(4*this._map.options.wheelPxPerZoomLevel)))))/Math.LN2,o=i?Math.ceil(n/i)*i:n,s=t._limitZoom(e+(this._delta>0?o:-o))-e;this._delta=0,this._startTime=null,s&&("center"===t.options.scrollWheelZoom?t.setZoom(e+s):t.setZoomAround(this._lastMousePos,e+s))}});ni.addInitHook("addHandler","scrollWheelZoom",oo);var so=600;ni.mergeOptions({tapHold:Zt.touchNative&&Zt.safari&&Zt.mobile,tapTolerance:15});var ro=fi.extend({addHooks:function(){Ne(this._map._container,"touchstart",this._onDown,this)},removeHooks:function(){Re(this._map._container,"touchstart",this._onDown,this)},_onDown:function(t){if(clearTimeout(this._holdTimeout),1===t.touches.length){var e=t.touches[0];this._startPos=this._newPos=new $(e.clientX,e.clientY),this._holdTimeout=setTimeout(o(function(){this._cancel(),this._isTapValid()&&(Ne(document,"touchend",qe),Ne(document,"touchend touchcancel",this._cancelClickPrevent),this._simulateEvent("contextmenu",e))},this),so),Ne(document,"touchend touchcancel contextmenu",this._cancel,this),Ne(document,"touchmove",this._onMove,this)}},_cancelClickPrevent:function t(){Re(document,"touchend",qe),Re(document,"touchend touchcancel",t)},_cancel:function(){clearTimeout(this._holdTimeout),Re(document,"touchend touchcancel contextmenu",this._cancel,this),Re(document,"touchmove",this._onMove,this)},_onMove:function(t){var e=t.touches[0];this._newPos=new $(e.clientX,e.clientY)},_isTapValid:function(){return this._newPos.distanceTo(this._startPos)<=this._map.options.tapTolerance},_simulateEvent:function(t,e){var i=new MouseEvent(t,{bubbles:!0,cancelable:!0,view:window,screenX:e.screenX,screenY:e.screenY,clientX:e.clientX,clientY:e.clientY});i._simulated=!0,e.target.dispatchEvent(i)}});ni.addInitHook("addHandler","tapHold",ro),ni.mergeOptions({touchZoom:Zt.touch,bounceAtZoomLimits:!0});var ao=fi.extend({addHooks:function(){be(this._map._container,"leaflet-touch-zoom"),Ne(this._map._container,"touchstart",this._onTouchStart,this)},removeHooks:function(){xe(this._map._container,"leaflet-touch-zoom"),Re(this._map._container,"touchstart",this._onTouchStart,this)},_onTouchStart:function(t){var e=this._map;if(t.touches&&2===t.touches.length&&!e._animatingZoom&&!this._zooming){var i=e.mouseEventToContainerPoint(t.touches[0]),n=e.mouseEventToContainerPoint(t.touches[1]);this._centerPoint=e.getSize()._divideBy(2),this._startLatLng=e.containerPointToLatLng(this._centerPoint),"center"!==e.options.touchZoom&&(this._pinchStartLatLng=e.containerPointToLatLng(i.add(n)._divideBy(2))),this._startDist=i.distanceTo(n),this._startZoom=e.getZoom(),this._moved=!1,this._zooming=!0,e._stop(),Ne(document,"touchmove",this._onTouchMove,this),Ne(document,"touchend touchcancel",this._onTouchEnd,this),qe(t)}},_onTouchMove:function(t){if(t.touches&&2===t.touches.length&&this._zooming){var e=this._map,i=e.mouseEventToContainerPoint(t.touches[0]),n=e.mouseEventToContainerPoint(t.touches[1]),s=i.distanceTo(n)/this._startDist;if(this._zoom=e.getScaleZoom(s,this._startZoom),!e.options.bounceAtZoomLimits&&(this._zoom<e.getMinZoom()&&s<1||this._zoom>e.getMaxZoom()&&s>1)&&(this._zoom=e._limitZoom(this._zoom)),"center"===e.options.touchZoom){if(this._center=this._startLatLng,1===s)return}else{var r=i._add(n)._divideBy(2)._subtract(this._centerPoint);if(1===s&&0===r.x&&0===r.y)return;this._center=e.unproject(e.project(this._pinchStartLatLng,this._zoom).subtract(r),this._zoom)}this._moved||(e._moveStart(!0,!1),this._moved=!0),T(this._animRequest);var a=o(e._move,e,this._center,this._zoom,{pinch:!0,round:!1},void 0);this._animRequest=P(a,this,!0),qe(t)}},_onTouchEnd:function(){this._moved&&this._zooming?(this._zooming=!1,T(this._animRequest),Re(document,"touchmove",this._onTouchMove,this),Re(document,"touchend touchcancel",this._onTouchEnd,this),this._map.options.zoomAnimation?this._map._animateZoom(this._center,this._map._limitZoom(this._zoom),!0,this._map.options.zoomSnap):this._map._resetView(this._center,this._map._limitZoom(this._zoom))):this._zooming=!1}});ni.addInitHook("addHandler","touchZoom",ao),ni.BoxZoom=to,ni.DoubleClickZoom=eo,ni.Drag=io,ni.Keyboard=no,ni.ScrollWheelZoom=oo,ni.TapHold=ro,ni.TouchZoom=ao,t.Bounds=B,t.Browser=Zt,t.CRS=j,t.Canvas=Wn,t.Circle=an,t.CircleMarker=sn,t.Class=M,t.Control=si,t.DivIcon=Bn,t.DivOverlay=zn,t.DomEvent=ei,t.DomUtil=Ze,t.Draggable=yi,t.Evented=E,t.FeatureGroup=Ki,t.GeoJSON=pn,t.GridLayer=Nn,t.Handler=fi,t.Icon=Yi,t.ImageOverlay=Ln,t.LatLng=R,t.LatLngBounds=N,t.Layer=Vi,t.LayerGroup=Gi,t.LineUtil=Di,t.Map=ni,t.Marker=en,t.Mixin=gi,t.Path=on,t.Point=$,t.PolyUtil=ki,t.Polygon=dn,t.Polyline=hn,t.Popup=En,t.PosAnimation=ii,t.Projection=ji,t.Rectangle=Xn,t.Renderer=Un,t.SVG=Jn,t.SVGOverlay=Mn,t.TileLayer=Rn,t.Tooltip=In,t.Transformation=V,t.Util=S,t.VideoOverlay=Tn,t.bind=o,t.bounds=Z,t.canvas=Vn,t.circle=ln,t.circleMarker=rn,t.control=ri,t.divIcon=Zn,t.extend=i,t.featureGroup=Ji,t.geoJSON=Cn,t.geoJson=kn,t.gridLayer=Dn,t.icon=Xi,t.imageOverlay=Pn,t.latLng=H,t.latLngBounds=D,t.layerGroup=qi,t.map=oi,t.marker=nn,t.point=O,t.polygon=un,t.polyline=cn,t.popup=$n,t.rectangle=Qn,t.setOptions=p,t.stamp=r,t.svg=Yn,t.svgOverlay=An,t.tileLayer=Hn,t.tooltip=On,t.transformation=G,t.version=e,t.videoOverlay=Sn;var lo=window.L;t.noConflict=function(){return window.L=lo,this},window.L=t}(se.exports)),se.exports),ae=ne(re),le=t({__proto__:null,default:ae},[re]),he='/* required styles */\r\n\r\n.leaflet-pane,\r\n.leaflet-tile,\r\n.leaflet-marker-icon,\r\n.leaflet-marker-shadow,\r\n.leaflet-tile-container,\r\n.leaflet-pane > svg,\r\n.leaflet-pane > canvas,\r\n.leaflet-zoom-box,\r\n.leaflet-image-layer,\r\n.leaflet-layer {\r\n\tposition: absolute;\r\n\tleft: 0;\r\n\ttop: 0;\r\n\t}\r\n.leaflet-container {\r\n\toverflow: hidden;\r\n\t}\r\n.leaflet-tile,\r\n.leaflet-marker-icon,\r\n.leaflet-marker-shadow {\r\n\t-webkit-user-select: none;\r\n\t   -moz-user-select: none;\r\n\t        user-select: none;\r\n\t  -webkit-user-drag: none;\r\n\t}\r\n/* Prevents IE11 from highlighting tiles in blue */\r\n.leaflet-tile::selection {\r\n\tbackground: transparent;\r\n}\r\n/* Safari renders non-retina tile on retina better with this, but Chrome is worse */\r\n.leaflet-safari .leaflet-tile {\r\n\timage-rendering: -webkit-optimize-contrast;\r\n\t}\r\n/* hack that prevents hw layers "stretching" when loading new tiles */\r\n.leaflet-safari .leaflet-tile-container {\r\n\twidth: 1600px;\r\n\theight: 1600px;\r\n\t-webkit-transform-origin: 0 0;\r\n\t}\r\n.leaflet-marker-icon,\r\n.leaflet-marker-shadow {\r\n\tdisplay: block;\r\n\t}\r\n/* .leaflet-container svg: reset svg max-width decleration shipped in Joomla! (joomla.org) 3.x */\r\n/* .leaflet-container img: map is broken in FF if you have max-width: 100% on tiles */\r\n.leaflet-container .leaflet-overlay-pane svg {\r\n\tmax-width: none !important;\r\n\tmax-height: none !important;\r\n\t}\r\n.leaflet-container .leaflet-marker-pane img,\r\n.leaflet-container .leaflet-shadow-pane img,\r\n.leaflet-container .leaflet-tile-pane img,\r\n.leaflet-container img.leaflet-image-layer,\r\n.leaflet-container .leaflet-tile {\r\n\tmax-width: none !important;\r\n\tmax-height: none !important;\r\n\twidth: auto;\r\n\tpadding: 0;\r\n\t}\r\n\r\n.leaflet-container img.leaflet-tile {\r\n\t/* See: https://bugs.chromium.org/p/chromium/issues/detail?id=600120 */\r\n\tmix-blend-mode: plus-lighter;\r\n}\r\n\r\n.leaflet-container.leaflet-touch-zoom {\r\n\t-ms-touch-action: pan-x pan-y;\r\n\ttouch-action: pan-x pan-y;\r\n\t}\r\n.leaflet-container.leaflet-touch-drag {\r\n\t-ms-touch-action: pinch-zoom;\r\n\t/* Fallback for FF which doesn\'t support pinch-zoom */\r\n\ttouch-action: none;\r\n\ttouch-action: pinch-zoom;\r\n}\r\n.leaflet-container.leaflet-touch-drag.leaflet-touch-zoom {\r\n\t-ms-touch-action: none;\r\n\ttouch-action: none;\r\n}\r\n.leaflet-container {\r\n\t-webkit-tap-highlight-color: transparent;\r\n}\r\n.leaflet-container a {\r\n\t-webkit-tap-highlight-color: rgba(51, 181, 229, 0.4);\r\n}\r\n.leaflet-tile {\r\n\tfilter: inherit;\r\n\tvisibility: hidden;\r\n\t}\r\n.leaflet-tile-loaded {\r\n\tvisibility: inherit;\r\n\t}\r\n.leaflet-zoom-box {\r\n\twidth: 0;\r\n\theight: 0;\r\n\t-moz-box-sizing: border-box;\r\n\t     box-sizing: border-box;\r\n\tz-index: 800;\r\n\t}\r\n/* workaround for https://bugzilla.mozilla.org/show_bug.cgi?id=888319 */\r\n.leaflet-overlay-pane svg {\r\n\t-moz-user-select: none;\r\n\t}\r\n\r\n.leaflet-pane         { z-index: 400; }\r\n\r\n.leaflet-tile-pane    { z-index: 200; }\r\n.leaflet-overlay-pane { z-index: 400; }\r\n.leaflet-shadow-pane  { z-index: 500; }\r\n.leaflet-marker-pane  { z-index: 600; }\r\n.leaflet-tooltip-pane   { z-index: 650; }\r\n.leaflet-popup-pane   { z-index: 700; }\r\n\r\n.leaflet-map-pane canvas { z-index: 100; }\r\n.leaflet-map-pane svg    { z-index: 200; }\r\n\r\n.leaflet-vml-shape {\r\n\twidth: 1px;\r\n\theight: 1px;\r\n\t}\r\n.lvml {\r\n\tbehavior: url(#default#VML);\r\n\tdisplay: inline-block;\r\n\tposition: absolute;\r\n\t}\r\n\r\n\r\n/* control positioning */\r\n\r\n.leaflet-control {\r\n\tposition: relative;\r\n\tz-index: 800;\r\n\tpointer-events: visiblePainted; /* IE 9-10 doesn\'t have auto */\r\n\tpointer-events: auto;\r\n\t}\r\n.leaflet-top,\r\n.leaflet-bottom {\r\n\tposition: absolute;\r\n\tz-index: 1000;\r\n\tpointer-events: none;\r\n\t}\r\n.leaflet-top {\r\n\ttop: 0;\r\n\t}\r\n.leaflet-right {\r\n\tright: 0;\r\n\t}\r\n.leaflet-bottom {\r\n\tbottom: 0;\r\n\t}\r\n.leaflet-left {\r\n\tleft: 0;\r\n\t}\r\n.leaflet-control {\r\n\tfloat: left;\r\n\tclear: both;\r\n\t}\r\n.leaflet-right .leaflet-control {\r\n\tfloat: right;\r\n\t}\r\n.leaflet-top .leaflet-control {\r\n\tmargin-top: 10px;\r\n\t}\r\n.leaflet-bottom .leaflet-control {\r\n\tmargin-bottom: 10px;\r\n\t}\r\n.leaflet-left .leaflet-control {\r\n\tmargin-left: 10px;\r\n\t}\r\n.leaflet-right .leaflet-control {\r\n\tmargin-right: 10px;\r\n\t}\r\n\r\n\r\n/* zoom and fade animations */\r\n\r\n.leaflet-fade-anim .leaflet-popup {\r\n\topacity: 0;\r\n\t-webkit-transition: opacity 0.2s linear;\r\n\t   -moz-transition: opacity 0.2s linear;\r\n\t        transition: opacity 0.2s linear;\r\n\t}\r\n.leaflet-fade-anim .leaflet-map-pane .leaflet-popup {\r\n\topacity: 1;\r\n\t}\r\n.leaflet-zoom-animated {\r\n\t-webkit-transform-origin: 0 0;\r\n\t    -ms-transform-origin: 0 0;\r\n\t        transform-origin: 0 0;\r\n\t}\r\nsvg.leaflet-zoom-animated {\r\n\twill-change: transform;\r\n}\r\n\r\n.leaflet-zoom-anim .leaflet-zoom-animated {\r\n\t-webkit-transition: -webkit-transform 0.25s cubic-bezier(0,0,0.25,1);\r\n\t   -moz-transition:    -moz-transform 0.25s cubic-bezier(0,0,0.25,1);\r\n\t        transition:         transform 0.25s cubic-bezier(0,0,0.25,1);\r\n\t}\r\n.leaflet-zoom-anim .leaflet-tile,\r\n.leaflet-pan-anim .leaflet-tile {\r\n\t-webkit-transition: none;\r\n\t   -moz-transition: none;\r\n\t        transition: none;\r\n\t}\r\n\r\n.leaflet-zoom-anim .leaflet-zoom-hide {\r\n\tvisibility: hidden;\r\n\t}\r\n\r\n\r\n/* cursors */\r\n\r\n.leaflet-interactive {\r\n\tcursor: pointer;\r\n\t}\r\n.leaflet-grab {\r\n\tcursor: -webkit-grab;\r\n\tcursor:    -moz-grab;\r\n\tcursor:         grab;\r\n\t}\r\n.leaflet-crosshair,\r\n.leaflet-crosshair .leaflet-interactive {\r\n\tcursor: crosshair;\r\n\t}\r\n.leaflet-popup-pane,\r\n.leaflet-control {\r\n\tcursor: auto;\r\n\t}\r\n.leaflet-dragging .leaflet-grab,\r\n.leaflet-dragging .leaflet-grab .leaflet-interactive,\r\n.leaflet-dragging .leaflet-marker-draggable {\r\n\tcursor: move;\r\n\tcursor: -webkit-grabbing;\r\n\tcursor:    -moz-grabbing;\r\n\tcursor:         grabbing;\r\n\t}\r\n\r\n/* marker & overlays interactivity */\r\n.leaflet-marker-icon,\r\n.leaflet-marker-shadow,\r\n.leaflet-image-layer,\r\n.leaflet-pane > svg path,\r\n.leaflet-tile-container {\r\n\tpointer-events: none;\r\n\t}\r\n\r\n.leaflet-marker-icon.leaflet-interactive,\r\n.leaflet-image-layer.leaflet-interactive,\r\n.leaflet-pane > svg path.leaflet-interactive,\r\nsvg.leaflet-image-layer.leaflet-interactive path {\r\n\tpointer-events: visiblePainted; /* IE 9-10 doesn\'t have auto */\r\n\tpointer-events: auto;\r\n\t}\r\n\r\n/* visual tweaks */\r\n\r\n.leaflet-container {\r\n\tbackground: #ddd;\r\n\toutline-offset: 1px;\r\n\t}\r\n.leaflet-container a {\r\n\tcolor: #0078A8;\r\n\t}\r\n.leaflet-zoom-box {\r\n\tborder: 2px dotted #38f;\r\n\tbackground: rgba(255,255,255,0.5);\r\n\t}\r\n\r\n\r\n/* general typography */\r\n.leaflet-container {\r\n\tfont-family: "Helvetica Neue", Arial, Helvetica, sans-serif;\r\n\tfont-size: 12px;\r\n\tfont-size: 0.75rem;\r\n\tline-height: 1.5;\r\n\t}\r\n\r\n\r\n/* general toolbar styles */\r\n\r\n.leaflet-bar {\r\n\tbox-shadow: 0 1px 5px rgba(0,0,0,0.65);\r\n\tborder-radius: 4px;\r\n\t}\r\n.leaflet-bar a {\r\n\tbackground-color: #fff;\r\n\tborder-bottom: 1px solid #ccc;\r\n\twidth: 26px;\r\n\theight: 26px;\r\n\tline-height: 26px;\r\n\tdisplay: block;\r\n\ttext-align: center;\r\n\ttext-decoration: none;\r\n\tcolor: black;\r\n\t}\r\n.leaflet-bar a,\r\n.leaflet-control-layers-toggle {\r\n\tbackground-position: 50% 50%;\r\n\tbackground-repeat: no-repeat;\r\n\tdisplay: block;\r\n\t}\r\n.leaflet-bar a:hover,\r\n.leaflet-bar a:focus {\r\n\tbackground-color: #f4f4f4;\r\n\t}\r\n.leaflet-bar a:first-child {\r\n\tborder-top-left-radius: 4px;\r\n\tborder-top-right-radius: 4px;\r\n\t}\r\n.leaflet-bar a:last-child {\r\n\tborder-bottom-left-radius: 4px;\r\n\tborder-bottom-right-radius: 4px;\r\n\tborder-bottom: none;\r\n\t}\r\n.leaflet-bar a.leaflet-disabled {\r\n\tcursor: default;\r\n\tbackground-color: #f4f4f4;\r\n\tcolor: #bbb;\r\n\t}\r\n\r\n.leaflet-touch .leaflet-bar a {\r\n\twidth: 30px;\r\n\theight: 30px;\r\n\tline-height: 30px;\r\n\t}\r\n.leaflet-touch .leaflet-bar a:first-child {\r\n\tborder-top-left-radius: 2px;\r\n\tborder-top-right-radius: 2px;\r\n\t}\r\n.leaflet-touch .leaflet-bar a:last-child {\r\n\tborder-bottom-left-radius: 2px;\r\n\tborder-bottom-right-radius: 2px;\r\n\t}\r\n\r\n/* zoom control */\r\n\r\n.leaflet-control-zoom-in,\r\n.leaflet-control-zoom-out {\r\n\tfont: bold 18px \'Lucida Console\', Monaco, monospace;\r\n\ttext-indent: 1px;\r\n\t}\r\n\r\n.leaflet-touch .leaflet-control-zoom-in, .leaflet-touch .leaflet-control-zoom-out  {\r\n\tfont-size: 22px;\r\n\t}\r\n\r\n\r\n/* layers control */\r\n\r\n.leaflet-control-layers {\r\n\tbox-shadow: 0 1px 5px rgba(0,0,0,0.4);\r\n\tbackground: #fff;\r\n\tborder-radius: 5px;\r\n\t}\r\n.leaflet-control-layers-toggle {\r\n\tbackground-image: url(images/layers.png);\r\n\twidth: 36px;\r\n\theight: 36px;\r\n\t}\r\n.leaflet-retina .leaflet-control-layers-toggle {\r\n\tbackground-image: url(images/layers-2x.png);\r\n\tbackground-size: 26px 26px;\r\n\t}\r\n.leaflet-touch .leaflet-control-layers-toggle {\r\n\twidth: 44px;\r\n\theight: 44px;\r\n\t}\r\n.leaflet-control-layers .leaflet-control-layers-list,\r\n.leaflet-control-layers-expanded .leaflet-control-layers-toggle {\r\n\tdisplay: none;\r\n\t}\r\n.leaflet-control-layers-expanded .leaflet-control-layers-list {\r\n\tdisplay: block;\r\n\tposition: relative;\r\n\t}\r\n.leaflet-control-layers-expanded {\r\n\tpadding: 6px 10px 6px 6px;\r\n\tcolor: #333;\r\n\tbackground: #fff;\r\n\t}\r\n.leaflet-control-layers-scrollbar {\r\n\toverflow-y: scroll;\r\n\toverflow-x: hidden;\r\n\tpadding-right: 5px;\r\n\t}\r\n.leaflet-control-layers-selector {\r\n\tmargin-top: 2px;\r\n\tposition: relative;\r\n\ttop: 1px;\r\n\t}\r\n.leaflet-control-layers label {\r\n\tdisplay: block;\r\n\tfont-size: 13px;\r\n\tfont-size: 1.08333em;\r\n\t}\r\n.leaflet-control-layers-separator {\r\n\theight: 0;\r\n\tborder-top: 1px solid #ddd;\r\n\tmargin: 5px -10px 5px -6px;\r\n\t}\r\n\r\n/* Default icon URLs */\r\n.leaflet-default-icon-path { /* used only in path-guessing heuristic, see L.Icon.Default */\r\n\tbackground-image: url(images/marker-icon.png);\r\n\t}\r\n\r\n\r\n/* attribution and scale controls */\r\n\r\n.leaflet-container .leaflet-control-attribution {\r\n\tbackground: #fff;\r\n\tbackground: rgba(255, 255, 255, 0.8);\r\n\tmargin: 0;\r\n\t}\r\n.leaflet-control-attribution,\r\n.leaflet-control-scale-line {\r\n\tpadding: 0 5px;\r\n\tcolor: #333;\r\n\tline-height: 1.4;\r\n\t}\r\n.leaflet-control-attribution a {\r\n\ttext-decoration: none;\r\n\t}\r\n.leaflet-control-attribution a:hover,\r\n.leaflet-control-attribution a:focus {\r\n\ttext-decoration: underline;\r\n\t}\r\n.leaflet-attribution-flag {\r\n\tdisplay: inline !important;\r\n\tvertical-align: baseline !important;\r\n\twidth: 1em;\r\n\theight: 0.6669em;\r\n\t}\r\n.leaflet-left .leaflet-control-scale {\r\n\tmargin-left: 5px;\r\n\t}\r\n.leaflet-bottom .leaflet-control-scale {\r\n\tmargin-bottom: 5px;\r\n\t}\r\n.leaflet-control-scale-line {\r\n\tborder: 2px solid #777;\r\n\tborder-top: none;\r\n\tline-height: 1.1;\r\n\tpadding: 2px 5px 1px;\r\n\twhite-space: nowrap;\r\n\t-moz-box-sizing: border-box;\r\n\t     box-sizing: border-box;\r\n\tbackground: rgba(255, 255, 255, 0.8);\r\n\ttext-shadow: 1px 1px #fff;\r\n\t}\r\n.leaflet-control-scale-line:not(:first-child) {\r\n\tborder-top: 2px solid #777;\r\n\tborder-bottom: none;\r\n\tmargin-top: -2px;\r\n\t}\r\n.leaflet-control-scale-line:not(:first-child):not(:last-child) {\r\n\tborder-bottom: 2px solid #777;\r\n\t}\r\n\r\n.leaflet-touch .leaflet-control-attribution,\r\n.leaflet-touch .leaflet-control-layers,\r\n.leaflet-touch .leaflet-bar {\r\n\tbox-shadow: none;\r\n\t}\r\n.leaflet-touch .leaflet-control-layers,\r\n.leaflet-touch .leaflet-bar {\r\n\tborder: 2px solid rgba(0,0,0,0.2);\r\n\tbackground-clip: padding-box;\r\n\t}\r\n\r\n\r\n/* popup */\r\n\r\n.leaflet-popup {\r\n\tposition: absolute;\r\n\ttext-align: center;\r\n\tmargin-bottom: 20px;\r\n\t}\r\n.leaflet-popup-content-wrapper {\r\n\tpadding: 1px;\r\n\ttext-align: left;\r\n\tborder-radius: 12px;\r\n\t}\r\n.leaflet-popup-content {\r\n\tmargin: 13px 24px 13px 20px;\r\n\tline-height: 1.3;\r\n\tfont-size: 13px;\r\n\tfont-size: 1.08333em;\r\n\tmin-height: 1px;\r\n\t}\r\n.leaflet-popup-content p {\r\n\tmargin: 17px 0;\r\n\tmargin: 1.3em 0;\r\n\t}\r\n.leaflet-popup-tip-container {\r\n\twidth: 40px;\r\n\theight: 20px;\r\n\tposition: absolute;\r\n\tleft: 50%;\r\n\tmargin-top: -1px;\r\n\tmargin-left: -20px;\r\n\toverflow: hidden;\r\n\tpointer-events: none;\r\n\t}\r\n.leaflet-popup-tip {\r\n\twidth: 17px;\r\n\theight: 17px;\r\n\tpadding: 1px;\r\n\r\n\tmargin: -10px auto 0;\r\n\tpointer-events: auto;\r\n\r\n\t-webkit-transform: rotate(45deg);\r\n\t   -moz-transform: rotate(45deg);\r\n\t    -ms-transform: rotate(45deg);\r\n\t        transform: rotate(45deg);\r\n\t}\r\n.leaflet-popup-content-wrapper,\r\n.leaflet-popup-tip {\r\n\tbackground: white;\r\n\tcolor: #333;\r\n\tbox-shadow: 0 3px 14px rgba(0,0,0,0.4);\r\n\t}\r\n.leaflet-container a.leaflet-popup-close-button {\r\n\tposition: absolute;\r\n\ttop: 0;\r\n\tright: 0;\r\n\tborder: none;\r\n\ttext-align: center;\r\n\twidth: 24px;\r\n\theight: 24px;\r\n\tfont: 16px/24px Tahoma, Verdana, sans-serif;\r\n\tcolor: #757575;\r\n\ttext-decoration: none;\r\n\tbackground: transparent;\r\n\t}\r\n.leaflet-container a.leaflet-popup-close-button:hover,\r\n.leaflet-container a.leaflet-popup-close-button:focus {\r\n\tcolor: #585858;\r\n\t}\r\n.leaflet-popup-scrolled {\r\n\toverflow: auto;\r\n\t}\r\n\r\n.leaflet-oldie .leaflet-popup-content-wrapper {\r\n\t-ms-zoom: 1;\r\n\t}\r\n.leaflet-oldie .leaflet-popup-tip {\r\n\twidth: 24px;\r\n\tmargin: 0 auto;\r\n\r\n\t-ms-filter: "progid:DXImageTransform.Microsoft.Matrix(M11=0.70710678, M12=0.70710678, M21=-0.70710678, M22=0.70710678)";\r\n\tfilter: progid:DXImageTransform.Microsoft.Matrix(M11=0.70710678, M12=0.70710678, M21=-0.70710678, M22=0.70710678);\r\n\t}\r\n\r\n.leaflet-oldie .leaflet-control-zoom,\r\n.leaflet-oldie .leaflet-control-layers,\r\n.leaflet-oldie .leaflet-popup-content-wrapper,\r\n.leaflet-oldie .leaflet-popup-tip {\r\n\tborder: 1px solid #999;\r\n\t}\r\n\r\n\r\n/* div icon */\r\n\r\n.leaflet-div-icon {\r\n\tbackground: #fff;\r\n\tborder: 1px solid #666;\r\n\t}\r\n\r\n\r\n/* Tooltip */\r\n/* Base styles for the element that has a tooltip */\r\n.leaflet-tooltip {\r\n\tposition: absolute;\r\n\tpadding: 6px;\r\n\tbackground-color: #fff;\r\n\tborder: 1px solid #fff;\r\n\tborder-radius: 3px;\r\n\tcolor: #222;\r\n\twhite-space: nowrap;\r\n\t-webkit-user-select: none;\r\n\t-moz-user-select: none;\r\n\t-ms-user-select: none;\r\n\tuser-select: none;\r\n\tpointer-events: none;\r\n\tbox-shadow: 0 1px 3px rgba(0,0,0,0.4);\r\n\t}\r\n.leaflet-tooltip.leaflet-interactive {\r\n\tcursor: pointer;\r\n\tpointer-events: auto;\r\n\t}\r\n.leaflet-tooltip-top:before,\r\n.leaflet-tooltip-bottom:before,\r\n.leaflet-tooltip-left:before,\r\n.leaflet-tooltip-right:before {\r\n\tposition: absolute;\r\n\tpointer-events: none;\r\n\tborder: 6px solid transparent;\r\n\tbackground: transparent;\r\n\tcontent: "";\r\n\t}\r\n\r\n/* Directions */\r\n\r\n.leaflet-tooltip-bottom {\r\n\tmargin-top: 6px;\r\n}\r\n.leaflet-tooltip-top {\r\n\tmargin-top: -6px;\r\n}\r\n.leaflet-tooltip-bottom:before,\r\n.leaflet-tooltip-top:before {\r\n\tleft: 50%;\r\n\tmargin-left: -6px;\r\n\t}\r\n.leaflet-tooltip-top:before {\r\n\tbottom: 0;\r\n\tmargin-bottom: -12px;\r\n\tborder-top-color: #fff;\r\n\t}\r\n.leaflet-tooltip-bottom:before {\r\n\ttop: 0;\r\n\tmargin-top: -12px;\r\n\tmargin-left: -6px;\r\n\tborder-bottom-color: #fff;\r\n\t}\r\n.leaflet-tooltip-left {\r\n\tmargin-left: -6px;\r\n}\r\n.leaflet-tooltip-right {\r\n\tmargin-left: 6px;\r\n}\r\n.leaflet-tooltip-left:before,\r\n.leaflet-tooltip-right:before {\r\n\ttop: 50%;\r\n\tmargin-top: -6px;\r\n\t}\r\n.leaflet-tooltip-left:before {\r\n\tright: 0;\r\n\tmargin-right: -12px;\r\n\tborder-left-color: #fff;\r\n\t}\r\n.leaflet-tooltip-right:before {\r\n\tleft: 0;\r\n\tmargin-left: -12px;\r\n\tborder-right-color: #fff;\r\n\t}\r\n\r\n/* Printing */\r\n\r\n@media print {\r\n\t/* Prevent printers from removing background-images of controls. */\r\n\t.leaflet-control {\r\n\t\t-webkit-print-color-adjust: exact;\r\n\t\tprint-color-adjust: exact;\r\n\t\t}\r\n\t}\r\n';const ce="1.9.4",de="/static/images/leaflet/leaflet.css",ue="/static/images/leaflet/images/",pe=`https://unpkg.com/leaflet@${ce}/dist/leaflet.css`,_e=`https://unpkg.com/leaflet@${ce}/dist/leaflet.js`,me=`https://cdn.jsdelivr.net/npm/leaflet@${ce}/dist/leaflet.css`,fe=`https://cdn.jsdelivr.net/npm/leaflet@${ce}/dist/leaflet.js`,ge="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=",ve="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=";let ye=null,be=!1,xe=null,we=null,Ce=!1,ke=!1;async function Le(){return xe||(we||(we=async function(){const t=ee(),e=[];try{console.log(`ABC Emergency Map: Trying HA local CSS from ${de}${t?" (Cast mode)":""}`);const i=await fetch(de);if(i.ok)return ke=!0,console.log("ABC Emergency Map: Using HA's local Leaflet CSS"),await i.text();e.push(`HA local: HTTP ${i.status}`)}catch(t){e.push(`HA local: ${t}`),console.log("ABC Emergency Map: HA local CSS not available, trying CDN...")}return console.log("ABC Emergency Map: Using bundled Leaflet CSS"),he}().then(t=>(xe=t,t)).catch(t=>{throw we=null,t})),we)}const Pe=new WeakSet,Te=new WeakMap;function Se(t,e,i=!1){const n=document.querySelector(`link[href="${de}"]`)||document.querySelector(`link[href="${pe}"]`)||document.querySelector(`link[href="${me}"]`);if(n){if(Pe.has(n)||n.sheet)return Promise.resolve();const t=Te.get(n);if(t)return t}const o=document.createElement("link");o.rel="stylesheet",o.href=t,i||(o.crossOrigin="anonymous"),i||ee()||!e||(o.integrity=e);const s=new Promise((e,i)=>{o.onload=()=>{Pe.add(o),e()},o.onerror=()=>{o.remove(),i(new Error(`Failed to load Leaflet CSS from ${t}`))},document.head.appendChild(o)});return Te.set(o,s),s}async function Me(){const t=[];try{return await Se(de,"",!0),ke=!0,void console.log("ABC Emergency Map: Loaded HA's local Leaflet CSS")}catch(e){t.push(`HA local: ${e}`),console.log("ABC Emergency Map: HA local CSS link failed, trying CDN...")}try{return function(){if(document.head.querySelector("style[data-leaflet-css-bundled]"))return;const t=document.createElement("style");t.setAttribute("data-leaflet-css-bundled","true"),t.textContent=he,document.head.appendChild(t)}(),void console.log("ABC Emergency Map: Using bundled Leaflet CSS")}catch(e){t.push(`Bundled: ${e}`)}try{return await Se(pe,ge),void console.log("ABC Emergency Map: Loaded primary CDN CSS")}catch(e){t.push(`Primary CDN: ${e}`),console.warn("ABC Emergency Map: Primary CDN CSS failed, trying fallback...")}try{return await Se(me,ge),Ce=!0,void console.log("ABC Emergency Map: Loaded fallback CDN CSS")}catch(e){t.push(`Fallback CDN: ${e}`)}throw new Error(`Failed to load Leaflet CSS from all sources: ${t.join("; ")}`)}function Ae(t,e){return new Promise((i,n)=>{if("undefined"!=typeof window&&"L"in window)return void i();const o=document.createElement("script");o.src=t,o.crossOrigin="anonymous",o.async=!0,!ee()&&e&&(o.integrity=e),o.onload=()=>i(),o.onerror=()=>{o.remove(),n(new Error(`Failed to load Leaflet JS from ${t}`))},document.head.appendChild(o)})}function ze(){if("undefined"==typeof window)return!1;if(!("L"in window))return!1;const t=window.L;return"string"==typeof t?.version}async function Ee(){if(!customElements.get("ha-map"))return console.log("ABC Emergency Map: ha-map not registered, skipping HA Leaflet trigger"),!1;console.log("ABC Emergency Map: Triggering HA Leaflet load via ha-map element...");const t=document.createElement("div");t.style.cssText="position:absolute;width:1px;height:1px;overflow:hidden;opacity:0;pointer-events:none;";const e=document.createElement("ha-map");e.zoom=1,t.appendChild(e),document.body.appendChild(t);try{await(i=5e3,new Promise((t,e)=>{const n=Date.now(),o=()=>{ze()?t():Date.now()-n>i?e(new Error("Timeout waiting for window.L")):setTimeout(o,100)};o()}));const t=window.L.version;return console.log(`ABC Emergency Map: HA Leaflet ${t} loaded successfully via ha-map trigger`),!0}catch{return console.log("ABC Emergency Map: HA Leaflet trigger timed out, falling back to CDN"),!1}finally{t.remove()}var i}let $e=!1,Ie=!1;async function Oe(){if(ze()){const t=window.L.version;return void console.log(`ABC Emergency Map: Using existing Leaflet ${t} from window.L`)}if(await Ee())return void($e=!0);try{return function(){const t=ae??le;if("string"!=typeof t.version)throw new Error("Bundled Leaflet did not expose a version");window.L=t}(),void(Ie=!0)}catch(t){console.warn(`ABC Emergency Map: Bundled Leaflet unavailable, trying CDN... (${t})`)}const t=[];try{return await Ae(_e,ve),void console.log("ABC Emergency Map: Loaded Leaflet JS from primary CDN")}catch(e){t.push(`Primary CDN: ${e}`),console.warn("ABC Emergency Map: Primary JS CDN failed, trying fallback...")}try{return await Ae(fe,ve),Ce=!0,void console.log("ABC Emergency Map: Loaded Leaflet JS from fallback CDN")}catch(e){t.push(`Fallback CDN: ${e}`)}throw new Error(`Failed to load Leaflet JS from all sources: ${t.join("; ")}`)}async function Be(){if(ye)return ye;if(be&&"undefined"!=typeof L)return L;const t=ee();return t&&console.log("ABC Emergency Map: Loading Leaflet in Cast environment"),ye=(async()=>{try{if(await Me(),await Oe(),"undefined"==typeof L)throw new Error("Leaflet script loaded but L global is undefined. This may indicate a script parsing error.");"undefined"!=typeof L&&L.Icon?.Default?.prototype&&(L.Icon.Default.imagePath=ue,console.log(`ABC Emergency Map: Set marker image path to ${ue}`)),be=!0;const t=[];return $e&&t.push("HA bundled JS"),Ie&&t.push("card bundled JS"),ke&&t.push("HA local CSS"),Ce&&t.push("fallback CDN"),console.log(`ABC Emergency Map: Leaflet ${L.version} ready`+(t.length>0?` (${t.join(", ")})`:" (CDN)")),L}catch(e){if(ye=null,t&&e instanceof Error){const t=new Error(`[Cast Environment] ${e.message}. Cast devices may have restricted network access. Consider using the built-in Home Assistant map card for Cast dashboards.`);throw t.cause=e,t}throw e}})(),ye}const Ze={osm:{name:"OpenStreetMap",requiresApiKey:!1,light:{url:"https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',maxZoom:19,subdomains:["a","b","c"]}},cartodb:{name:"CartoDB",requiresApiKey:!1,light:{url:"https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png",attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',maxZoom:20,subdomains:["a","b","c","d"]},dark:{url:"https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png",attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',maxZoom:20,subdomains:["a","b","c","d"]}},mapbox:{name:"Mapbox",requiresApiKey:!0,light:{url:"https://api.mapbox.com/styles/v1/mapbox/streets-v12/tiles/{z}/{x}/{y}?access_token={accessToken}",attribution:'&copy; <a href="https://www.mapbox.com/about/maps/">Mapbox</a> &copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',maxZoom:22},dark:{url:"https://api.mapbox.com/styles/v1/mapbox/dark-v11/tiles/{z}/{x}/{y}?access_token={accessToken}",attribution:'&copy; <a href="https://www.mapbox.com/about/maps/">Mapbox</a> &copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',maxZoom:22}}};function Ne(t,e){const i=t.tile_provider??"osm";if("custom"===i)return function(t){if(!t.tile_url)return console.warn("ABC Emergency Map: Custom tile provider requires tile_url. Falling back to OSM."),Ze.osm.light;let e=t.tile_url;t.api_key&&e.includes("{accessToken}")&&(e=e.replace("{accessToken}",t.api_key));return{url:e,attribution:t.tile_attribution??"Custom tiles",maxZoom:19}}(t);const n=Ze[i];if(!n)return console.warn(`ABC Emergency Map: Unknown tile provider "${i}", falling back to OSM`),Ze.osm.light;if(n.requiresApiKey&&!t.api_key)return console.warn(`ABC Emergency Map: ${n.name} requires an API key. Falling back to OSM.`),Ze.osm.light;const o=e&&n.dark?n.dark:n.light;return t.api_key&&o.url.includes("{accessToken}")?{...o,url:o.url.replace("{accessToken}",t.api_key)}:o}class De{constructor(){this._generation=0}start(t,e){if(this._connection===t)return;this.stop();const i=++this._generation;this._connection=t,t.subscribeEvents(n=>{i===this._generation&&this._connection===t&&e(n)},"state_changed").then(e=>{i!==this._generation||this._connection!==t?e():this._unsubscribe=e}).catch(()=>{i===this._generation&&this._connection===t&&(this._connection=void 0)})}stop(){this._generation+=1,this._connection=void 0;const t=this._unsubscribe;this._unsubscribe=void 0,t&&t()}}function Re(t){return t.startsWith("zone.")}function He(t,e){const i=e.attributes,n=i.latitude,o=i.longitude;return"number"!=typeof n||"number"!=typeof o||isNaN(n)||isNaN(o)?null:{entityId:t,name:i.friendly_name||t.replace("zone.",""),latitude:n,longitude:o,radius:"number"==typeof i.radius?i.radius:100,passive:!0===i.passive,icon:i.icon}}function je(t){const e=document.createElement("div");e.className="zone-popup";const i=document.createElement("strong");i.textContent=t.name,e.appendChild(i),e.appendChild(document.createElement("br"));const n=document.createElement("small");if(n.textContent=t.entityId,e.appendChild(n),e.appendChild(document.createElement("br")),e.appendChild(document.createTextNode(`Radius: ${t.radius}m`)),t.passive){e.appendChild(document.createElement("br"));const t=document.createElement("em");t.textContent="Passive zone",e.appendChild(t)}return e}class Fe{constructor(t,e){this._circles=new Map,this._map=t,this._config=e}updateConfig(t){this._config=t}updateZones(t){if(!1===this._config.show_zones)return void this.clear();const e=new Set(t.map(t=>t.entityId));for(const[t,i]of this._circles)e.has(t)||(i.remove(),this._circles.delete(t));for(const e of t)this._updateOrCreateCircle(e)}_updateOrCreateCircle(t){const e=[t.latitude,t.longitude],i=this._circles.get(t.entityId),n=this._config.zone_color??"#4285f4",o={color:n,fillColor:n,fillOpacity:this._config.zone_opacity??.2,weight:2,opacity:this._config.zone_border_opacity??.5,dashArray:t.passive?"5, 5":void 0};if(i)i.setLatLng(e),i.setRadius(t.radius),i.setStyle(o),i.setPopupContent(je(t));else{const i=L.circle(e,{radius:t.radius,...o}).bindPopup(je(t)).bindTooltip(t.name,{permanent:!1,direction:"center"}).addTo(this._map);this._circles.set(t.entityId,i)}}getZonePositions(){const t=[];for(const e of this._circles.values()){const i=e.getLatLng();t.push([i.lat,i.lng])}return t}get zoneCount(){return this._circles.size}clear(){for(const t of this._circles.values())t.remove();this._circles.clear()}destroy(){this.clear()}}function Ue(t){return JSON.stringify([t.auto_fit??Ct,t.fit_padding??null,t.fit_max_zoom??17,t.default_zoom??null])}class We{constructor(t,e){this._hasUserInteracted=!1,this._initialFitDone=!1,this._programmaticFit=!1,this._fitToken=0,this._lastKnownPositions=[],this._map=t,this._config=e,this._setupUserInteractionTracking()}updateConfig(t){const e=Ue(this._config)!==Ue(t);this._config=t,e&&(this._lastRequestedBounds=void 0)}addFitControl(){this._fitControl||(this._fitControl=function(t){const e=L.Control.extend({options:{position:"topleft"},onAdd(){const e=L.DomUtil.create("div","leaflet-bar leaflet-control fit-control"),i=L.DomUtil.create("a","fit-control-button",e);return i.href="#",i.title="Fit to all entities",i.setAttribute("role","button"),i.setAttribute("aria-label","Fit map to show all entities"),i.innerHTML='<ha-icon icon="mdi:fit-to-screen" style="--mdc-icon-size: 18px;"></ha-icon>',L.DomEvent.disableClickPropagation(e),L.DomEvent.on(i,"click",e=>{L.DomEvent.preventDefault(e),t()}),e}});return new e}(()=>{this.fitToPositionsAndBounds(this._lastKnownPositions,this._lastKnownPolygonBounds,!0)}),this._fitControl.addTo(this._map))}removeFitControl(){this._fitControl&&(this._fitControl.remove(),this._fitControl=void 0)}fitToPositions(t,e=!1){this.fitToPositionsAndBounds(t,void 0,e)}fitToPositionsAndBounds(t,e,i=!1){this._lastKnownPositions=t,this._lastKnownPolygonBounds=e||void 0;if(!(this._config.auto_fit??Ct)&&!i&&this._initialFitDone)return;if(this._hasUserInteracted&&!i&&this._initialFitDone)return;const n=t.length>=1,o=e?.isValid();if(!n&&!o)return;const s=this._getExtentKey(t,e);(i||s!==this._lastRequestedBounds)&&(this._lastRequestedBounds=s,this._debounceTimer&&window.clearTimeout(this._debounceTimer),this._debounceTimer=window.setTimeout(()=>{this._debounceTimer=void 0,!i&&this._hasUserInteracted&&this._initialFitDone||(this._performFitWithPolygons(t,e),this._initialFitDone=!0)},i?0:300))}_getExtentKey(t,e){const i=t.map(([t])=>t),n=t.map(([,t])=>t);if(e?.isValid()){const t=e.getSouthWest(),o=e.getNorthEast();i.push(t.lat,o.lat),n.push(t.lng,o.lng)}return[Math.min(...i),Math.min(...n),Math.max(...i),Math.max(...n)].join(",")}_performFitWithPolygons(t,e){const i=function(t){return void 0===t?[50,50]:"number"==typeof t?[t,t]:t}(this._config.fit_padding),n=this._config.fit_max_zoom??17;let o;o=e?.isValid()?L.latLngBounds(e.getSouthWest(),e.getNorthEast()):L.latLngBounds([]);for(const[e,i]of t)o.extend([e,i]);if(!o.isValid())return;const s=o.getNorthEast().distanceTo(o.getSouthWest())<1;this._programmaticFit=!0;const r=++this._fitToken,a=()=>{r===this._fitToken&&(this._programmaticFit=!1)};this._map.once("moveend",a),void 0!==this._programmaticFitTimer&&window.clearTimeout(this._programmaticFitTimer),this._programmaticFitTimer=window.setTimeout(()=>{this._programmaticFitTimer=void 0,a()},1e3);const l=this._config.default_zoom;if((this._config.auto_fit??Ct)||void 0===l)if(s){const t=o.getCenter(),e=Math.min(this._config.default_zoom??10,n);this._map.setView(t,e,{animate:!0})}else{this._map.fitBounds(o,{padding:i,maxZoom:n,animate:!0})}else this._map.setView(o.getCenter(),l,{animate:!0})}_setupUserInteractionTracking(){this._map.on("dragstart",()=>{this._hasUserInteracted=!0}),this._map.on("zoomstart",()=>{this._programmaticFit||(this._hasUserInteracted=!0)})}resetUserInteraction(){this._hasUserInteracted=!1}destroy(){this._debounceTimer&&(window.clearTimeout(this._debounceTimer),this._debounceTimer=void 0),void 0!==this._programmaticFitTimer&&(window.clearTimeout(this._programmaticFitTimer),this._programmaticFitTimer=void 0),this._programmaticFit=!1,this.removeFitControl()}}function Ve(t){if(!Array.isArray(t))return[];const e=[];for(const i of t){if(!i||"object"!=typeof i)continue;const t=i,n=t.a??t.attributes,o=n?.latitude,s=n?.longitude,r="number"==typeof t.lu?new Date(1e3*t.lu):new Date(t.last_changed??t.last_updated??"");"number"==typeof o&&Number.isFinite(o)&&"number"==typeof s&&Number.isFinite(s)&&o>=-90&&o<=90&&s>=-180&&s<=180&&Number.isFinite(r.getTime())&&e.push({timestamp:r,latitude:o,longitude:s})}return e.sort((t,e)=>t.timestamp.getTime()-e.timestamp.getTime())}async function Ge(t,e,i){const n=new Date,o=new Date(n.getTime()-60*i*60*1e3),s=new Map;try{const i=await t.callWS({type:"history/history_during_period",start_time:o.toISOString(),end_time:n.toISOString(),entity_ids:e,minimal_response:!1,significant_changes_only:!1});for(const t of e)s.set(t,Ve(i?.[t]))}catch(t){console.warn(`Failed to fetch history for ${e.join(", ")}:`,t)}return s}function qe(t,e){if(0===t.length)return[];const i=[];let n=[t[0]];for(let o=1;o<t.length;o++){(t[o].timestamp.getTime()-t[o-1].timestamp.getTime())/6e4>e?(n.length>1&&i.push(n),n=[t[o]]):n.push(t[o])}return n.length>1&&i.push(n),i}function Ke(t,e,i){const n=i.getTime()-e.getTime();if(0===n)return 1;return.8-.6*((i.getTime()-t.getTime())/n)}function Je(t,e,i,n,o){if(e.length<2)return[];const s=[],r=new Date,a=new Date(r.getTime()-60*o*60*1e3),l=Math.max(1,Math.floor(e.length/10));for(let o=0;o<e.length-1;o+=l){const h=Math.min(o+l+1,e.length),c=e.slice(o,h);if(c.length<2)continue;const d=Ke(c[Math.floor(c.length/2)].timestamp,a,r),u=c.map(t=>[t.latitude,t.longitude]),p=L.polyline(u,{color:i,weight:n,opacity:d,lineCap:"round",lineJoin:"round"}).addTo(t);s.push(p)}return s}class Ye{constructor(t,e){this._polylines=new Map,this._lastFetch=0,this._cachedHistory=new Map,this._generation=0,this._pendingEntityIds=[],this._map=t,this._config=e}updateConfig(t){this._config=t}async updateTrails(t,e){this._pendingHass=t,this._pendingEntityIds=e;if(!(this._config.show_history??false))return void this.clear();const i=[...new Set((this._config.history_entities??e).filter(t=>Ot(Bt(t))))],n=this._config.hours_to_show??24,o=`${n}|${[...i].sort().join(",")}`,s=Date.now();if(o===this._signature){if(void 0===this._fetchedAt)return;if(s-this._fetchedAt<6e4)return}if(s-this._lastFetch<5e3)return o!==this._signature&&(this._generation++,this._signature=void 0,this._fetchedAt=void 0),void(void 0===this._fetchTimeout&&(this._fetchTimeout=window.setTimeout(()=>{this._fetchTimeout=void 0,this._pendingHass&&this.updateTrails(this._pendingHass,this._pendingEntityIds)},5e3)));this._lastFetch=s,this._fetchTimeout&&(window.clearTimeout(this._fetchTimeout),this._fetchTimeout=void 0);const r=++this._generation;this._signature=o,this._fetchedAt=void 0;const a=this._config.history_line_weight??3,l=new Set(i);for(const t of[...this._polylines.keys(),...this._cachedHistory.keys()])l.has(t)||this._removeTrail(t);for(let e=0;e<i.length;e+=10){const o=i.slice(e,e+10),s=await Ge(t,o,n);if(r!==this._generation)return;for(const t of o){const e=Bt(t),i=yt[e]||"#888888",o=s.get(t)??[];if(o.length<2){this._removeTrail(t);continue}this._removeTrail(t),this._cachedHistory.set(t,{entityId:t,color:i,points:o});const r=qe(o,30),l=[];for(const t of r){const e=Je(this._map,t,i,a,n);l.push(...e)}this._polylines.set(t,l)}}r===this._generation&&(this._fetchedAt=Date.now())}_removeTrail(t){const e=this._polylines.get(t);if(e){for(const t of e)t.remove();this._polylines.delete(t)}this._cachedHistory.delete(t)}getTrailPositions(){const t=[];for(const e of this._cachedHistory.values())for(const i of e.points)t.push([i.latitude,i.longitude]);return t}get trailCount(){return this._polylines.size}clear(){this._generation++,this._signature=void 0,this._fetchedAt=void 0,this._fetchTimeout&&(window.clearTimeout(this._fetchTimeout),this._fetchTimeout=void 0);for(const t of[...this._polylines.keys()])this._removeTrail(t);this._polylines.clear(),this._cachedHistory.clear()}destroy(){this._pendingHass=void 0,this._pendingEntityIds=[],this.clear()}}function Xe(t,e){const i=e.attributes,n=i.latitude,o=i.longitude;if("number"!=typeof n||"number"!=typeof o||isNaN(n)||isNaN(o))return null;const s="string"==typeof i.alert_level?i.alert_level.toLowerCase():"",r=["extreme","severe","moderate","minor"].includes(s)?s:"unknown";return{id:t,headline:i.friendly_name||t,latitude:n,longitude:o,alert_level:r,alert_text:i.alert_text||"",event_type:i.event_type||"unknown",has_polygon:!!i.geojson||!!i.geometry,geometry_type:i.geometry_type,last_updated:e.last_updated||e.last_changed,external_link:i.external_link||i.link||i.url||void 0}}function Qe(t){const e=t.attributes;if(e.geojson){const t=e.geojson;if(ti(t))return t}if(e.geometry){const t=e.geometry;if(ti(t))return t}return null}function ti(t){if(!t||"object"!=typeof t)return!1;const e=t;if("string"!=typeof e.type)return!1;if(!Array.isArray(e.coordinates))return!1;return 0!==e.coordinates.length&&["Polygon","MultiPolygon","Point"].includes(e.type)}function ei(t,e){return{type:"Feature",geometry:e,properties:{id:t.id,headline:t.headline,alert_level:t.alert_level,event_type:t.event_type,alert_text:t.alert_text}}}function ii(t){const e=t.attributes,i=e.geojson||e.geometry;if(!i)return!1;const n=i.type||e.geometry_type;return"Polygon"===n||"MultiPolygon"===n||"GeometryCollection"===n}const ni={unknown:-1,minor:0,moderate:1,severe:2,extreme:3};function oi(t){return ni[t]??ni.unknown}class si{constructor(t,e){this._layers=new Map,this._incidents=new Map,this._incidentHashes=new Map,this._knownEntityIds=new Set,this._polygonsEnabled=!0,this._previousGeometries=new Map,this._activeTransitions=new Map,this._map=t,this._config=e}_hashIncident(t){return`${t.alert_level}|${t.headline}|${t.alert_text}|${t.last_updated}`}_animationsEnabled(){return this._config.animations_enabled??true}_getAnimationDuration(){return(this._config.animation_duration??2e3)/1e3+"s"}_geometryTransitionsEnabled(){return this._config.geometry_transitions??true}_getTransitionDurationMs(){return this._config.transition_duration??500}_hashGeometry(t){return JSON.stringify(t.coordinates)}_hasGeometryChanged(t,e){const i=this._previousGeometries.get(t);return!!i&&this._hashGeometry(i)!==this._hashGeometry(e)}_interpolateCoordinates(t,e,i){const n=Math.max(t.length,e.length),o=this._resampleCoordinates(t,n),s=this._resampleCoordinates(e,n);return o.map((t,e)=>{const n=s[e];return[t[0]+(n[0]-t[0])*i,t[1]+(n[1]-t[1])*i]})}_resampleCoordinates(t,e){if(0===t.length)return[];if(t.length===e)return t;if(1===t.length)return Array(e).fill(t[0]);const i=[],n=t.length-1;for(let o=0;o<e;o++){const s=o/(e-1)*n,r=Math.floor(s),a=s-r;if(r>=n)i.push(t[n]);else{const e=t[r],n=t[r+1];i.push([e[0]+(n[0]-e[0])*a,e[1]+(n[1]-e[1])*a])}}return i}_interpolateGeometry(t,e,i){if(t.type!==e.type)return i<.5?t:e;if("Polygon"===t.type&&"Polygon"===e.type){const n=t.coordinates,o=e.coordinates,s=Math.max(n.length,o.length),r=[];for(let t=0;t<s;t++){r.push(this._interpolateCoordinates(n[t]||n[0]||[],o[t]||o[0]||[],i))}return{type:"Polygon",coordinates:r}}if("MultiPolygon"===t.type&&"MultiPolygon"===e.type){const n=t.coordinates,o=e.coordinates,s=Math.max(n.length,o.length),r=[];for(let t=0;t<s;t++){const e=n[t]||n[0]||[[]],s=o[t]||o[0]||[[]],a=Math.max(e.length,s.length),l=[];for(let t=0;t<a;t++){l.push(this._interpolateCoordinates(e[t]||e[0]||[],s[t]||s[0]||[],i))}r.push(l)}return{type:"MultiPolygon",coordinates:r}}return i<.5?t:e}_animateGeometryTransition(t,e,i,n,o){const s=this._activeTransitions.get(t);s&&cancelAnimationFrame(s);const r=this._getTransitionDurationMs(),a=performance.now(),l=this._layers.get(t);if(!l)return;const h=s=>{const c=Math.min((s-a)/r,1),d=1-Math.pow(1-c,3),u=this._interpolateGeometry(i,n,d),p=ei(e,u);try{l.clearLayers(),l.addData(p),l.setStyle(o)}catch(e){return console.error("ABC Emergency Map: Error animating GeoJSON layer:",e),void this._removeIncidentPolygon(t)}if(c<1){const e=requestAnimationFrame(h);this._activeTransitions.set(t,e)}else this._activeTransitions.delete(t),this._previousGeometries.set(t,n)},c=requestAnimationFrame(h);this._activeTransitions.set(t,c)}setPolygonsEnabled(t){if(this._polygonsEnabled=t,!t)for(const t of[...this._layers.keys()])this._removeIncidentPolygon(t)}updateConfig(t){this._config=t}updatePolygonsForEntities(t,e){const i=new Set(e);if(!this._polygonsEnabled)return;for(const t of[...this._layers.keys()])i.has(t)||(this._removeIncidentPolygon(t),this._incidents.delete(t));const n=[];for(const i of e){const e=t.states[i];if(!e||!ii(e)||!Qt(e.attributes.geojson||e.attributes.geometry)){this._removeIncidentPolygon(i);continue}const o=Xe(i,e);if(!o){this._removeIncidentPolygon(i);continue}const s=Qe(e);if(!s){this._removeIncidentPolygon(i);continue}const r=!this._knownEntityIds.has(i),a=this._hashIncident(o),l=this._incidentHashes.get(i),h=!r&&l!==a;this._incidents.set(i,o),this._incidentHashes.set(i,a),this._knownEntityIds.add(i),n.push({entityId:i,entity:e,incident:o,geometry:s,isNew:r,isUpdated:h})}n.sort((t,e)=>oi(t.incident.alert_level)-oi(e.incident.alert_level));const o=t=>!this._layers.has(t.entityId)||t.isNew||t.isUpdated||this._hasGeometryChanged(t.entityId,t.geometry);if(!n.some(o))return;const s=new Map;for(const t of n){if(!o(t))continue;const e=this._layers.get(t.entityId);if(e){const i=this._openPopupLatLng(e);i&&s.set(t.entityId,i),e.remove(),this._layers.delete(t.entityId)}}for(const t of n)o(t)&&this._updatePolygonLayer(t.entityId,t.incident,t.geometry,t.isNew,t.isUpdated);for(const[t,e]of s){const i=this._layers.get(t);i&&this._reopenPopup(i,e)}for(const t of n){const e=this._layers.get(t.entityId);e?.bringToFront?.()}}_openPopupLatLng(t){let e=null;return t.eachLayer?.(t=>{!e&&t.isPopupOpen?.()&&(e=t.getPopup?.()?.getLatLng?.()??null)}),e}_reopenPopup(t,e){t.eachLayer?.(t=>{t.openPopup?.(e)})}_removeIncidentPolygon(t){const e=this._layers.get(t);e&&(e.remove(),this._layers.delete(t));const i=this._activeTransitions.get(t);void 0!==i&&(cancelAnimationFrame(i),this._activeTransitions.delete(t)),this._previousGeometries.delete(t),this._incidentHashes.delete(t)}_updatePolygonLayer(t,e,i,n=!1,o=!1){const s=this._layers.get(t),r=ei(e,i),a=function(t,e){const i=wt(t,e);return{color:i,weight:2,opacity:.8,fillColor:i,fillOpacity:.35}}(e.alert_level,this._config),l=this._hasGeometryChanged(t,i),h=this._previousGeometries.get(t);if(s)if(l&&h&&this._geometryTransitionsEnabled()&&"Point"!==i.type)this._animateGeometryTransition(t,e,h,i,a),o&&this._applyAnimation(s,e,"updated");else{try{s.clearLayers(),s.addData(r),s.setStyle(a)}catch(e){return console.error("ABC Emergency Map: Error updating GeoJSON layer:",e),void this._removeIncidentPolygon(t)}this._previousGeometries.set(t,i),o&&this._applyAnimation(s,e,"updated")}else try{const o=L.geoJSON(r,{style:()=>a,onEachFeature:(t,i)=>{this._bindPopup(i,e)}}).addTo(this._map);this._layers.set(t,o),this._previousGeometries.set(t,i),n&&this._applyAnimation(o,e,"new")}catch(e){console.error("ABC Emergency Map: Error creating GeoJSON layer:",e),this._removeIncidentPolygon(t)}if("extreme"===e.alert_level){const i=this._layers.get(t);i&&this._applyAnimation(i,e,"extreme")}}_bindPopup(t,e){const i=wt(e.alert_level,this._config),n=this._getAlertLabel(e.alert_level),o=function(t){if(!t)return"";const e=new Date(t);if(isNaN(e.getTime()))return"";const i=(new Date).getTime()-e.getTime(),n=Math.floor(i/6e4),o=Math.floor(i/36e5),s=Math.floor(i/864e5);return n<1?"Just now":1===n?"1 min ago":n<60?`${n} mins ago`:1===o?"1 hour ago":o<24?`${o} hours ago`:1===s?"1 day ago":`${s} days ago`}(e.last_updated),s=`incident-popup-${e.id.replace(/[^a-zA-Z0-9]/g,"-")}`,r=document.createElement("article");r.className="incident-popup",r.style.overflowWrap="anywhere",r.style.wordBreak="break-word",r.setAttribute("role","dialog"),r.setAttribute("aria-labelledby",`${s}-title`);const a=document.createElement("header");a.className="incident-popup-header",a.style.borderLeft=`4px solid ${i}`,a.style.paddingLeft="8px";const l=document.createElement("h3");l.id=`${s}-title`,l.className="incident-popup-title",l.textContent=e.headline,a.appendChild(l),r.appendChild(a);const h=document.createElement("div");h.className="incident-popup-body";const c=document.createElement("div");c.className="incident-alert-badge",c.style.background=i,c.style.color=this._getContrastColor(i),c.setAttribute("role","status"),c.setAttribute("aria-label",`Alert level: ${n}`);const d=document.createElement("span");if(d.setAttribute("aria-hidden","true"),d.textContent=n,c.appendChild(d),h.appendChild(c),e.event_type&&"unknown"!==e.event_type&&h.appendChild(this._createRow("Type:",e.event_type)),o&&h.appendChild(this._createRow("Updated:",o)),e.alert_text){const t=document.createElement("div");t.className="incident-popup-advice",t.textContent=e.alert_text,h.appendChild(t)}const u=Lt(e.external_link);if(u){const t=document.createElement("div");t.className="incident-popup-link";const e=document.createElement("a");e.href=u,e.target="_blank",e.rel="noopener noreferrer",e.textContent="More Info →",t.appendChild(e),h.appendChild(t)}r.appendChild(h),t.on?.("popupopen",t=>this._clearControlColumn(t.popup)),t.bindPopup(r,{maxWidth:260,minWidth:200,className:"incident-popup-container",keepInView:!0,...zt(this._map)})}_clearControlColumn(t){Et(this._map,t)}_createRow(t,e){const i=document.createElement("div");i.className="incident-popup-row";const n=document.createElement("span");return n.className="incident-popup-label",n.textContent=t,i.appendChild(n),i.appendChild(document.createTextNode(" ")),i.appendChild(document.createTextNode(e)),i}_getContrastColor(t){const e=t.replace("#","");return(.299*parseInt(e.substring(0,2),16)+.587*parseInt(e.substring(2,4),16)+.114*parseInt(e.substring(4,6),16))/255>.5?"#000000":"#ffffff"}_getAlertLabel(t){return{extreme:"Emergency Warning",severe:"Watch and Act",moderate:"Advice",minor:"Information",unknown:"Severity unknown"}[t]||"Severity unknown"}_applyAnimation(t,e,i){this._animationsEnabled()&&t.eachLayer(t=>{const n=t.getElement?.();n&&this._applyAnimationToElement(n,e,i)})}_applyAnimationToElement(t,e,i){const n=wt(e.alert_level,this._config);switch(t.style.setProperty("--incident-glow-color",`${n}80`),t.style.setProperty("--incident-animation-duration",this._getAnimationDuration()),t.classList.remove("incident-layer-new","incident-layer-updated","incident-layer-extreme"),i){case"new":t.classList.add("incident-layer-new");break;case"updated":t.classList.add("incident-layer-updated");break;case"extreme":t.classList.add("incident-layer-extreme")}}getPolygonBounds(){if(0===this._layers.size)return null;let t=null;for(const e of this._layers.values()){const i=e.getBounds();i.isValid()&&(t?t.extend(i):t=i)}return t}getIncidentPositions(){const t=[];for(const e of this._incidents.values())t.push([e.latitude,e.longitude]);return t}get polygonCount(){return this._layers.size}openPolygonPopup(t){const e=this._layers.get(t);return!!e&&(e.eachLayer?.(t=>{t.openPopup?.()}),!0)}isPolygonDrawn(t){return this._layers.has(t)}get incidentCount(){return this._incidents.size}clear(){for(const t of this._activeTransitions.values())cancelAnimationFrame(t);this._activeTransitions.clear();for(const t of this._layers.values())t.remove();this._layers.clear(),this._incidents.clear(),this._incidentHashes.clear(),this._knownEntityIds.clear(),this._previousGeometries.clear()}destroy(){this.clear()}}class ri{constructor(t=Date.now){this._now=t,this._hasBaseline=!1,this._known=new Set,this._firstSeen=new Map}update(t){const e=new Set(t),i=this._now();if(this._hasBaseline)for(const t of e)this._known.has(t)||(this._known.add(t),this._firstSeen.set(t,i));else this._hasBaseline=!0,this._known=e;let n=0;for(const t of e){const e=this._firstSeen.get(t);void 0!==e&&i-e<=3e5&&n++}return{count:e.size,newCount:n}}}const ai=["top-left","top-right","bottom-left","bottom-right"];const li=2;let hi=class{constructor(t){}get _$AU(){return this._$AM._$AU}_$AT(t,e,i){this._$Ct=t,this._$AM=e,this._$Ci=i}_$AS(t,e){return this.update(t,e)}update(t,e){return this.render(...e)}};const{I:ci}=rt,di=t=>t,ui=()=>document.createComment(""),pi=(t,e,i)=>{const n=t._$AA.parentNode,o=void 0===e?t._$AB:e._$AA;if(void 0===i){const e=n.insertBefore(ui(),o),s=n.insertBefore(ui(),o);i=new ci(e,s,t,t.options)}else{const e=i._$AB.nextSibling,s=i._$AM,r=s!==t;if(r){let e;i._$AQ?.(t),i._$AM=t,void 0!==i._$AP&&(e=t._$AU)!==s._$AU&&i._$AP(e)}if(e!==o||r){let t=i._$AA;for(;t!==e;){const e=di(t).nextSibling;di(n).insertBefore(t,o),t=e}}}return i},_i=(t,e,i=t)=>(t._$AI(e,i),t),mi={},fi=(t,e=mi)=>t._$AH=e,gi=t=>{t._$AR(),t._$AA.remove()},vi=(t,e,i)=>{const n=new Map;for(let o=e;o<=i;o++)n.set(t[o],o);return n},yi=(t=>(...e)=>({_$litDirective$:t,values:e}))(class extends hi{constructor(t){if(super(t),t.type!==li)throw Error("repeat() can only be used in text expressions")}dt(t,e,i){let n;void 0===i?i=e:void 0!==e&&(n=e);const o=[],s=[];let r=0;for(const e of t)o[r]=n?n(e,r):r,s[r]=i(e,r),r++;return{values:s,keys:o}}render(t,e,i){return this.dt(t,e,i).values}update(t,[e,i,n]){const o=(t=>t._$AH)(t),{values:s,keys:r}=this.dt(e,i,n);if(!Array.isArray(o))return this.ut=r,s;const a=this.ut??=[],l=[];let h,c,d=0,u=o.length-1,p=0,_=s.length-1;for(;d<=u&&p<=_;)if(null===o[d])d++;else if(null===o[u])u--;else if(a[d]===r[p])l[p]=_i(o[d],s[p]),d++,p++;else if(a[u]===r[_])l[_]=_i(o[u],s[_]),u--,_--;else if(a[d]===r[_])l[_]=_i(o[d],s[_]),pi(t,l[_+1],o[d]),d++,_--;else if(a[u]===r[p])l[p]=_i(o[u],s[p]),pi(t,o[d],o[u]),u--,p++;else if(void 0===h&&(h=vi(r,p,_),c=vi(a,d,u)),h.has(a[d]))if(h.has(a[u])){const e=c.get(r[p]),i=void 0!==e?o[e]:null;if(null===i){const e=pi(t,o[d]);_i(e,s[p]),l[p]=e}else l[p]=_i(i,s[p]),pi(t,o[d],i),o[e]=null;p++}else gi(o[u]),u--;else gi(o[d]),d++;for(;p<=_;){const e=pi(t,l[_+1]);_i(e,s[p]),l[p++]=e}for(;d<=u;){const t=o[d++];null!==t&&gi(t)}return this.ut=r,fi(t,l),V}}),bi={unknown:-1,minor:0,moderate:1,severe:2,extreme:3},xi={unknown:"Unknown",minor:"Minor",moderate:"Moderate",severe:"Severe",extreme:"Extreme"},wi=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];function Ci(t){return!0===t.show_incident_list}function ki(t,e){const i=[];for(const n of new Set(e)){const e=t.states[n];if(!e)continue;const{latitude:o,longitude:s,alert_level:r,friendly_name:a}=e.attributes;if("number"!=typeof o||"number"!=typeof s)continue;const l="string"==typeof r?r.toLowerCase():"",h="extreme"===l||"severe"===l||"moderate"===l||"minor"===l?l:"unknown";i.push({id:n,headline:"string"==typeof a&&a?a:n,severity:h,severityText:xi[h],updated:e.last_updated||e.last_changed})}return function(t){return[...t].sort((t,e)=>{const i=bi[e.severity]-bi[t.severity];return 0!==i?i:t.id<e.id?-1:t.id>e.id?1:0})}(i)}function Li(t,e,i,n=!1){return Ci(t)?0===e.length?W`<div class="incident-list-empty" data-incident-list>No incidents to list.</div>`:W`
    <ul class="incident-list" data-incident-list aria-label="Incidents">
      ${yi(e,t=>t.id,t=>W`
          <li>
            <button
              type="button"
              class="incident-row"
              data-incident-id=${t.id}
              @click=${()=>i(t.id)}
            >
              <span class="incident-row-severity">${t.severityText}</span>
              <span class="incident-row-headline">${t.headline}</span>
              ${t.updated?W`<time class="incident-row-time" datetime=${t.updated}>${function(t){const e=Date.parse(t);if(Number.isNaN(e))return t;const i=new Date(e);return`${String(i.getUTCHours()).padStart(2,"0")}:${String(i.getUTCMinutes()).padStart(2,"0")} ${i.getUTCDate()} ${wi[i.getUTCMonth()]} ${i.getUTCFullYear()}`}(t.updated)}</time>`:G}
            </button>
          </li>
        `)}
    </ul>
    ${n?W`<div class="incident-list-more">More incidents below</div>`:G}
  `:G}const Pi=["entity_ids","containing_entity_ids"];class Ti{constructor(t,e,i=!0){this.configured=new Set,this.sources=new Set,this.members=new Map,this.zones=new Set,this.pending=new Set,this.changedSources=new Set,this.pendingRelevant=!1,this.changedZoneIds=new Set,this.zonesEnabled=i;for(const e of t)this.configured.add(e);for(const t of e)this.sources.add(t)}setZonesEnabled(t){this.zonesEnabled=t,t||this.zones.clear()}seedSource(t,e){this.sources.has(t)&&!this.changedSources.has(t)&&this.members.set(t,this.readMembers(e))}seedZone(t){this.zonesEnabled&&t.startsWith("zone.")&&!this.changedZoneIds.has(t)&&this.zones.add(t)}clearZones(){this.zones.clear(),this.zonesEnabled=!1}handle(t){const e=t.data?.entity_id;if(e){if(this.sources.has(e)){const i=this.members.get(e)??new Set,n=this.readMembers(t.data?.new_state?.attributes);this.members.set(e,n),this.changedSources.add(e),this.pending.add(e),this.pendingRelevant=!0;for(const t of i)this.pending.add(t);for(const t of n)this.pending.add(t);return}if(e.startsWith("zone.")){if(!this.zonesEnabled)return;return this.changedZoneIds.add(e),null===t.data?.new_state?this.zones.delete(e):this.zones.add(e),this.pending.add(e),void(this.pendingRelevant=!0)}this.isRelevant(e)&&this.pending.add(e)}}isRelevant(t){if(this.configured.has(t)||this.sources.has(t)||this.zones.has(t))return!0;for(const e of this.members.values())if(e.has(t))return!0;return!1}consume(){const t=this.pendingRelevant||this.pending.size>0;return this.pending.clear(),this.changedSources.clear(),this.pendingRelevant=!1,t}getZoneIds(){return this.zones}readMembers(t){const e=new Set;for(const i of Pi){const n=t?.[i];if(Array.isArray(n))for(const t of n)"string"==typeof t&&e.add(t)}return e}}class Si{constructor(){this.generation=0}start(t,e,i){const n=++this.generation;this.unsubscribe?.(),this.unsubscribe=void 0,t(t=>{this.generation===n&&e(t)}).then(t=>{this.generation===n?(this.unsubscribe=t,i?.()):t()}).catch(()=>{})}stop(){this.generation++;const t=this.unsubscribe;this.unsubscribe=void 0,t&&t()}}class Mi{constructor(t){this.pending=!1,this.visible=t}setVisible(t){this.visible=t}request(){return!!this.visible||(this.pending=!0,!1)}takePending(){const t=this.pending;return this.pending=!1,t}}const Ai=[{value:"osm",label:"OpenStreetMap"},{value:"cartodb",label:"CartoDB"},{value:"mapbox",label:"Mapbox (requires API key)"},{value:"custom",label:"Custom URL"}],zi=[{value:"auto",label:"Auto (from Home Assistant)"},{value:"light",label:"Always Light"},{value:"dark",label:"Always Dark"}],Ei=[{value:"australian",label:"Australian Warning System (Default)"},{value:"us_nws",label:"US National Weather Service"},{value:"eu_meteo",label:"European Meteorological"},{value:"high_contrast",label:"High Contrast (Accessibility)"},{value:"custom",label:"Custom Colors"}],$i=[{level:"extreme",label:"Emergency Warning"},{level:"severe",label:"Watch and Act"},{level:"moderate",label:"Advice"},{level:"minor",label:"Information"}];let Ii=class extends ht{constructor(){super(...arguments),this._nativeSourceSubscription=new De}static{this.styles=a`
    .editor-container {
      padding: 16px;
    }

    .section {
      margin-bottom: 24px;
    }

    .section-title {
      font-weight: 500;
      margin-bottom: 12px;
      color: var(--primary-text-color);
      border-bottom: 1px solid var(--divider-color);
      padding-bottom: 8px;
    }

    .form-row {
      margin-bottom: 16px;
    }

    .form-row-inline {
      display: flex;
      gap: 16px;
      margin-bottom: 16px;
    }

    .form-row-inline > * {
      flex: 1;
    }

    ha-textfield,
    ha-select {
      width: 100%;
    }

    ha-entity-picker {
      width: 100%;
    }

    .source-options {
      display: grid;
      gap: 8px;
    }

    .source-option {
      display: flex;
      align-items: center;
      gap: 10px;
      min-height: 40px;
      color: var(--primary-text-color);
    }

    .toggle-row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 8px 0;
    }

    .toggle-label {
      font-size: 14px;
    }

    .toggle-description {
      font-size: 12px;
      color: var(--secondary-text-color);
    }

    .slider-row {
      margin-bottom: 16px;
    }

    .slider-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 8px;
    }

    .slider-label {
      font-size: 14px;
    }

    .slider-value {
      font-size: 14px;
      font-weight: 500;
      color: var(--primary-color);
    }

    ha-slider {
      width: 100%;
    }

    .source-help {
      padding: 12px;
      background: var(--card-background-color, #f5f5f5);
      border-radius: 4px;
      margin-top: 8px;
    }

    .help-text {
      font-size: 12px;
      color: var(--secondary-text-color);
      margin-bottom: 8px;
    }

    .help-list {
      margin: 0;
      padding-left: 20px;
      font-size: 12px;
      color: var(--secondary-text-color);
    }

    .help-list li {
      margin-bottom: 4px;
    }

    .help-list code {
      background: var(--code-background-color, rgba(0,0,0,0.1));
      padding: 2px 4px;
      border-radius: 2px;
      font-family: monospace;
      font-size: 11px;
    }

    .color-row {
      display: flex;
      align-items: center;
      gap: 12px;
      margin-bottom: 12px;
    }

    .color-swatch {
      width: 32px;
      height: 32px;
      border-radius: 4px;
      border: 1px solid var(--divider-color);
      flex-shrink: 0;
    }

    .color-label {
      flex: 1;
      font-size: 14px;
    }

    .color-input {
      width: 80px;
      padding: 4px 8px;
      border: 1px solid var(--divider-color);
      border-radius: 4px;
      font-family: monospace;
      font-size: 12px;
      background: var(--card-background-color);
      color: var(--primary-text-color);
    }

    .color-input:focus {
      outline: none;
      border-color: var(--primary-color);
    }

    .color-picker-wrapper {
      position: relative;
    }

    .color-picker {
      width: 32px;
      height: 32px;
      padding: 0;
      border: none;
      border-radius: 4px;
      cursor: pointer;
    }

    .color-preview-row {
      display: flex;
      gap: 8px;
      margin-top: 12px;
      padding: 8px;
      background: var(--card-background-color);
      border-radius: 4px;
    }

    .color-preview-swatch {
      flex: 1;
      height: 24px;
      border-radius: 4px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 10px;
      font-weight: 500;
    }

    .config-warning {
      padding: 12px;
      margin: 8px 0;
      border-radius: 4px;
      font-size: 13px;
    }

    .config-warning.severity-warning {
      background-color: rgba(255, 152, 0, 0.1);
      border-left: 4px solid #ff9800;
    }

    .config-warning.severity-info {
      background-color: rgba(33, 150, 243, 0.1);
      border-left: 4px solid #2196f3;
    }

    .config-warning-message {
      color: var(--primary-text-color);
      margin-bottom: 4px;
    }

    .config-warning-suggestion {
      color: var(--secondary-text-color);
      font-size: 12px;
    }

    .input-header {
      margin-bottom: 8px;
    }

    .input-label {
      font-size: 14px;
    }

    .input-with-unit {
      display: flex;
      align-items: center;
      gap: 8px;
    }

    .input-with-unit ha-textfield {
      flex: 1;
    }

    .unit-label {
      font-size: 14px;
      color: var(--secondary-text-color);
      min-width: 50px;
    }
  `}setConfig(t){this._config=t}disconnectedCallback(){super.disconnectedCallback(),this._nativeSourceSubscription.stop(),this._nativeSourceIndex=void 0}connectedCallback(){super.connectedCallback(),this._ensureNativeSourceSubscription()}render(){return this.hass&&this._config?W`
      <div class="editor-container">
        <!-- Basic Settings -->
        <div class="section">
          <div class="section-title">Basic Settings</div>

          <div class="form-row">
            <ha-textfield
              label="Title"
              .value=${this._config.title||""}
              @input=${this._valueChanged}
              .configKey=${"title"}
            ></ha-textfield>
          </div>

          <div class="form-row">
            <ha-entity-picker
              .hass=${this.hass}
              .value=${this._config.entity||""}
              .label=${"Primary Entity (optional)"}
              .includeDomains=${["person","device_tracker","geo_location"]}
              @value-changed=${this._entityChanged}
              allow-custom-entity
            ></ha-entity-picker>
          </div>
        </div>

        <!-- Map Settings -->
        <div class="section">
          <div class="section-title">Map Settings</div>

          ${this._renderSlider("Default Zoom","default_zoom",this._config.default_zoom??10,1,20)}

          <div class="form-row">
            <ha-select
              label="Tile Provider"
              .value=${this._config.tile_provider||"osm"}
              @selected=${this._tileProviderChanged}
              @closed=${t=>t.stopPropagation()}
            >
              ${Ai.map(t=>W`
                  <mwc-list-item .value=${t.value}>
                    ${t.label}
                  </mwc-list-item>
                `)}
            </ha-select>
          </div>

          ${"mapbox"===this._config.tile_provider?W`
                <div class="form-row">
                  <ha-textfield
                    label="Mapbox API Key"
                    .value=${this._config.api_key||""}
                    @input=${this._valueChanged}
                    .configKey=${"api_key"}
                    type="password"
                  ></ha-textfield>
                </div>
              `:G}

          ${"custom"===this._config.tile_provider?W`
                <div class="form-row">
                  <ha-textfield
                    label="Custom Tile URL"
                    .value=${this._config.tile_url||""}
                    @input=${this._valueChanged}
                    .configKey=${"tile_url"}
                    placeholder="https://{s}.tile.example.com/{z}/{x}/{y}.png"
                  ></ha-textfield>
                </div>
              `:G}

          <div class="form-row">
            <ha-select
              label="Theme Mode"
              .value=${this._normalizeDarkMode(this._config.dark_mode)}
              @selected=${this._darkModeChanged}
              @closed=${t=>t.stopPropagation()}
            >
              ${zi.map(t=>W`
                  <mwc-list-item .value=${t.value}>
                    ${t.label}
                  </mwc-list-item>
                `)}
            </ha-select>
          </div>

          ${this._renderToggle("Auto-fit Bounds","Automatically zoom to show all entities","auto_fit",this._config.auto_fit??!0)}
        </div>

        <!-- Display Options -->
        <div class="section">
          <div class="section-title">Display Options</div>

          ${this._renderToggle("Show Zones","Display Home Assistant zones on map","show_zones",this._config.show_zones??!0)}

          ${this._renderToggle("Show Warning Levels","Display ABC Emergency incident polygons","show_warning_levels",this._config.show_warning_levels??!0)}

          ${this._renderToggle("Hide Markers for Polygons","Don't show point markers for incidents with polygon boundaries","hide_markers_for_polygons",this._config.hide_markers_for_polygons??!0)}

          ${this._renderOptionalSlider("Marker Minimum Zoom","Only show markers when zoomed in (0 = always visible)","marker_min_zoom",this._config.marker_min_zoom,0,20)}

          ${this._renderNumberInputWithUnit("Polygon Size Threshold","Show markers for polygons larger than this (0 = disabled)","marker_polygon_threshold",this._config.marker_polygon_threshold,"meters",0,1e5,500)}

          ${this._renderConfigWarnings()}

          ${this._renderToggle("Show History Trails","Display movement history for entities","show_history",this._config.show_history??!1)}

          ${this._config.show_history?this._renderSlider("History Hours","hours_to_show",this._config.hours_to_show??24,1,168):G}

          ${this._renderToggle("Show Badge","Display incident count badge in header","show_badge",this._config.show_badge??!0)}
        </div>

        <!-- Alert Colors -->
        <div class="section">
          <div class="section-title">Alert Colors</div>

          <div class="form-row">
            <ha-select
              label="Color Preset"
              .value=${this._getEffectivePreset()}
              @selected=${this._alertColorPresetChanged}
              @closed=${t=>t.stopPropagation()}
            >
              ${Ei.map(t=>W`
                  <mwc-list-item .value=${t.value}>
                    ${t.label}
                  </mwc-list-item>
                `)}
            </ha-select>
          </div>

          ${"custom"===this._getEffectivePreset()?this._renderCustomColors():G}

          <!-- Color Preview -->
          <div class="color-preview-row">
            ${$i.map(({level:t,label:e})=>{const i=this._getEffectiveColor(t),n=this._getContrastColor(i);return W`
                <div
                  class="color-preview-swatch"
                  style="background: ${i}; color: ${n};"
                  title="${e}"
                >
                  ${t.charAt(0).toUpperCase()}
                </div>
              `})}
          </div>
        </div>

        <!-- Dynamic Entity Sources -->
        <div class="section">
          <div class="section-title">Dynamic Entity Sources (ABC Emergency)</div>

          <div class="form-row">
            <ha-textfield
              label="Geo-Location Sources (comma-separated)"
              .value=${(this._config.geo_location_sources??[]).join(", ")}
              @input=${this._geoLocationSourcesChanged}
              placeholder="sensor.abc_emergency_treehouse_incidents_total"
              helper="Sensors exposing entity_ids attribute for dynamic geo_location discovery"
            ></ha-textfield>
          </div>

          <div class="form-row">
            <div class="help-text" id="native-source-help">Native Home Assistant source values from geo_location attributes.source. If two integrations use the same value, all matching entities appear.</div>
            <div class="source-options" role="group" aria-label="Native Home Assistant geolocation sources">
              ${0===this._getNativeSourceOptions().length&&0===(this._config?.native_geo_location_sources??[]).length?W`<div class="help-text">No native source values are available yet.</div>`:G}
              ${this._getMissingNativeSources().map(t=>W`
                    <label class="source-option">
                      <input
                        type="checkbox"
                        aria-describedby="native-source-help"
                        .checked=${!0}
                        @change=${e=>this._nativeGeoLocationSourceChanged(e,t)}
                      />
                      <span>${t} (Not found in Home Assistant. Untick to remove.)</span>
                    </label>
                  `)}
              ${this._getNativeSourceOptions().map(({source:t,entityCount:e})=>W`
                    <label class="source-option">
                      <input
                        type="checkbox"
                        aria-describedby="native-source-help"
                        .checked=${(this._config?.native_geo_location_sources??[]).includes(t)}
                        @change=${e=>this._nativeGeoLocationSourceChanged(e,t)}
                      />
                      <span>${t} (${e} entities)</span>
                    </label>
                  `)}
            </div>
          </div>

          <div class="source-help">
            <div class="help-text">
              Legacy sensor/binary_sensor sources above remain supported. They expose lists of geo_location entities:
            </div>
            <ul class="help-list">
              <li><code>sensor.*_incidents_total</code> - All incidents</li>
              <li><code>sensor.*_bushfires</code> - Bushfire incidents</li>
              <li><code>sensor.*_watch_and_acts</code> - Watch and Act level</li>
              <li><code>binary_sensor.*_inside_polygon</code> - Containing incidents</li>
            </ul>
          </div>
        </div>

        <!-- Animation Settings -->
        <div class="section">
          <div class="section-title">Animation Settings</div>

          ${this._renderToggle("Enable Animations","Pulse/glow effects for incidents","animations_enabled",this._config.animations_enabled??!0)}

          ${this._renderToggle("Geometry Transitions","Smooth polygon boundary transitions","geometry_transitions",this._config.geometry_transitions??!0)}

          ${this._config.geometry_transitions?this._renderSlider("Transition Duration (ms)","transition_duration",this._config.transition_duration??500,100,2e3):G}
        </div>
      </div>
    `:W``}_renderToggle(t,e,i,n){return W`
      <div class="toggle-row">
        <div>
          <div class="toggle-label">${t}</div>
          <div class="toggle-description">${e}</div>
        </div>
        <ha-switch
          aria-label="${t}"
          .checked=${n}
          @change=${t=>this._toggleChanged(t,i)}
        ></ha-switch>
      </div>
    `}_renderSlider(t,e,i,n,o){return W`
      <div class="slider-row">
        <div class="slider-header">
          <span class="slider-label">${t}</span>
          <span class="slider-value">${i}</span>
        </div>
        <ha-slider
          .label=${t}
          .value=${i}
          .min=${n}
          .max=${o}
          .step=${1}
          pin
          @change=${t=>this._sliderChanged(t,e)}
        ></ha-slider>
      </div>
    `}_renderOptionalSlider(t,e,i,n,o,s){const r=n??0,a=0===r?"Always":String(r);return W`
      <div class="slider-row">
        <div class="slider-header">
          <div>
            <span class="slider-label">${t}</span>
            <div class="toggle-description">${e}</div>
          </div>
          <span class="slider-value">${a}</span>
        </div>
        <ha-slider
          .label=${t}
          .value=${r}
          .min=${o}
          .max=${s}
          .step=${1}
          pin
          @change=${t=>this._optionalSliderChanged(t,i)}
        ></ha-slider>
      </div>
    `}_renderConfigWarnings(){if(!this._config)return G;const t=kt(this._config);return 0===t.length?G:W`
      ${t.map(t=>W`
          <div class="config-warning severity-${t.severity}">
            <div class="config-warning-message">${t.message}</div>
            ${t.suggestion?W`<div class="config-warning-suggestion">
                  ${t.suggestion}
                </div>`:G}
          </div>
        `)}
    `}_optionalSliderChanged(t,e){const i=Number(t.target.value);this._updateConfig({[e]:0===i?void 0:i})}_renderNumberInputWithUnit(t,e,i,n,o,s,r,a=100){return W`
      <div class="form-row">
        <div class="input-header">
          <span class="input-label">${t}</span>
          <div class="toggle-description">${e}</div>
        </div>
        <div class="input-with-unit">
          <ha-textfield
            type="number"
            .value=${String(n??"")}
            .min=${String(s)}
            .max=${String(r)}
            .step=${String(a)}
            @change=${t=>this._numberInputChanged(t,i)}
            placeholder="Disabled"
          ></ha-textfield>
          <span class="unit-label">${o}</span>
        </div>
      </div>
    `}_numberInputChanged(t,e){const i=t.target.value.trim();if(""===i||"0"===i)this._updateConfig({[e]:void 0});else{const t=Number(i);!isNaN(t)&&t>0&&this._updateConfig({[e]:t})}}_valueChanged(t){const e=t.target,i=e.configKey,n=e.value;i&&this._updateConfig({[i]:n||void 0})}_entityChanged(t){this._updateConfig({entity:t.detail.value||void 0})}_tileProviderChanged(t){this._updateConfig({tile_provider:t.target.value})}_normalizeDarkMode(t){return void 0===t?"auto":"boolean"==typeof t?t?"dark":"light":t}_darkModeChanged(t){this._updateConfig({dark_mode:t.target.value})}_toggleChanged(t,e){const i=t.target;this._updateConfig({[e]:i.checked})}_sliderChanged(t,e){const i=t.target;this._updateConfig({[e]:Number(i.value)})}_ensureNativeSourceSubscription(){this.hass?.connection&&(this._nativeSourceIndex||(this._nativeSourceIndex=new Dt(this.hass.states)),this._nativeSourceSubscription.start(this.hass.connection,t=>{const e=t.data?.entity_id;e&&(this._nativeSourceIndex?.apply({entity_id:e,new_state:t.data?.new_state??null}),e.startsWith("geo_location.")&&this.requestUpdate())}))}_getMissingNativeSources(){const t=new Set(this._getNativeSourceOptions().map(({source:t})=>t));return(this._config?.native_geo_location_sources??[]).filter(e=>!t.has(e))}_getNativeSourceOptions(){if(!this.hass?.states)return[];this._ensureNativeSourceSubscription();const t=new Map;for(const e of this._nativeSourceIndex?.getSourceNames()??[])t.set(e,this._nativeSourceIndex?.getEntityIds([e]).length??0);return[...t.entries()].map(([t,e])=>({source:t,entityCount:e})).sort((t,e)=>t.source.localeCompare(e.source))}_nativeGeoLocationSourceChanged(t,e){const i=t.currentTarget.checked,n=new Set(this._config?.native_geo_location_sources??[]);i?n.add(e):n.delete(e),this._updateConfig({native_geo_location_sources:n.size?[...n]:void 0})}_geoLocationSourcesChanged(t){const e=t.target.value.trim();if(!e)return void this._updateConfig({geo_location_sources:void 0});const i=e.split(",").map(t=>t.trim()).filter(t=>t.length>0);this._updateConfig({geo_location_sources:i.length>0?i:void 0})}_getEffectivePreset(){return this._config?.alert_colors&&Object.keys(this._config.alert_colors).length>0?"custom":this._config?.alert_color_preset||"australian"}_getEffectiveColor(t){if(this._config?.alert_colors?.[t])return this._config.alert_colors[t];const e=this._config?.alert_color_preset||"australian";return xt[e]?.[t]||bt[t]}_getContrastColor(t){const e=t.replace("#","");return(.299*parseInt(e.substring(0,2),16)+.587*parseInt(e.substring(2,4),16)+.114*parseInt(e.substring(4,6),16))/255>.5?"#000000":"#ffffff"}_alertColorPresetChanged(t){const e=t.target.value;if("custom"===e){const t={};for(const{level:e}of $i)t[e]=this._getEffectiveColor(e);this._updateConfig({alert_color_preset:void 0,alert_colors:t})}else this._updateConfig({alert_color_preset:e,alert_colors:void 0})}_renderCustomColors(){return W`
      <div class="form-row">
        ${$i.map(({level:t,label:e})=>{const i=this._config?.alert_colors?.[t]||bt[t];return W`
            <div class="color-row">
              <input
                type="color"
                class="color-picker"
                .value=${i}
                @input=${e=>this._customColorChanged(e,t)}
              />
              <span class="color-label">${e}</span>
              <input
                type="text"
                class="color-input"
                .value=${i}
                @input=${e=>this._customColorTextChanged(e,t)}
                placeholder="#000000"
              />
            </div>
          `})}
      </div>
    `}_customColorChanged(t,e){this._updateAlertColor(e,t.target.value)}_customColorTextChanged(t,e){const i=t.target.value.trim();/^#[0-9A-Fa-f]{6}$/.test(i)&&this._updateAlertColor(e,i)}_updateAlertColor(t,e){this._updateConfig({alert_colors:{...this._config?.alert_colors||{},[t]:e}})}_updateConfig(t){if(!this._config)return;const e={...this._config,...t};this._config=e;const i=new CustomEvent("config-changed",{detail:{config:e},bubbles:!0,composed:!0});this.dispatchEvent(i)}};e([_t({attribute:!1})],Ii.prototype,"hass",void 0),e([mt()],Ii.prototype,"_config",void 0),Ii=e([dt("abc-emergency-map-card-editor")],Ii);const Oi=[-25.2744,133.7751];let Bi=class extends ht{constructor(){super(...arguments),this._loadingState="loading",this._currentDarkMode=!1,this._badgeTracker=new ri,this._badgeState={count:0,newCount:0},this._incidentRows=[],this._incidentOverflow=!1,this._nativeSourceSubscription=new De,this._visibilityGate=new Mi(!0),this._zoomListenerAttached=!1,this._previousMarkerCount=0,this._previousMarkersVisible=!0,this._stateEventSubscription=new Si}static{this.styles=ft}setConfig(t){if(!t)throw new Error("Invalid configuration");kt(t).forEach(t=>{const e="ABC Emergency Map: Config";"warning"===t.severity?(console.warn(`${e} Warning - ${t.message}`),t.suggestion&&console.warn(`${e} Suggestion - ${t.suggestion}`)):(console.info(`${e} Info - ${t.message}`),t.suggestion&&console.info(`${e} Suggestion - ${t.suggestion}`))}),this._config={title:"ABC Emergency Map",default_zoom:10,hours_to_show:24,dark_mode:gt,show_warning_levels:!0,...t},this._map&&(this._reconcileZoomListener(),this._updateTileLayer()),this._map&&this.hass&&(this._configureStateTracker(this.hass),this._updateMapData())}_reconcileZoomListener(){if(!this._map)return;const t=void 0!==this._config?.marker_min_zoom;t&&!this._zoomListenerAttached?(this._boundZoomHandler=()=>this._updateMarkerZoomVisibility(),this._map.on("zoomend",this._boundZoomHandler),this._zoomListenerAttached=!0,this._updateMarkerZoomVisibility()):!t&&this._zoomListenerAttached&&this._boundZoomHandler?(this._map.off("zoomend",this._boundZoomHandler),this._boundZoomHandler=void 0,this._zoomListenerAttached=!1,this._markerManager?.setZoomVisibility(!0),this._previousMarkersVisible=!0):t&&this._zoomListenerAttached&&this._updateMarkerZoomVisibility()}render(){if(!this._config)return W`<ha-card>Invalid configuration</ha-card>`;const t=this._config.title||"Map";return W`
      <ha-card class="${this._currentDarkMode?"theme-dark":"theme-light"}">
        <!-- Skip link for keyboard navigation -->
        <a
          href="#map-content-end"
          class="skip-link"
          @click=${this._handleSkipLink}
        >
          Skip map content
        </a>

        ${this._config.title?W`
            <div class="card-header">
              <span class="header-title" id="map-title">${this._config.title}</span>
            </div>
          `:""}
        ${this._sourceStatusMessage?W`<div class="source-status" role="status" data-testid="source-status" data-state="${this._sourceStatusState??""}">
              <ha-icon aria-hidden="true" icon="${function(t){switch(t){case"unavailable":case"partial":return"mdi:alert-circle-outline";default:return"mdi:information-outline"}}(this._sourceStatusState)}"></ha-icon>
              <span>${this._sourceStatusMessage}</span>
            </div>`:""}
        <div
          class="map-wrapper"
          role="region"
          aria-label="${t}"
        >
          ${this._renderMapContent()}
          ${this._renderBadge()}
        </div>
        ${Li(this._config,this._incidentRows,t=>this._selectIncident(t),this._incidentOverflow)}

        <!-- Live region for screen reader announcements -->
        <div
          id="accessibility-live-region"
          class="sr-live-region"
          role="status"
          aria-live="polite"
          aria-atomic="true"
        ></div>

        <!-- End marker for skip link -->
        <div id="map-content-end" tabindex="-1"></div>
      </ha-card>
    `}_handleSkipLink(t){t.preventDefault();const e=this.shadowRoot?.getElementById("map-content-end");e&&e.focus()}_selectIncident(t){this._listOpenerId=t,this._markerManager?.openMarkerPopup(t)||this._incidentManager?.openPolygonPopup(t)}_restoreListFocus(){const t=this._listOpenerId;if(this._listOpenerId=void 0,!t)return;const e=this.shadowRoot?.querySelector(`[data-incident-id="${CSS.escape(t)}"]`);e?.focus()}_renderBadge(){if(!(this._config?.show_badge??true)||0===this._badgeState.count)return"";const t=this._config?.show_new_indicator??true,e=(i=this._config?.badge_position,ai.includes(i)?i:"top-right");var i;const n=function(t,e){const i=e&&t.newCount>0?`+${t.newCount} new`:null;return{count:String(t.count),newText:i}}(this._badgeState,t);return W`
      <div
        class="incident-badge badge-${e}"
        role="status"
        aria-label="${n.newText?`${n.count} incidents, ${n.newText}`:`${n.count} incidents`}"
      >
        <span class="badge-count" aria-hidden="true">${n.count}</span>
        ${n.newText?W`<span class="badge-new" aria-hidden="true">${n.newText}</span>`:""}
      </div>
    `}_renderMapContent(){const t=ee();switch(this._loadingState){case"loading":return W`
          <div class="loading-container" role="status" aria-label="Loading map">
            <ha-circular-progress indeterminate></ha-circular-progress>
            <div class="loading-text">
              Loading map${t?" (Cast mode)":""}...
            </div>
          </div>
        `;case"error":return W`
          <div class="error-container" role="alert">
            <ha-icon icon="mdi:alert-circle" aria-hidden="true"></ha-icon>
            <div class="error-text">
              ${this._errorMessage||"Failed to load map"}
            </div>
            ${t?W`
                  <div class="error-hint">
                    For Cast devices, consider using the built-in map card.
                  </div>
                `:""}
            <mwc-button @click=${this._retryLoad}>Retry</mwc-button>
          </div>
        `;default:return W`
          <div
            class="map-container"
            id="map"
            role="application"
            aria-label="Interactive emergency map. Use arrow keys to pan, plus and minus to zoom."
            tabindex="0"
            @keydown=${this._handleMapKeydown}
          ></div>
        `}}_handleMapKeydown(t){if(!this._map)return;const e=100;switch(t.key){case"ArrowUp":t.preventDefault(),this._map.panBy([0,-100]);break;case"ArrowDown":t.preventDefault(),this._map.panBy([0,e]);break;case"ArrowLeft":t.preventDefault(),this._map.panBy([-100,0]);break;case"ArrowRight":t.preventDefault(),this._map.panBy([e,0]);break;case"+":case"=":t.preventDefault(),this._map.zoomIn(1);break;case"-":case"_":t.preventDefault(),this._map.zoomOut(1);break;case"Home":if(t.preventDefault(),this._boundsManager){const t=[];this._markerManager&&t.push(...this._markerManager.getMarkerPositions()),this._zoneManager&&t.push(...this._zoneManager.getZonePositions()),this._incidentManager&&t.push(...this._incidentManager.getIncidentPositions()),this._boundsManager.fitToPositions(t,!0)}}}_measureIncidentOverflow(){const t=this.renderRoot?.querySelector("ul.incident-list"),e=!!t&&t.scrollHeight>t.clientHeight;e!==this._incidentOverflow&&(this._incidentOverflow=e)}_measureListOverflow(){this._measureIncidentOverflow()}async firstUpdated(t){super.firstUpdated(t),await this._initializeMap()}willUpdate(t){super.willUpdate(t),(t.has("hass")||t.has("_config"))&&this._refreshSourceStatus()}_refreshSourceStatus(){if(!this.hass||!this._config)return void(this._sourceStatusMessage=void 0);const t=new Dt(this.hass.states),e=Ht(this.hass,this._config,t).filter(t=>t.entityId.startsWith("geo_location.")).length,i=function(t,e,i){const n=t=>!t.startsWith("person.")&&!t.startsWith("device_tracker."),o=[...e.entity?[e.entity]:[],...e.entities??[],...e.geo_location_sources??[]].filter(n),s=e.native_geo_location_sources??[];if(0===o.length&&0===s.length)return{state:"not-configured",message:"No sources configured",problems:[]};const r=[],a=[...e.entity?[e.entity]:[],...e.entities??[]];for(const e of a){if(!n(e))continue;if(!e.startsWith("geo_location.")){r.push(`Not an incident entity: ${e}`);continue}const i=t.states?.[e];i?qt(e,i.state)&&r.push(`Source unavailable: ${e}`):r.push(`Source not found: ${e}`)}for(const i of e.geo_location_sources??[]){const e=t.states?.[i];e?qt(i,e.state)?r.push(`Source unavailable: ${i}`):Array.isArray(e.attributes?.entity_ids)||Array.isArray(e.attributes?.containing_entity_ids)||r.push(`Source has no incident list: ${i}`):r.push(`Source not found: ${i}`)}const l=new Set;for(const i of e.geo_location_sources??[]){const e=t.states?.[i];if(!e)continue;const n=e.attributes??{};for(const t of["entity_ids","containing_entity_ids"]){const e=n[t];if(Array.isArray(e))for(const t of e)l.add(t)}}for(const e of a){const i=t.states?.[e];e.startsWith("geo_location.")&&i&&!qt(e,i.state)&&l.add(e)}const h=Object.entries(t.states??{}).filter(([t])=>t.startsWith("geo_location."));for(const t of s){const e=h.filter(([,e])=>e.attributes?.source===t);if(0===e.length)r.push(`No incidents reported by ${t}; source may be unavailable`);else if(e.every(([,t])=>"unavailable"===t.state))r.push(`Source unavailable: ${t}`);else for(const[t,i]of e){if("unavailable"!==i.state){l.add(t);continue}const e=`Source unavailable: ${t}`;r.includes(e)||r.push(e)}}const c=l.size;let d=0;for(const e of l){const i=t.states?.[e];i&&Zt(e,i)||(d+=1)}if(d>0){const t=[0===i&&0===r.length?1===d?"1 incident unresolved":`${d} incidents unresolved`:`${d} of ${c} listed incidents unresolved`,...r];return 0===i?{state:"unavailable",message:t.join(". "),problems:t}:{state:"partial",message:t.join(". "),problems:t}}return r.length>0&&0===i?{state:"unavailable",message:r.join(". "),problems:r}:r.length>0?{state:"partial",message:r.join(". "),problems:r}:0===i?{state:"empty",message:"No incidents",problems:[]}:{state:"populated",message:"No source problems detected",problems:[]}}(this.hass,this._config,e);this._sourceStatusMessage!==i.message&&(this._sourceStatusMessage=i.message),this._sourceStatusState!==i.state&&(this._sourceStatusState=i.state)}updated(t){if(super.updated(t),this._measureListOverflow(),t.has("hass")&&this.hass){const e=t.get("hass");this._stateEventConnection!==this.hass.connection&&this._configureStateTracker(this.hass),this._ensureNativeSourceSubscription();const i=this._stateTracker?.consume()??!e;this._isDarkMode()!==this._currentDarkMode&&(this._checkThemeChange(),this._updateTileLayer()),i&&this._visibilityGate.request()&&this._updateMapData()}}_observeVisibility(){this._visibilityObserver||"undefined"==typeof IntersectionObserver||(this._visibilityObserver=new IntersectionObserver(t=>{const e=t.some(t=>t.isIntersecting);this._visibilityGate.setVisible(e),e&&this._map&&this._visibilityGate.takePending()&&this._updateMapData()}),this._visibilityObserver.observe(this))}_unobserveVisibility(){this._visibilityObserver?.disconnect(),this._visibilityObserver=void 0,this._visibilityGate.setVisible(!0),this._visibilityGate.takePending()}_configureStateTracker(t){if(!this._config)return;this._stateEventSubscription.stop(),this._stateEventConnection=t.connection;const e=new Ti([...this._config.entity?[this._config.entity]:[],...this._config.entities??[]],this._config.geo_location_sources??[],!1!==this._config.show_zones);this._stateTracker=e,this._stateEventSubscription.start(e=>t.connection.subscribeEvents(e,"state_changed"),t=>e.handle(t),()=>{if(!1!==this._config?.show_zones)for(const i of Object.keys(t.states))i.startsWith("zone.")&&e.seedZone(i);for(const i of this._config?.geo_location_sources??[])e.seedSource(i,t.states[i]?.attributes)})}_ensureNativeSourceSubscription(){this.hass?.connection&&(this._nativeSourceIndex||(this._nativeSourceIndex=new Dt(this.hass.states)),this._nativeSourceSubscription.start(this.hass.connection,t=>{const e=t.data?.entity_id;e&&(this._nativeSourceIndex?.apply({entity_id:e,new_state:t.data?.new_state??null}),e.startsWith("geo_location.")&&this._visibilityGate.request()&&this._map&&(this._visibilityGate.takePending(),this._updateMapData()))}))}_checkThemeChange(){const t=this._isDarkMode();t!==this._currentDarkMode&&(this._currentDarkMode=t,this._currentTileConfig=void 0)}disconnectedCallback(){super.disconnectedCallback(),this._removeThemeListener(),this._stateEventSubscription.stop(),this._stateEventConnection=void 0,this._stateTracker=void 0,this._unobserveVisibility(),this._cleanup()}connectedCallback(){super.connectedCallback(),this._addThemeListener(),this._observeVisibility(),"ready"!==this._loadingState||this._map||this._initializeMap()}_addThemeListener(){this._boundThemeHandler=()=>{this._checkThemeChange(),this._map&&this._updateTileLayer()},window.addEventListener("settheme",this._boundThemeHandler),window.addEventListener("theme-changed",this._boundThemeHandler)}_removeThemeListener(){this._boundThemeHandler&&(window.removeEventListener("settheme",this._boundThemeHandler),window.removeEventListener("theme-changed",this._boundThemeHandler),this._boundThemeHandler=void 0)}async _initializeMap(){const t=ee();console.log("ABC Emergency Map: Initializing map (v2.1 - Cast compatibility)"+(t?" [Cast Environment]":"")),this._loadingState="loading",this._errorMessage=void 0,this._currentDarkMode=this._isDarkMode();try{await Be(),this.shadowRoot&&await async function(t){if(console.log("ABC Emergency Map: Injecting Leaflet CSS into shadow root"),t.querySelector("style[data-leaflet-css]"))return void console.log("ABC Emergency Map: Leaflet CSS already injected");const e=await Le();console.log("ABC Emergency Map: Fetched Leaflet CSS, length:",e.length);const i=document.createElement("style");i.setAttribute("data-leaflet-css","true"),i.textContent=e,t.insertBefore(i,t.firstChild),console.log("ABC Emergency Map: Leaflet CSS injected successfully")}(this.shadowRoot),this._loadingState="ready";const e=await async function(t,e,i,n=10){for(let o=0;o<n;o++){const n=t()?.querySelector(`[id="${e}"]`)??null;if(n)return n;await i(),await new Promise(t=>setTimeout(t,0))}return null}(()=>this.shadowRoot,"map",()=>this.updateComplete);if(!e)throw new Error("Map container not found in shadow DOM");const i=this._getInitialCenter();this._map=L.map(e,{center:i,zoom:this._config?.default_zoom??4,zoomControl:!0,attributionControl:!0}),this._updateTileLayer(),this._ensureNativeSourceSubscription(),this._markerManager=new Gt(this._map),this._zoneManager=new Fe(this._map,this._config),this._boundsManager=new We(this._map,this._config),this._boundsManager.addFitControl(),this._historyManager=new Ye(this._map,this._config),this._incidentManager=new si(this._map,this._config),this._map.on("popupclose",()=>this._restoreListFocus()),void 0!==this._config?.marker_min_zoom&&(this._boundZoomHandler=()=>this._updateMarkerZoomVisibility(),this._map.on("zoomend",this._boundZoomHandler),this._zoomListenerAttached=!0,this._updateMarkerZoomVisibility()),this._setupResizeObserver(e),this._handleResize(),this.hass&&(this._configureStateTracker(this.hass),this._visibilityGate.request()&&(this._visibilityGate.takePending(),this._updateMapData())),t&&console.log("ABC Emergency Map: Successfully initialized in Cast environment")}catch(e){if(console.error("ABC Emergency Map: Failed to initialize map:",e),this._loadingState="error",t){const t=function(t){if(!(t instanceof Error))return ie.UNKNOWN;const e=t.message.toLowerCase();return e.includes("cors")||e.includes("cross-origin")||e.includes("access-control")?ie.CORS_BLOCKED:e.includes("failed to fetch")||e.includes("network")||e.includes("load")?ie.RESOURCE_LOAD_FAILED:e.includes("litelement")||e.includes("lit-element")?ie.LITELEMENT_UNAVAILABLE:ie.UNKNOWN}(e);this._errorMessage=function(t){switch(t){case ie.CORS_BLOCKED:return"Unable to load map resources on Cast device due to CORS restrictions. Try using the built-in map card for Cast, or configure CORS headers.";case ie.RESOURCE_LOAD_FAILED:return"Failed to load map library. Cast devices may have restricted network access.";case ie.LITELEMENT_UNAVAILABLE:return"Unable to initialize card in Cast environment. Home Assistant Cast compatibility issue detected.";case ie.NETWORK_RESTRICTED:return"Network request blocked in Cast environment.";default:return"An error occurred loading the map on Cast device."}}(t),console.error(`ABC Emergency Map: Cast error type: ${t}`,e)}else this._errorMessage=e instanceof Error?e.message:"Unknown error occurred"}}_getInitialCenter(){return void 0!==this.hass?.config?.latitude&&void 0!==this.hass?.config?.longitude?[this.hass.config.latitude,this.hass.config.longitude]:Oi}_isDarkMode(){const t=this._config?.dark_mode??gt;if("boolean"==typeof t)return t;switch(t){case"dark":return!0;case"light":return!1;default:return this._detectHADarkMode()}}_detectHADarkMode(){const t=this.hass?.themes;if(void 0!==t?.darkMode)return t.darkMode;if(window.matchMedia?.("(prefers-color-scheme: dark)").matches)return!0;const e=this.hass?.themes?.theme;return!(!e||!e.toLowerCase().includes("dark"))}_updateTileLayer(){if(!this._map||!this._config)return;const t=this._isDarkMode(),e=Ne(this._config,t);this._currentTileConfig&&this._currentTileConfig.url===e.url&&this._currentTileConfig.attribution===e.attribution||(this._tileLayer&&this._tileLayer.remove(),this._tileLayer=L.tileLayer(e.url,{attribution:e.attribution,maxZoom:e.maxZoom,...void 0!==e.subdomains?{subdomains:e.subdomains}:{}}).addTo(this._map),this._currentTileConfig=e)}_setupResizeObserver(t){this._resizeObserver&&this._resizeObserver.disconnect(),this._resizeObserver=new ResizeObserver(()=>{this._resizeDebounce&&window.clearTimeout(this._resizeDebounce),this._resizeDebounce=window.setTimeout(()=>{this._handleResize()},100)}),this._resizeContainer=t,this._resizeObserver.observe(t)}_handleResize(){if(!this._map||!this._resizeContainer)return;const t=this._resizeContainer.clientWidth,e=this._resizeContainer.clientHeight;if(0===t||0===e)return;const i=`${t}x${e}`;i!==this._lastInvalidatedSize&&(this._map.invalidateSize({animate:!1}),this._lastInvalidatedSize=i,this._measureListOverflow())}_cleanup(){this._resizeDebounce&&(window.clearTimeout(this._resizeDebounce),this._resizeDebounce=void 0),this._resizeObserver&&(this._resizeObserver.disconnect(),this._resizeObserver=void 0),this._tileLayer&&(this._tileLayer.remove(),this._tileLayer=void 0),this._nativeSourceSubscription.stop(),this._nativeSourceIndex=void 0,this._markerManager&&(this._markerManager.destroy(),this._markerManager=void 0),this._zoneManager&&(this._zoneManager.destroy(),this._zoneManager=void 0),this._boundsManager&&(this._boundsManager.destroy(),this._boundsManager=void 0),this._historyManager&&(this._historyManager.destroy(),this._historyManager=void 0),this._incidentManager&&(this._incidentManager.destroy(),this._incidentManager=void 0),this._currentTileConfig=void 0,this._map&&this._boundZoomHandler&&(this._map.off("zoomend",this._boundZoomHandler),this._boundZoomHandler=void 0,this._zoomListenerAttached=!1),this._map&&(this._map.remove(),this._map=void 0)}async _retryLoad(){await this._initializeMap()}_updateMarkerZoomVisibility(){if(!this._map||!this._markerManager||!this._config)return;const t=this._config.marker_min_zoom;if(void 0===t)return;const e=this._map.getZoom()>=t;if(this._markerManager.setZoomVisibility(e),e!==this._previousMarkersVisible){this._previousMarkersVisible=e;this._announceChange(e?"Entity markers now visible":"Entity markers hidden at current zoom level")}}_announceChange(t){this._liveRegion||(this._liveRegion=this.shadowRoot?.getElementById("accessibility-live-region")),this._liveRegion&&t&&(this._liveRegion.textContent="",requestAnimationFrame(()=>{this._liveRegion&&(this._liveRegion.textContent=t)}))}_updateMapData(){if(!this._map||!this.hass||!this._config)return;if(this._zoneManager){this._zoneManager.updateConfig(this._config);const t=function(t,e){const i=[];for(const n of e??Object.keys(t.states).filter(Re)){if(!Re(n))continue;const e=He(n,t.states[n]);e&&i.push(e)}return i}(this.hass,this._stateTracker?.getZoneIds());this._zoneManager.updateZones(t)}const t=this._markerManager?Ht(this.hass,this._config,this._nativeSourceIndex):[],e=this._config.hide_markers_for_polygons??true,i=!1!==this._config.show_warning_levels,n=this._config.marker_polygon_threshold,o=this._markerManager?function(t,e,i){const n=[];e.entity&&n.push(e.entity),e.entities&&n.push(...e.entities),e.geo_location_sources&&e.geo_location_sources.length>0&&n.push(...Nt(t,e.geo_location_sources));const o=e.native_geo_location_sources??[];o.length>0&&i&&n.push(...Rt(i,o));const s=new Set;for(const e of n)e.startsWith("geo_location.")&&t.states[e]&&s.add(e);return[...s]}(this.hass,this._config,this._nativeSourceIndex):[];if(this._badgeState=this._badgeTracker.update(o),this._incidentRows=Ci(this._config)?ki(this.hass,o):[],this._incidentManager){this._incidentManager.updateConfig(this._config);const e=t.map(t=>t.entityId);this._incidentManager.setPolygonsEnabled(i),this._incidentManager.updatePolygonsForEntities(this.hass,e)}const s=e&&i?t.filter(t=>{const o=this.hass.states[t.entityId];if(!o)return!0;const s=o.attributes.geojson||o.attributes.geometry;if(!s)return!0;const r=s.type||o.attributes.geometry_type;if(!(this._incidentManager?.isPolygonDrawn(t.entityId)??!1)||!function(t,e,i,n){return!(!i||!n)&&(!!t&&(function(t){return!!t&&("Polygon"===t||"MultiPolygon"===t||"GeometryCollection"===t)}(t.type||e)&&Qt(t)))}(s,r,i,e))return!0;if(void 0!==n){const e=Kt.getExtent(t.entityId,s);return e>=n?(console.log("ABC Emergency Map: Large polygon, showing marker:",t.entityId,"extent:",Math.round(e),"m"),!0):(console.log("ABC Emergency Map: Small polygon, hiding marker:",t.entityId,"extent:",Math.round(e),"m, threshold:",n,"m"),!1)}return console.log("ABC Emergency Map: Skipping marker for polygon entity:",t.entityId,"type:",r),!1}):t;if(void 0!==n){const e=new Set(t.map(t=>t.entityId));Kt.cleanup(e)}if(this._markerManager){this._markerManager.updateMarkers(s),this._updateMarkerZoomVisibility();const t=this._markerManager.markerCount;if(t!==this._previousMarkerCount&&(this._previousMarkerCount=t,t>0)){this._announceChange(`${t} entity ${1===t?"marker":"markers"} displayed`)}}if(this._historyManager){this._historyManager.updateConfig(this._config);const t=s.map(t=>t.entityId);this._historyManager.updateTrails(this.hass,t)}if(this._boundsManager){this._boundsManager.updateConfig(this._config);const t=[];this._markerManager&&t.push(...this._markerManager.getMarkerPositions()),this._zoneManager&&t.push(...this._zoneManager.getZonePositions());const e=this._incidentManager?.getPolygonBounds();this._boundsManager.fitToPositionsAndBounds(t,e)}}getCardSize(){return 5}static getConfigElement(){return document.createElement("abc-emergency-map-card-editor")}static getStubConfig(){return{type:"custom:abc-emergency-map-card",title:"ABC Emergency Map"}}};e([_t({attribute:!1})],Bi.prototype,"hass",void 0),e([mt()],Bi.prototype,"_config",void 0),e([mt()],Bi.prototype,"_loadingState",void 0),e([mt()],Bi.prototype,"_errorMessage",void 0),e([mt()],Bi.prototype,"_sourceStatusMessage",void 0),e([mt()],Bi.prototype,"_sourceStatusState",void 0),e([mt()],Bi.prototype,"_currentDarkMode",void 0),e([mt()],Bi.prototype,"_badgeState",void 0),e([mt()],Bi.prototype,"_incidentRows",void 0),e([mt()],Bi.prototype,"_incidentOverflow",void 0),Bi=e([dt("abc-emergency-map-card")],Bi),window.customCards=window.customCards||[],window.customCards.push({type:"abc-emergency-map-card",name:"ABC Emergency Map Card",description:"Display ABC Emergency incident polygons on a Leaflet map with Australian Warning System colors",preview:!0});export{Bi as ABCEmergencyMapCard};
//# sourceMappingURL=abc-emergency-map-card.js.map
