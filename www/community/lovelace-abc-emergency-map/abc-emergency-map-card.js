function e(e,t,i,o){var n,s=arguments.length,r=s<3?t:null===o?o=Object.getOwnPropertyDescriptor(t,i):o;if("object"==typeof Reflect&&"function"==typeof Reflect.decorate)r=Reflect.decorate(e,t,i,o);else for(var a=e.length-1;a>=0;a--)(n=e[a])&&(r=(s<3?n(r):s>3?n(t,i,r):n(t,i))||r);return s>3&&r&&Object.defineProperty(t,i,r),r}"function"==typeof SuppressedError&&SuppressedError;const t=globalThis,i=t.ShadowRoot&&(void 0===t.ShadyCSS||t.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,o=Symbol(),n=new WeakMap;let s=class{constructor(e,t,i){if(this._$cssResult$=!0,i!==o)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=e,this.t=t}get styleSheet(){let e=this.o;const t=this.t;if(i&&void 0===e){const i=void 0!==t&&1===t.length;i&&(e=n.get(t)),void 0===e&&((this.o=e=new CSSStyleSheet).replaceSync(this.cssText),i&&n.set(t,e))}return e}toString(){return this.cssText}};const r=(e,...t)=>{const i=1===e.length?e[0]:t.reduce((t,i,o)=>t+(e=>{if(!0===e._$cssResult$)return e.cssText;if("number"==typeof e)return e;throw Error("Value passed to 'css' function must be a 'css' function result: "+e+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(i)+e[o+1],e[0]);return new s(i,e,o)},a=i?e=>e:e=>e instanceof CSSStyleSheet?(e=>{let t="";for(const i of e.cssRules)t+=i.cssText;return(e=>new s("string"==typeof e?e:e+"",void 0,o))(t)})(e):e,{is:c,defineProperty:l,getOwnPropertyDescriptor:d,getOwnPropertyNames:h,getOwnPropertySymbols:p,getPrototypeOf:u}=Object,g=globalThis,m=g.trustedTypes,_=m?m.emptyScript:"",f=g.reactiveElementPolyfillSupport,y=(e,t)=>e,v={toAttribute(e,t){switch(t){case Boolean:e=e?_:null;break;case Object:case Array:e=null==e?e:JSON.stringify(e)}return e},fromAttribute(e,t){let i=e;switch(t){case Boolean:i=null!==e;break;case Number:i=null===e?null:Number(e);break;case Object:case Array:try{i=JSON.parse(e)}catch(e){i=null}}return i}},b=(e,t)=>!c(e,t),w={attribute:!0,type:String,converter:v,reflect:!1,useDefault:!1,hasChanged:b};Symbol.metadata??=Symbol("metadata"),g.litPropertyMetadata??=new WeakMap;let x=class extends HTMLElement{static addInitializer(e){this._$Ei(),(this.l??=[]).push(e)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(e,t=w){if(t.state&&(t.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(e)&&((t=Object.create(t)).wrapped=!0),this.elementProperties.set(e,t),!t.noAccessor){const i=Symbol(),o=this.getPropertyDescriptor(e,i,t);void 0!==o&&l(this.prototype,e,o)}}static getPropertyDescriptor(e,t,i){const{get:o,set:n}=d(this.prototype,e)??{get(){return this[t]},set(e){this[t]=e}};return{get:o,set(t){const s=o?.call(this);n?.call(this,t),this.requestUpdate(e,s,i)},configurable:!0,enumerable:!0}}static getPropertyOptions(e){return this.elementProperties.get(e)??w}static _$Ei(){if(this.hasOwnProperty(y("elementProperties")))return;const e=u(this);e.finalize(),void 0!==e.l&&(this.l=[...e.l]),this.elementProperties=new Map(e.elementProperties)}static finalize(){if(this.hasOwnProperty(y("finalized")))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(y("properties"))){const e=this.properties,t=[...h(e),...p(e)];for(const i of t)this.createProperty(i,e[i])}const e=this[Symbol.metadata];if(null!==e){const t=litPropertyMetadata.get(e);if(void 0!==t)for(const[e,i]of t)this.elementProperties.set(e,i)}this._$Eh=new Map;for(const[e,t]of this.elementProperties){const i=this._$Eu(e,t);void 0!==i&&this._$Eh.set(i,e)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(e){const t=[];if(Array.isArray(e)){const i=new Set(e.flat(1/0).reverse());for(const e of i)t.unshift(a(e))}else void 0!==e&&t.push(a(e));return t}static _$Eu(e,t){const i=t.attribute;return!1===i?void 0:"string"==typeof i?i:"string"==typeof e?e.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(e=>this.enableUpdating=e),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(e=>e(this))}addController(e){(this._$EO??=new Set).add(e),void 0!==this.renderRoot&&this.isConnected&&e.hostConnected?.()}removeController(e){this._$EO?.delete(e)}_$E_(){const e=new Map,t=this.constructor.elementProperties;for(const i of t.keys())this.hasOwnProperty(i)&&(e.set(i,this[i]),delete this[i]);e.size>0&&(this._$Ep=e)}createRenderRoot(){const e=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return((e,o)=>{if(i)e.adoptedStyleSheets=o.map(e=>e instanceof CSSStyleSheet?e:e.styleSheet);else for(const i of o){const o=document.createElement("style"),n=t.litNonce;void 0!==n&&o.setAttribute("nonce",n),o.textContent=i.cssText,e.appendChild(o)}})(e,this.constructor.elementStyles),e}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(e=>e.hostConnected?.())}enableUpdating(e){}disconnectedCallback(){this._$EO?.forEach(e=>e.hostDisconnected?.())}attributeChangedCallback(e,t,i){this._$AK(e,i)}_$ET(e,t){const i=this.constructor.elementProperties.get(e),o=this.constructor._$Eu(e,i);if(void 0!==o&&!0===i.reflect){const n=(void 0!==i.converter?.toAttribute?i.converter:v).toAttribute(t,i.type);this._$Em=e,null==n?this.removeAttribute(o):this.setAttribute(o,n),this._$Em=null}}_$AK(e,t){const i=this.constructor,o=i._$Eh.get(e);if(void 0!==o&&this._$Em!==o){const e=i.getPropertyOptions(o),n="function"==typeof e.converter?{fromAttribute:e.converter}:void 0!==e.converter?.fromAttribute?e.converter:v;this._$Em=o;const s=n.fromAttribute(t,e.type);this[o]=s??this._$Ej?.get(o)??s,this._$Em=null}}requestUpdate(e,t,i,o=!1,n){if(void 0!==e){const s=this.constructor;if(!1===o&&(n=this[e]),i??=s.getPropertyOptions(e),!((i.hasChanged??b)(n,t)||i.useDefault&&i.reflect&&n===this._$Ej?.get(e)&&!this.hasAttribute(s._$Eu(e,i))))return;this.C(e,t,i)}!1===this.isUpdatePending&&(this._$ES=this._$EP())}C(e,t,{useDefault:i,reflect:o,wrapped:n},s){i&&!(this._$Ej??=new Map).has(e)&&(this._$Ej.set(e,s??t??this[e]),!0!==n||void 0!==s)||(this._$AL.has(e)||(this.hasUpdated||i||(t=void 0),this._$AL.set(e,t)),!0===o&&this._$Em!==e&&(this._$Eq??=new Set).add(e))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(e){Promise.reject(e)}const e=this.scheduleUpdate();return null!=e&&await e,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(const[e,t]of this._$Ep)this[e]=t;this._$Ep=void 0}const e=this.constructor.elementProperties;if(e.size>0)for(const[t,i]of e){const{wrapped:e}=i,o=this[t];!0!==e||this._$AL.has(t)||void 0===o||this.C(t,void 0,i,o)}}let e=!1;const t=this._$AL;try{e=this.shouldUpdate(t),e?(this.willUpdate(t),this._$EO?.forEach(e=>e.hostUpdate?.()),this.update(t)):this._$EM()}catch(t){throw e=!1,this._$EM(),t}e&&this._$AE(t)}willUpdate(e){}_$AE(e){this._$EO?.forEach(e=>e.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(e)),this.updated(e)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(e){return!0}update(e){this._$Eq&&=this._$Eq.forEach(e=>this._$ET(e,this[e])),this._$EM()}updated(e){}firstUpdated(e){}};x.elementStyles=[],x.shadowRootOptions={mode:"open"},x[y("elementProperties")]=new Map,x[y("finalized")]=new Map,f?.({ReactiveElement:x}),(g.reactiveElementVersions??=[]).push("2.1.2");const C=globalThis,$=e=>e,k=C.trustedTypes,A=k?k.createPolicy("lit-html",{createHTML:e=>e}):void 0,S="$lit$",E=`lit$${Math.random().toFixed(9).slice(2)}$`,M="?"+E,T=`<${M}>`,z=document,I=()=>z.createComment(""),P=e=>null===e||"object"!=typeof e&&"function"!=typeof e,N=Array.isArray,D="[ \t\n\f\r]",O=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,B=/-->/g,R=/>/g,H=RegExp(`>|${D}(?:([^\\s"'>=/]+)(${D}*=${D}*(?:[^ \t\n\f\r"'\`<>=]|("|')|))|$)`,"g"),U=/'/g,F=/"/g,j=/^(?:script|style|textarea|title)$/i,W=(e=>(t,...i)=>({_$litType$:e,strings:t,values:i}))(1),Z=Symbol.for("lit-noChange"),G=Symbol.for("lit-nothing"),V=new WeakMap,q=z.createTreeWalker(z,129);function K(e,t){if(!N(e)||!e.hasOwnProperty("raw"))throw Error("invalid template strings array");return void 0!==A?A.createHTML(t):t}class J{constructor({strings:e,_$litType$:t},i){let o;this.parts=[];let n=0,s=0;const r=e.length-1,a=this.parts,[c,l]=((e,t)=>{const i=e.length-1,o=[];let n,s=2===t?"<svg>":3===t?"<math>":"",r=O;for(let t=0;t<i;t++){const i=e[t];let a,c,l=-1,d=0;for(;d<i.length&&(r.lastIndex=d,c=r.exec(i),null!==c);)d=r.lastIndex,r===O?"!--"===c[1]?r=B:void 0!==c[1]?r=R:void 0!==c[2]?(j.test(c[2])&&(n=RegExp("</"+c[2],"g")),r=H):void 0!==c[3]&&(r=H):r===H?">"===c[0]?(r=n??O,l=-1):void 0===c[1]?l=-2:(l=r.lastIndex-c[2].length,a=c[1],r=void 0===c[3]?H:'"'===c[3]?F:U):r===F||r===U?r=H:r===B||r===R?r=O:(r=H,n=void 0);const h=r===H&&e[t+1].startsWith("/>")?" ":"";s+=r===O?i+T:l>=0?(o.push(a),i.slice(0,l)+S+i.slice(l)+E+h):i+E+(-2===l?t:h)}return[K(e,s+(e[i]||"<?>")+(2===t?"</svg>":3===t?"</math>":"")),o]})(e,t);if(this.el=J.createElement(c,i),q.currentNode=this.el.content,2===t||3===t){const e=this.el.content.firstChild;e.replaceWith(...e.childNodes)}for(;null!==(o=q.nextNode())&&a.length<r;){if(1===o.nodeType){if(o.hasAttributes())for(const e of o.getAttributeNames())if(e.endsWith(S)){const t=l[s++],i=o.getAttribute(e).split(E),r=/([.?@])?(.*)/.exec(t);a.push({type:1,index:n,name:r[2],strings:i,ctor:"."===r[1]?te:"?"===r[1]?ie:"@"===r[1]?oe:ee}),o.removeAttribute(e)}else e.startsWith(E)&&(a.push({type:6,index:n}),o.removeAttribute(e));if(j.test(o.tagName)){const e=o.textContent.split(E),t=e.length-1;if(t>0){o.textContent=k?k.emptyScript:"";for(let i=0;i<t;i++)o.append(e[i],I()),q.nextNode(),a.push({type:2,index:++n});o.append(e[t],I())}}}else if(8===o.nodeType)if(o.data===M)a.push({type:2,index:n});else{let e=-1;for(;-1!==(e=o.data.indexOf(E,e+1));)a.push({type:7,index:n}),e+=E.length-1}n++}}static createElement(e,t){const i=z.createElement("template");return i.innerHTML=e,i}}function Y(e,t,i=e,o){if(t===Z)return t;let n=void 0!==o?i._$Co?.[o]:i._$Cl;const s=P(t)?void 0:t._$litDirective$;return n?.constructor!==s&&(n?._$AO?.(!1),void 0===s?n=void 0:(n=new s(e),n._$AT(e,i,o)),void 0!==o?(i._$Co??=[])[o]=n:i._$Cl=n),void 0!==n&&(t=Y(e,n._$AS(e,t.values),n,o)),t}class Q{constructor(e,t){this._$AV=[],this._$AN=void 0,this._$AD=e,this._$AM=t}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(e){const{el:{content:t},parts:i}=this._$AD,o=(e?.creationScope??z).importNode(t,!0);q.currentNode=o;let n=q.nextNode(),s=0,r=0,a=i[0];for(;void 0!==a;){if(s===a.index){let t;2===a.type?t=new X(n,n.nextSibling,this,e):1===a.type?t=new a.ctor(n,a.name,a.strings,this,e):6===a.type&&(t=new ne(n,this,e)),this._$AV.push(t),a=i[++r]}s!==a?.index&&(n=q.nextNode(),s++)}return q.currentNode=z,o}p(e){let t=0;for(const i of this._$AV)void 0!==i&&(void 0!==i.strings?(i._$AI(e,i,t),t+=i.strings.length-2):i._$AI(e[t])),t++}}class X{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(e,t,i,o){this.type=2,this._$AH=G,this._$AN=void 0,this._$AA=e,this._$AB=t,this._$AM=i,this.options=o,this._$Cv=o?.isConnected??!0}get parentNode(){let e=this._$AA.parentNode;const t=this._$AM;return void 0!==t&&11===e?.nodeType&&(e=t.parentNode),e}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(e,t=this){e=Y(this,e,t),P(e)?e===G||null==e||""===e?(this._$AH!==G&&this._$AR(),this._$AH=G):e!==this._$AH&&e!==Z&&this._(e):void 0!==e._$litType$?this.$(e):void 0!==e.nodeType?this.T(e):(e=>N(e)||"function"==typeof e?.[Symbol.iterator])(e)?this.k(e):this._(e)}O(e){return this._$AA.parentNode.insertBefore(e,this._$AB)}T(e){this._$AH!==e&&(this._$AR(),this._$AH=this.O(e))}_(e){this._$AH!==G&&P(this._$AH)?this._$AA.nextSibling.data=e:this.T(z.createTextNode(e)),this._$AH=e}$(e){const{values:t,_$litType$:i}=e,o="number"==typeof i?this._$AC(e):(void 0===i.el&&(i.el=J.createElement(K(i.h,i.h[0]),this.options)),i);if(this._$AH?._$AD===o)this._$AH.p(t);else{const e=new Q(o,this),i=e.u(this.options);e.p(t),this.T(i),this._$AH=e}}_$AC(e){let t=V.get(e.strings);return void 0===t&&V.set(e.strings,t=new J(e)),t}k(e){N(this._$AH)||(this._$AH=[],this._$AR());const t=this._$AH;let i,o=0;for(const n of e)o===t.length?t.push(i=new X(this.O(I()),this.O(I()),this,this.options)):i=t[o],i._$AI(n),o++;o<t.length&&(this._$AR(i&&i._$AB.nextSibling,o),t.length=o)}_$AR(e=this._$AA.nextSibling,t){for(this._$AP?.(!1,!0,t);e!==this._$AB;){const t=$(e).nextSibling;$(e).remove(),e=t}}setConnected(e){void 0===this._$AM&&(this._$Cv=e,this._$AP?.(e))}}class ee{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(e,t,i,o,n){this.type=1,this._$AH=G,this._$AN=void 0,this.element=e,this.name=t,this._$AM=o,this.options=n,i.length>2||""!==i[0]||""!==i[1]?(this._$AH=Array(i.length-1).fill(new String),this.strings=i):this._$AH=G}_$AI(e,t=this,i,o){const n=this.strings;let s=!1;if(void 0===n)e=Y(this,e,t,0),s=!P(e)||e!==this._$AH&&e!==Z,s&&(this._$AH=e);else{const o=e;let r,a;for(e=n[0],r=0;r<n.length-1;r++)a=Y(this,o[i+r],t,r),a===Z&&(a=this._$AH[r]),s||=!P(a)||a!==this._$AH[r],a===G?e=G:e!==G&&(e+=(a??"")+n[r+1]),this._$AH[r]=a}s&&!o&&this.j(e)}j(e){e===G?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,e??"")}}class te extends ee{constructor(){super(...arguments),this.type=3}j(e){this.element[this.name]=e===G?void 0:e}}let ie=class extends ee{constructor(){super(...arguments),this.type=4}j(e){this.element.toggleAttribute(this.name,!!e&&e!==G)}};class oe extends ee{constructor(e,t,i,o,n){super(e,t,i,o,n),this.type=5}_$AI(e,t=this){if((e=Y(this,e,t,0)??G)===Z)return;const i=this._$AH,o=e===G&&i!==G||e.capture!==i.capture||e.once!==i.once||e.passive!==i.passive,n=e!==G&&(i===G||o);o&&this.element.removeEventListener(this.name,this,i),n&&this.element.addEventListener(this.name,this,e),this._$AH=e}handleEvent(e){"function"==typeof this._$AH?this._$AH.call(this.options?.host??this.element,e):this._$AH.handleEvent(e)}}class ne{constructor(e,t,i){this.element=e,this.type=6,this._$AN=void 0,this._$AM=t,this.options=i}get _$AU(){return this._$AM._$AU}_$AI(e){Y(this,e)}}const se={I:X},re=C.litHtmlPolyfillSupport;re?.(J,X),(C.litHtmlVersions??=[]).push("3.3.2");const ae=globalThis;let ce=class extends x{constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){const e=super.createRenderRoot();return this.renderOptions.renderBefore??=e.firstChild,e}update(e){const t=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(e),this._$Do=((e,t,i)=>{const o=i?.renderBefore??t;let n=o._$litPart$;if(void 0===n){const e=i?.renderBefore??null;o._$litPart$=n=new X(t.insertBefore(I(),e),e,void 0,i??{})}return n._$AI(e),n})(t,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return Z}};ce._$litElement$=!0,ce.finalized=!0,ae.litElementHydrateSupport?.({LitElement:ce});const le=ae.litElementPolyfillSupport;le?.({LitElement:ce}),(ae.litElementVersions??=[]).push("4.2.2");const de=e=>(t,i)=>{void 0!==i?i.addInitializer(()=>{customElements.define(e,t)}):customElements.define(e,t)},he={attribute:!0,type:String,converter:v,reflect:!1,hasChanged:b},pe=(e=he,t,i)=>{const{kind:o,metadata:n}=i;let s=globalThis.litPropertyMetadata.get(n);if(void 0===s&&globalThis.litPropertyMetadata.set(n,s=new Map),"setter"===o&&((e=Object.create(e)).wrapped=!0),s.set(i.name,e),"accessor"===o){const{name:o}=i;return{set(i){const n=t.get.call(this);t.set.call(this,i),this.requestUpdate(o,n,e,!0,i)},init(t){return void 0!==t&&this.C(o,void 0,e,t),t}}}if("setter"===o){const{name:o}=i;return function(i){const n=this[o];t.call(this,i),this.requestUpdate(o,n,e,!0,i)}}throw Error("Unsupported decorator location: "+o)};function ue(e){return(t,i)=>"object"==typeof i?pe(e,t,i):((e,t,i)=>{const o=t.hasOwnProperty(i);return t.constructor.createProperty(i,e),o?Object.getOwnPropertyDescriptor(t,i):void 0})(e,t,i)}function ge(e){return ue({...e,state:!0,attribute:!1})}const me=r`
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
`,_e="auto",fe={device_tracker:"mdi:cellphone",person:"mdi:account",geo_location:"mdi:map-marker"},ye={device_tracker:"#4CAF50",person:"#2196F3",geo_location:"#FF9800"},ve={extreme:"#cc0000",severe:"#ff6600",moderate:"#ffcc00",minor:"#3366cc"},be={australian:{extreme:"#cc0000",severe:"#ff6600",moderate:"#ffcc00",minor:"#3366cc"},us_nws:{extreme:"#cc0000",severe:"#ff6600",moderate:"#ffcc00",minor:"#00bfff"},eu_meteo:{extreme:"#cc0000",severe:"#ff6600",moderate:"#ffcc00",minor:"#33cc33"},high_contrast:{extreme:"#990000",severe:"#cc5500",moderate:"#ccaa00",minor:"#003399"}};function we(e,t){const i=["extreme","severe","moderate","minor"].includes(e)?e:"minor";return t?.alert_colors?.[i]?t.alert_colors[i]:t?.alert_color_preset&&be[t.alert_color_preset]?be[t.alert_color_preset][i]:ve[i]}const xe=!0;function Ce(e){const t=[];return!1===e.show_warning_levels&&!0===e.hide_markers_for_polygons&&t.push({id:"hide-markers-no-effect",severity:"warning",message:"'hide_markers_for_polygons' has no effect when 'show_warning_levels' is false.",suggestion:"Polygon entities will render as markers only. Remove 'hide_markers_for_polygons' or set 'show_warning_levels: true'."}),t}const $e=new class{constructor(){this._cache=new Map,this._debugLogging=!1}setDebugLogging(e){this._debugLogging=e}_hashGeometry(e){return e.coordinates?JSON.stringify(e.coordinates):JSON.stringify(e)}getExtent(e,t){if(!t)return 0;const i=this._hashGeometry(t),o=this._cache.get(e);if(o&&o.hash===i)return this._debugLogging&&console.debug(`ABC Emergency Map: Extent cache HIT for ${e}`),o.extent;const n=function(e){try{const t=L.geoJSON(e).getBounds();if(!t.isValid())return 0;const i=t.getNorthEast(),o=t.getSouthWest(),n=L.latLng(i.lat,o.lng).distanceTo(i),s=L.latLng(o.lat,i.lng).distanceTo(o);return Math.max(n,s)}catch{return console.warn("ABC Emergency Map: Failed to calculate polygon extent"),0}}(t);if(this._cache.set(e,{hash:i,extent:n}),this._debugLogging){console.debug(`ABC Emergency Map: Extent cache MISS for ${e} (${o?"geometry changed":"new entry"}), extent: ${Math.round(n)}m`)}return n}remove(e){this._cache.delete(e)}cleanup(e){let t=0;for(const i of this._cache.keys())e.has(i)||(this._cache.delete(i),t++);return t>0&&this._debugLogging&&console.debug(`ABC Emergency Map: Extent cache cleaned up ${t} stale entries`),t}clear(){this._cache.clear()}get size(){return this._cache.size}};function ke(e){return Array.isArray(e)&&e.length>=2&&e.every(e=>"number"==typeof e&&Number.isFinite(e))}function Ae(e){return Array.isArray(e)&&e.length>=4&&e.every(ke)}function Se(e){return Array.isArray(e)&&e.length>0&&e.every(Ae)}function Ee(e){if(!e||"object"!=typeof e)return!1;const t=e;return"Polygon"===t.type?Se(t.coordinates):"MultiPolygon"===t.type&&(Array.isArray(t.coordinates)&&t.coordinates.length>0&&t.coordinates.every(Se))}let Me=null;function Te(){if(null!==Me)return Me;const e=[],t="undefined"!=typeof window&&"cast"in window&&void 0!==window.cast?.framework;e.push(t);const i="undefined"!=typeof window&&"__onGCastApiAvailable"in window;e.push(i);const o="undefined"!=typeof navigator?navigator.userAgent:"",n=o.includes("CrKey")||o.includes("Chromecast");e.push(n);const s="undefined"!=typeof customElements&&void 0!==customElements.get("hc-main");e.push(s);const r="undefined"!=typeof window&&("cast.home-assistant.io"===window.location.hostname||window.location.pathname.includes("/cast"));return e.push(r),Me=e.some(e=>e),Me&&console.log("ABC Emergency Map: Cast environment detected",{hasCastFramework:t,hasGCastCallback:i,isChromecastUA:n,hasCastManager:s,isCastUrl:r}),Me}var ze;!function(e){e.RESOURCE_LOAD_FAILED="RESOURCE_LOAD_FAILED",e.CORS_BLOCKED="CORS_BLOCKED",e.LITELEMENT_UNAVAILABLE="LITELEMENT_UNAVAILABLE",e.NETWORK_RESTRICTED="NETWORK_RESTRICTED",e.UNKNOWN="UNKNOWN"}(ze||(ze={}));const Le="1.9.4",Ie="/static/images/leaflet/leaflet.css",Pe="/static/images/leaflet/images/",Ne=`https://unpkg.com/leaflet@${Le}/dist/leaflet.css`,De=`https://unpkg.com/leaflet@${Le}/dist/leaflet.js`,Oe=`https://cdn.jsdelivr.net/npm/leaflet@${Le}/dist/leaflet.css`,Be=`https://cdn.jsdelivr.net/npm/leaflet@${Le}/dist/leaflet.js`,Re="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=",He="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=";let Ue=null,Fe=!1,je=null,We=!1,Ze=!1;async function Ge(){return je||(je=await async function(){const e=Te(),t=[];try{console.log(`ABC Emergency Map: Trying HA local CSS from ${Ie}${e?" (Cast mode)":""}`);const i=await fetch(Ie);if(i.ok)return Ze=!0,console.log("ABC Emergency Map: Using HA's local Leaflet CSS"),await i.text();t.push(`HA local: HTTP ${i.status}`)}catch(e){t.push(`HA local: ${e}`),console.log("ABC Emergency Map: HA local CSS not available, trying CDN...")}try{console.log(`ABC Emergency Map: Trying primary CDN ${Ne}`);const e=await fetch(Ne);if(e.ok)return console.log("ABC Emergency Map: Using primary CDN CSS"),await e.text();t.push(`Primary CDN: HTTP ${e.status}`)}catch(e){t.push(`Primary CDN: ${e}`),console.warn("ABC Emergency Map: Primary CDN failed, trying fallback...")}try{console.log(`ABC Emergency Map: Trying fallback CDN ${Oe}`);const e=await fetch(Oe);if(e.ok)return We=!0,console.log("ABC Emergency Map: Using fallback CDN CSS"),await e.text();t.push(`Fallback CDN: HTTP ${e.status}`)}catch(e){t.push(`Fallback CDN: ${e}`)}throw new Error(`Failed to fetch Leaflet CSS from all sources.${e?" This may be due to Cast environment network restrictions.":""} Errors: ${t.join("; ")}`)}(),je)}const Ve=new WeakSet,qe=new WeakMap;function Ke(e,t,i=!1){const o=document.querySelector(`link[href="${Ie}"]`)||document.querySelector(`link[href="${Ne}"]`)||document.querySelector(`link[href="${Oe}"]`);if(o){if(Ve.has(o)||o.sheet)return Promise.resolve();const e=qe.get(o);if(e)return e}const n=document.createElement("link");n.rel="stylesheet",n.href=e,i||(n.crossOrigin="anonymous"),i||Te()||!t||(n.integrity=t);const s=new Promise((t,i)=>{n.onload=()=>{Ve.add(n),t()},n.onerror=()=>{n.remove(),i(new Error(`Failed to load Leaflet CSS from ${e}`))},document.head.appendChild(n)});return qe.set(n,s),s}function Je(e,t){return new Promise((i,o)=>{if("undefined"!=typeof window&&"L"in window)return void i();const n=document.createElement("script");n.src=e,n.crossOrigin="anonymous",n.async=!0,!Te()&&t&&(n.integrity=t),n.onload=()=>i(),n.onerror=()=>{n.remove(),o(new Error(`Failed to load Leaflet JS from ${e}`))},document.head.appendChild(n)})}function Ye(){if("undefined"==typeof window)return!1;if(!("L"in window))return!1;const e=window.L;return"string"==typeof e?.version}async function Qe(){if(!customElements.get("ha-map"))return console.log("ABC Emergency Map: ha-map not registered, skipping HA Leaflet trigger"),!1;console.log("ABC Emergency Map: Triggering HA Leaflet load via ha-map element...");const e=document.createElement("div");e.style.cssText="position:absolute;width:1px;height:1px;overflow:hidden;opacity:0;pointer-events:none;";const t=document.createElement("ha-map");t.zoom=1,e.appendChild(t),document.body.appendChild(e);try{await(i=5e3,new Promise((e,t)=>{const o=Date.now(),n=()=>{Ye()?e():Date.now()-o>i?t(new Error("Timeout waiting for window.L")):setTimeout(n,100)};n()}));const e=window.L.version;return console.log(`ABC Emergency Map: HA Leaflet ${e} loaded successfully via ha-map trigger`),!0}catch{return console.log("ABC Emergency Map: HA Leaflet trigger timed out, falling back to CDN"),!1}finally{e.remove()}var i}let Xe=!1;async function et(){if(Ue)return Ue;if(Fe&&"undefined"!=typeof L)return L;const e=Te();return e&&console.log("ABC Emergency Map: Loading Leaflet in Cast environment"),Ue=(async()=>{try{if(await async function(){const e=[];try{return await Ke(Ie,"",!0),Ze=!0,void console.log("ABC Emergency Map: Loaded HA's local Leaflet CSS")}catch(t){e.push(`HA local: ${t}`),console.log("ABC Emergency Map: HA local CSS link failed, trying CDN...")}try{return await Ke(Ne,Re),void console.log("ABC Emergency Map: Loaded primary CDN CSS")}catch(t){e.push(`Primary CDN: ${t}`),console.warn("ABC Emergency Map: Primary CDN CSS failed, trying fallback...")}try{return await Ke(Oe,Re),We=!0,void console.log("ABC Emergency Map: Loaded fallback CDN CSS")}catch(t){e.push(`Fallback CDN: ${t}`)}throw new Error(`Failed to load Leaflet CSS from all sources: ${e.join("; ")}`)}(),await async function(){if(Ye()){const e=window.L.version;return void console.log(`ABC Emergency Map: Using existing Leaflet ${e} from window.L`)}if(await Qe())return void(Xe=!0);const e=[];try{return await Je(De,He),void console.log("ABC Emergency Map: Loaded Leaflet JS from primary CDN")}catch(t){e.push(`Primary CDN: ${t}`),console.warn("ABC Emergency Map: Primary JS CDN failed, trying fallback...")}try{return await Je(Be,He),We=!0,void console.log("ABC Emergency Map: Loaded Leaflet JS from fallback CDN")}catch(t){e.push(`Fallback CDN: ${t}`)}throw new Error(`Failed to load Leaflet JS from all sources: ${e.join("; ")}`)}(),"undefined"==typeof L)throw new Error("Leaflet script loaded but L global is undefined. This may indicate a script parsing error.");"undefined"!=typeof L&&L.Icon?.Default?.prototype&&(L.Icon.Default.imagePath=Pe,console.log(`ABC Emergency Map: Set marker image path to ${Pe}`)),Fe=!0;const e=[];return Xe&&e.push("HA bundled JS"),Ze&&e.push("HA local CSS"),We&&e.push("fallback CDN"),console.log(`ABC Emergency Map: Leaflet ${L.version} ready`+(e.length>0?` (${e.join(", ")})`:" (CDN)")),L}catch(t){if(Ue=null,e&&t instanceof Error){const e=new Error(`[Cast Environment] ${t.message}. Cast devices may have restricted network access. Consider using the built-in Home Assistant map card for Cast dashboards.`);throw e.cause=t,e}throw t}})(),Ue}const tt={osm:{name:"OpenStreetMap",requiresApiKey:!1,light:{url:"https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',maxZoom:19,subdomains:["a","b","c"]}},cartodb:{name:"CartoDB",requiresApiKey:!1,light:{url:"https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png",attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',maxZoom:20,subdomains:["a","b","c","d"]},dark:{url:"https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png",attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',maxZoom:20,subdomains:["a","b","c","d"]}},mapbox:{name:"Mapbox",requiresApiKey:!0,light:{url:"https://api.mapbox.com/styles/v1/mapbox/streets-v12/tiles/{z}/{x}/{y}?access_token={accessToken}",attribution:'&copy; <a href="https://www.mapbox.com/about/maps/">Mapbox</a> &copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',maxZoom:22},dark:{url:"https://api.mapbox.com/styles/v1/mapbox/dark-v11/tiles/{z}/{x}/{y}?access_token={accessToken}",attribution:'&copy; <a href="https://www.mapbox.com/about/maps/">Mapbox</a> &copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',maxZoom:22}}};function it(e,t){const i=e.tile_provider??"osm";if("custom"===i)return function(e){if(!e.tile_url)return console.warn("ABC Emergency Map: Custom tile provider requires tile_url. Falling back to OSM."),tt.osm.light;let t=e.tile_url;e.api_key&&t.includes("{accessToken}")&&(t=t.replace("{accessToken}",e.api_key));return{url:t,attribution:e.tile_attribution??"Custom tiles",maxZoom:19}}(e);const o=tt[i];if(!o)return console.warn(`ABC Emergency Map: Unknown tile provider "${i}", falling back to OSM`),tt.osm.light;if(o.requiresApiKey&&!e.api_key)return console.warn(`ABC Emergency Map: ${o.name} requires an API key. Falling back to OSM.`),tt.osm.light;const n=t&&o.dark?o.dark:o.light;return e.api_key&&n.url.includes("{accessToken}")?{...n,url:n.url.replace("{accessToken}",e.api_key)}:n}function ot(e){if("string"!=typeof e)return;const t=e.trim();if(!t)return;if(/[\u0000-\u001f\u007f\s"'`\\]/.test(t))return;if(t.startsWith("/")){if(t.startsWith("//")||t.includes("\\"))return;return t}let i;try{i=new URL(t)}catch{return}return"http:"===i.protocol||"https:"===i.protocol?t:void 0}function nt(e){return"number"==typeof e&&Number.isFinite(e)?e:void 0}function st(e,t,i){const o=document.createElement(e);return t&&(o.className=t),void 0!==i&&(o.textContent=i),o}const rt=[8,8],at=new WeakMap;function ct(e){return(e.getSize?.().x??1/0)<=480}function lt(e){const t=ct(e);return{autoPanPaddingTopLeft:[79,t?24:16],autoPanPaddingBottomRight:rt,...t?{autoPan:!1}:{}}}function dt(e,t){const i=t.getElement?.(),o=e.getContainer?.();if(!i||!o)return;const n=o.getBoundingClientRect(),s=79-(i.getBoundingClientRect().left-n.left);s>0&&e.panBy([-s,0],{animate:!1}),function(e,t){ht(e,t)}(e,i),function(e,t){if(ct(e)||!e.on||!e.off)return;const i=at.get(e);i&&e.off("moveend",i);const o=()=>{e.off?.("moveend",o),at.get(e)===o&&at.delete(e),!1!==t.isConnected&&ht(e,t)};at.set(e,o),e.on("moveend",o)}(e,i)}function ht(e,t){const i=e.getContainer?.(),o=i?.querySelector?.(".fit-control");if(!i||!o)return;const n=o.getBoundingClientRect().bottom+12-t.getBoundingClientRect().top;n>0&&e.panBy([0,-n],{animate:!1})}const pt=["device_tracker","person","geo_location"];function ut(e){return pt.includes(e)}function gt(e){return e.split(".")[0]}function mt(e,t){const i=gt(e);if(!ut(i))return null;if("geo_location"===i&&"unavailable"===t.state)return null;if(!function(e){const t=e.attributes.latitude,i=e.attributes.longitude;return"number"==typeof t&&"number"==typeof i&&!isNaN(t)&&!isNaN(i)&&t>=-90&&t<=90&&i>=-180&&i<=180}(t))return null;const o=t.attributes;return{entityId:e,domain:i,name:o.friendly_name||e,latitude:o.latitude,longitude:o.longitude,picture:o.entity_picture,state:t.state,gpsAccuracy:o.gps_accuracy,battery:o.battery,lastUpdated:t.last_updated}}function _t(e,t){const i=[];for(const o of t){const t=e.states[o];if(!t){console.warn(`ABC Emergency Map: Source entity not found: ${o}`);continue}const n=t.attributes;Array.isArray(n.entity_ids)&&i.push(...n.entity_ids),Array.isArray(n.containing_entity_ids)&&i.push(...n.containing_entity_ids),n.entity_ids||n.containing_entity_ids||console.warn(`ABC Emergency Map: Source ${o} has no entity_ids or containing_entity_ids attribute`)}return[...new Set(i)]}class ft{constructor(e){this._sourceByEntity=new Map,this._entitiesBySource=new Map;for(const[t,i]of Object.entries(e))this._set(t,i)}apply(e){e.entity_id.startsWith("geo_location.")&&(this._remove(e.entity_id),e.new_state&&this._set(e.entity_id,e.new_state))}getSourceNames(){return[...this._entitiesBySource.keys()].sort((e,t)=>e.localeCompare(t))}getEntityIds(e){const t=new Set;for(const i of e)for(const e of this._entitiesBySource.get(i)??[])t.add(e);return[...t]}_set(e,t){if(!e.startsWith("geo_location."))return;const i=t.attributes.source;if("string"!=typeof i||!i.trim())return;this._sourceByEntity.set(e,i);const o=this._entitiesBySource.get(i)??new Set;o.add(e),this._entitiesBySource.set(i,o)}_remove(e){const t=this._sourceByEntity.get(e);if(!t)return;this._sourceByEntity.delete(e);const i=this._entitiesBySource.get(t);i?.delete(e),0===i?.size&&this._entitiesBySource.delete(t)}}function yt(e,t){return e.getEntityIds(t)}function vt(e,t,i){const o=new Set,n=[],s=function(e,t){const i=[],o=new Set,n=[];t.entity&&n.push(t.entity),t.entities&&n.push(...t.entities);for(const t of n){if(o.has(t))continue;o.add(t);const n=e.states[t];if(!n)continue;const s=mt(t,n);s&&i.push(s)}return i}(e,t);for(const e of s)o.has(e.entityId)||(o.add(e.entityId),n.push(e));if(t.geo_location_sources&&t.geo_location_sources.length>0){const i=_t(e,t.geo_location_sources);for(const t of i){if(o.has(t))continue;o.add(t);const i=e.states[t];if(!i){console.warn(`ABC Emergency Map: Entity from source not found in hass.states: ${t}`);continue}const s=mt(t,i);s?n.push(s):console.warn(`ABC Emergency Map: Entity ${t} has no valid coordinates`)}}const r=t.native_geo_location_sources??[];if(r.length>0&&i)for(const t of yt(i,r)){if(o.has(t))continue;o.add(t);const i=e.states[t],s=i&&mt(t,i);s&&n.push(s)}return n}const bt="data-prior-tabindex";function wt(e){e.hasAttribute(bt)||e.setAttribute(bt,e.getAttribute("tabindex")??""),e.setAttribute("tabindex","-1"),e.setAttribute("aria-hidden","true");e.getRootNode().activeElement===e&&e.blur()}function xt(e){if(e.classList.contains("zoom-hidden"))return;const t=e.getAttribute(bt);null!==t&&(""===t?e.removeAttribute("tabindex"):e.setAttribute("tabindex",t),e.removeAttribute(bt)),e.removeAttribute("aria-hidden")}function Ct(e,t){const i=ye[e.domain],o=ot(e.picture),n=document.createElement("div");if(n.style.width=`${t}px`,n.style.height=`${t}px`,n.style.borderRadius="50%",n.style.boxShadow="0 2px 6px rgba(0,0,0,0.3)",o)return n.style.border=`3px solid ${i}`,n.style.backgroundSize="cover",n.style.backgroundPosition="center",n.style.backgroundImage=`url("${o}")`,n;n.style.backgroundColor=i,n.style.display="flex",n.style.alignItems="center",n.style.justifyContent="center",n.style.color="white",n.style.fontSize=.5*t+"px";const s=document.createElement("ha-icon");return s.setAttribute("icon",fe[e.domain]),s.style.setProperty("--mdc-icon-size",.6*t+"px"),n.appendChild(s),n}function $t(e){const t=`popup-${e.entityId.replace(/\./g,"-")}`,i=document.createElement("article");i.className="entity-popup",i.setAttribute("role","dialog"),i.setAttribute("aria-labelledby",t);const o=st("h3","entity-popup-title",e.name);o.id=t,i.appendChild(o);const n=st("small","entity-popup-id",e.entityId);n.style.overflowWrap="anywhere",n.style.wordBreak="break-word",i.appendChild(n);const s=document.createElement("dl");s.className="entity-popup-details";const r=(e,t,i)=>{const o=st("dt",i,e),n=st("dd",void 0,t);s.appendChild(o),s.appendChild(n)};r("State",e.state,"sr-only");const a=nt(e.battery);void 0!==a&&r("Battery",`${a}%`);const c=nt(e.gpsAccuracy);return void 0!==c&&r("GPS Accuracy",`${c}m`),i.appendChild(s),i}class kt{constructor(e){this._markers=new Map,this._markerSize=40,this._map=e}updateMarkers(e){const t=new Set(e.map(e=>e.entityId));for(const[e,i]of this._markers)t.has(e)||(i.remove(),this._markers.delete(e));for(const t of e)this._updateOrCreateMarker(t)}_updateOrCreateMarker(e){const t=[e.latitude,e.longitude],i=this._markers.get(e.entityId);if(i){i.setLatLng(t);const n=this._createIcon(e);i.setIcon(n);const s=i.getElement();s&&((o=s).classList.contains("zoom-hidden")?wt(o):xt(o)),i.setPopupContent($t(e))}else{const i=this._createIcon(e),o=L.marker(t,{icon:i}).bindPopup($t(e),{maxWidth:260,minWidth:200,className:"incident-popup-container",...lt(this._map)}).addTo(this._map);o.on("popupopen",e=>dt(this._map,e.popup)),o.bindTooltip(e.name,{permanent:!1,direction:"top",offset:[0,-this._markerSize/2]}),this._markers.set(e.entityId,o)}var o}_createIcon(e){return L.divIcon({className:"entity-marker",html:Ct(e,this._markerSize),iconSize:[this._markerSize,this._markerSize],iconAnchor:[this._markerSize/2,this._markerSize/2],popupAnchor:[0,-this._markerSize/2]})}getMarkerPositions(){const e=[];for(const t of this._markers.values()){const i=t.getLatLng();e.push([i.lat,i.lng])}return e}openMarkerPopup(e){const t=this._markers.get(e);return!!t&&(t.openPopup(),t.getElement()?.focus(),!0)}get markerCount(){return this._markers.size}setZoomVisibility(e){for(const t of this._markers.values()){const i=t.getElement();i&&(e?(i.classList.remove("zoom-hidden"),xt(i)):(i.classList.add("zoom-hidden"),wt(i)))}}clear(){for(const e of this._markers.values())e.remove();this._markers.clear()}destroy(){this.clear()}}class At{constructor(){this._generation=0}start(e,t){if(this._connection===e)return;this.stop();const i=++this._generation;this._connection=e,e.subscribeEvents(o=>{i===this._generation&&this._connection===e&&t(o)},"state_changed").then(t=>{i!==this._generation||this._connection!==e?t():this._unsubscribe=t}).catch(()=>{i===this._generation&&this._connection===e&&(this._connection=void 0)})}stop(){this._generation+=1,this._connection=void 0;const e=this._unsubscribe;this._unsubscribe=void 0,e&&e()}}function St(e){return e.startsWith("zone.")}function Et(e,t){const i=t.attributes,o=i.latitude,n=i.longitude;return"number"!=typeof o||"number"!=typeof n||isNaN(o)||isNaN(n)?null:{entityId:e,name:i.friendly_name||e.replace("zone.",""),latitude:o,longitude:n,radius:"number"==typeof i.radius?i.radius:100,passive:!0===i.passive,icon:i.icon}}function Mt(e){const t=document.createElement("div");t.className="zone-popup";const i=document.createElement("strong");i.textContent=e.name,t.appendChild(i),t.appendChild(document.createElement("br"));const o=document.createElement("small");if(o.textContent=e.entityId,t.appendChild(o),t.appendChild(document.createElement("br")),t.appendChild(document.createTextNode(`Radius: ${e.radius}m`)),e.passive){t.appendChild(document.createElement("br"));const e=document.createElement("em");e.textContent="Passive zone",t.appendChild(e)}return t}class Tt{constructor(e,t){this._circles=new Map,this._map=e,this._config=t}updateConfig(e){this._config=e}updateZones(e){if(!1===this._config.show_zones)return void this.clear();const t=new Set(e.map(e=>e.entityId));for(const[e,i]of this._circles)t.has(e)||(i.remove(),this._circles.delete(e));for(const t of e)this._updateOrCreateCircle(t)}_updateOrCreateCircle(e){const t=[e.latitude,e.longitude],i=this._circles.get(e.entityId),o=this._config.zone_color??"#4285f4",n={color:o,fillColor:o,fillOpacity:this._config.zone_opacity??.2,weight:2,opacity:this._config.zone_border_opacity??.5,dashArray:e.passive?"5, 5":void 0};if(i)i.setLatLng(t),i.setRadius(e.radius),i.setStyle(n),i.setPopupContent(Mt(e));else{const i=L.circle(t,{radius:e.radius,...n}).bindPopup(Mt(e)).bindTooltip(e.name,{permanent:!1,direction:"center"}).addTo(this._map);this._circles.set(e.entityId,i)}}getZonePositions(){const e=[];for(const t of this._circles.values()){const i=t.getLatLng();e.push([i.lat,i.lng])}return e}get zoneCount(){return this._circles.size}clear(){for(const e of this._circles.values())e.remove();this._circles.clear()}destroy(){this.clear()}}function zt(e){return JSON.stringify([e.auto_fit??xe,e.fit_padding??null,e.fit_max_zoom??17,e.default_zoom??null])}class Lt{constructor(e,t){this._hasUserInteracted=!1,this._initialFitDone=!1,this._programmaticFit=!1,this._fitToken=0,this._lastKnownPositions=[],this._map=e,this._config=t,this._setupUserInteractionTracking()}updateConfig(e){const t=zt(this._config)!==zt(e);this._config=e,t&&(this._lastRequestedBounds=void 0)}addFitControl(){this._fitControl||(this._fitControl=function(e){const t=L.Control.extend({options:{position:"topleft"},onAdd(){const t=L.DomUtil.create("div","leaflet-bar leaflet-control fit-control"),i=L.DomUtil.create("a","fit-control-button",t);return i.href="#",i.title="Fit to all entities",i.setAttribute("role","button"),i.setAttribute("aria-label","Fit map to show all entities"),i.innerHTML='<ha-icon icon="mdi:fit-to-screen" style="--mdc-icon-size: 18px;"></ha-icon>',L.DomEvent.disableClickPropagation(t),L.DomEvent.on(i,"click",t=>{L.DomEvent.preventDefault(t),e()}),t}});return new t}(()=>{this.fitToPositionsAndBounds(this._lastKnownPositions,this._lastKnownPolygonBounds,!0)}),this._fitControl.addTo(this._map))}removeFitControl(){this._fitControl&&(this._fitControl.remove(),this._fitControl=void 0)}fitToPositions(e,t=!1){this.fitToPositionsAndBounds(e,void 0,t)}fitToPositionsAndBounds(e,t,i=!1){this._lastKnownPositions=e,this._lastKnownPolygonBounds=t||void 0;if(!(this._config.auto_fit??xe)&&!i&&this._initialFitDone)return;if(this._hasUserInteracted&&!i&&this._initialFitDone)return;const o=e.length>=1,n=t?.isValid();if(!o&&!n)return;const s=this._getExtentKey(e,t);(i||s!==this._lastRequestedBounds)&&(this._lastRequestedBounds=s,this._debounceTimer&&window.clearTimeout(this._debounceTimer),this._debounceTimer=window.setTimeout(()=>{this._debounceTimer=void 0,!i&&this._hasUserInteracted&&this._initialFitDone||(this._performFitWithPolygons(e,t),this._initialFitDone=!0)},i?0:300))}_getExtentKey(e,t){const i=e.map(([e])=>e),o=e.map(([,e])=>e);if(t?.isValid()){const e=t.getSouthWest(),n=t.getNorthEast();i.push(e.lat,n.lat),o.push(e.lng,n.lng)}return[Math.min(...i),Math.min(...o),Math.max(...i),Math.max(...o)].join(",")}_performFitWithPolygons(e,t){const i=function(e){return void 0===e?[50,50]:"number"==typeof e?[e,e]:e}(this._config.fit_padding),o=this._config.fit_max_zoom??17;let n;n=t?.isValid()?L.latLngBounds(t.getSouthWest(),t.getNorthEast()):L.latLngBounds([]);for(const[t,i]of e)n.extend([t,i]);if(!n.isValid())return;const s=n.getNorthEast().distanceTo(n.getSouthWest())<1;this._programmaticFit=!0;const r=++this._fitToken,a=()=>{r===this._fitToken&&(this._programmaticFit=!1)};this._map.once("moveend",a),void 0!==this._programmaticFitTimer&&window.clearTimeout(this._programmaticFitTimer),this._programmaticFitTimer=window.setTimeout(()=>{this._programmaticFitTimer=void 0,a()},1e3);const c=this._config.default_zoom;if((this._config.auto_fit??xe)||void 0===c)if(s){const e=n.getCenter(),t=Math.min(this._config.default_zoom??10,o);this._map.setView(e,t,{animate:!0})}else{this._map.fitBounds(n,{padding:i,maxZoom:o,animate:!0})}else this._map.setView(n.getCenter(),c,{animate:!0})}_setupUserInteractionTracking(){this._map.on("dragstart",()=>{this._hasUserInteracted=!0}),this._map.on("zoomstart",()=>{this._programmaticFit||(this._hasUserInteracted=!0)})}resetUserInteraction(){this._hasUserInteracted=!1}destroy(){this._debounceTimer&&(window.clearTimeout(this._debounceTimer),this._debounceTimer=void 0),void 0!==this._programmaticFitTimer&&(window.clearTimeout(this._programmaticFitTimer),this._programmaticFitTimer=void 0),this._programmaticFit=!1,this.removeFitControl()}}function It(e){if(!Array.isArray(e))return[];const t=[];for(const i of e){if(!i||"object"!=typeof i)continue;const e=i,o=e.a??e.attributes,n=o?.latitude,s=o?.longitude,r="number"==typeof e.lu?new Date(1e3*e.lu):new Date(e.last_changed??e.last_updated??"");"number"==typeof n&&Number.isFinite(n)&&"number"==typeof s&&Number.isFinite(s)&&n>=-90&&n<=90&&s>=-180&&s<=180&&Number.isFinite(r.getTime())&&t.push({timestamp:r,latitude:n,longitude:s})}return t.sort((e,t)=>e.timestamp.getTime()-t.timestamp.getTime())}async function Pt(e,t,i){const o=new Date,n=new Date(o.getTime()-60*i*60*1e3),s=new Map;try{const i=await e.callWS({type:"history/history_during_period",start_time:n.toISOString(),end_time:o.toISOString(),entity_ids:t,minimal_response:!1,significant_changes_only:!1});for(const e of t)s.set(e,It(i?.[e]))}catch(e){console.warn(`Failed to fetch history for ${t.join(", ")}:`,e)}return s}function Nt(e,t){if(0===e.length)return[];const i=[];let o=[e[0]];for(let n=1;n<e.length;n++){(e[n].timestamp.getTime()-e[n-1].timestamp.getTime())/6e4>t?(o.length>1&&i.push(o),o=[e[n]]):o.push(e[n])}return o.length>1&&i.push(o),i}function Dt(e,t,i){const o=i.getTime()-t.getTime();if(0===o)return 1;return.8-.6*((i.getTime()-e.getTime())/o)}function Ot(e,t,i,o,n){if(t.length<2)return[];const s=[],r=new Date,a=new Date(r.getTime()-60*n*60*1e3),c=Math.max(1,Math.floor(t.length/10));for(let n=0;n<t.length-1;n+=c){const l=Math.min(n+c+1,t.length),d=t.slice(n,l);if(d.length<2)continue;const h=Dt(d[Math.floor(d.length/2)].timestamp,a,r),p=d.map(e=>[e.latitude,e.longitude]),u=L.polyline(p,{color:i,weight:o,opacity:h,lineCap:"round",lineJoin:"round"}).addTo(e);s.push(u)}return s}class Bt{constructor(e,t){this._polylines=new Map,this._lastFetch=0,this._cachedHistory=new Map,this._generation=0,this._pendingEntityIds=[],this._map=e,this._config=t}updateConfig(e){this._config=e}async updateTrails(e,t){this._pendingHass=e,this._pendingEntityIds=t;if(!(this._config.show_history??false))return void this.clear();const i=[...new Set((this._config.history_entities??t).filter(e=>ut(gt(e))))],o=this._config.hours_to_show??24,n=`${o}|${[...i].sort().join(",")}`,s=Date.now();if(n===this._signature){if(void 0===this._fetchedAt)return;if(s-this._fetchedAt<6e4)return}if(s-this._lastFetch<5e3)return n!==this._signature&&(this._generation++,this._signature=void 0,this._fetchedAt=void 0),void(void 0===this._fetchTimeout&&(this._fetchTimeout=window.setTimeout(()=>{this._fetchTimeout=void 0,this._pendingHass&&this.updateTrails(this._pendingHass,this._pendingEntityIds)},5e3)));this._lastFetch=s,this._fetchTimeout&&(window.clearTimeout(this._fetchTimeout),this._fetchTimeout=void 0);const r=++this._generation;this._signature=n,this._fetchedAt=void 0;const a=this._config.history_line_weight??3,c=new Set(i);for(const e of[...this._polylines.keys(),...this._cachedHistory.keys()])c.has(e)||this._removeTrail(e);for(let t=0;t<i.length;t+=10){const n=i.slice(t,t+10),s=await Pt(e,n,o);if(r!==this._generation)return;for(const e of n){const t=gt(e),i=ye[t]||"#888888",n=s.get(e)??[];if(n.length<2){this._removeTrail(e);continue}this._removeTrail(e),this._cachedHistory.set(e,{entityId:e,color:i,points:n});const r=Nt(n,30),c=[];for(const e of r){const t=Ot(this._map,e,i,a,o);c.push(...t)}this._polylines.set(e,c)}}r===this._generation&&(this._fetchedAt=Date.now())}_removeTrail(e){const t=this._polylines.get(e);if(t){for(const e of t)e.remove();this._polylines.delete(e)}this._cachedHistory.delete(e)}getTrailPositions(){const e=[];for(const t of this._cachedHistory.values())for(const i of t.points)e.push([i.latitude,i.longitude]);return e}get trailCount(){return this._polylines.size}clear(){this._generation++,this._signature=void 0,this._fetchedAt=void 0,this._fetchTimeout&&(window.clearTimeout(this._fetchTimeout),this._fetchTimeout=void 0);for(const e of[...this._polylines.keys()])this._removeTrail(e);this._polylines.clear(),this._cachedHistory.clear()}destroy(){this._pendingHass=void 0,this._pendingEntityIds=[],this.clear()}}function Rt(e,t){const i=t.attributes,o=i.latitude,n=i.longitude;if("number"!=typeof o||"number"!=typeof n||isNaN(o)||isNaN(n))return null;const s="string"==typeof i.alert_level?i.alert_level.toLowerCase():"",r=["extreme","severe","moderate","minor"].includes(s)?s:"unknown";return{id:e,headline:i.friendly_name||e,latitude:o,longitude:n,alert_level:r,alert_text:i.alert_text||"",event_type:i.event_type||"unknown",has_polygon:!!i.geojson||!!i.geometry,geometry_type:i.geometry_type,last_updated:t.last_updated||t.last_changed,external_link:i.external_link||i.link||i.url||void 0}}function Ht(e){const t=e.attributes;if(t.geojson){const e=t.geojson;if(Ut(e))return e}if(t.geometry){const e=t.geometry;if(Ut(e))return e}return null}function Ut(e){if(!e||"object"!=typeof e)return!1;const t=e;if("string"!=typeof t.type)return!1;if(!Array.isArray(t.coordinates))return!1;return 0!==t.coordinates.length&&["Polygon","MultiPolygon","Point"].includes(t.type)}function Ft(e,t){return{type:"Feature",geometry:t,properties:{id:e.id,headline:e.headline,alert_level:e.alert_level,event_type:e.event_type,alert_text:e.alert_text}}}function jt(e){const t=e.attributes,i=t.geojson||t.geometry;if(!i)return!1;const o=i.type||t.geometry_type;return"Polygon"===o||"MultiPolygon"===o||"GeometryCollection"===o}const Wt={unknown:-1,minor:0,moderate:1,severe:2,extreme:3};function Zt(e){return Wt[e]??Wt.unknown}class Gt{constructor(e,t){this._layers=new Map,this._incidents=new Map,this._incidentHashes=new Map,this._knownEntityIds=new Set,this._polygonsEnabled=!0,this._previousGeometries=new Map,this._activeTransitions=new Map,this._map=e,this._config=t}_hashIncident(e){return`${e.alert_level}|${e.headline}|${e.alert_text}|${e.last_updated}`}_animationsEnabled(){return this._config.animations_enabled??true}_getAnimationDuration(){return(this._config.animation_duration??2e3)/1e3+"s"}_geometryTransitionsEnabled(){return this._config.geometry_transitions??true}_getTransitionDurationMs(){return this._config.transition_duration??500}_hashGeometry(e){return JSON.stringify(e.coordinates)}_hasGeometryChanged(e,t){const i=this._previousGeometries.get(e);return!!i&&this._hashGeometry(i)!==this._hashGeometry(t)}_interpolateCoordinates(e,t,i){const o=Math.max(e.length,t.length),n=this._resampleCoordinates(e,o),s=this._resampleCoordinates(t,o);return n.map((e,t)=>{const o=s[t];return[e[0]+(o[0]-e[0])*i,e[1]+(o[1]-e[1])*i]})}_resampleCoordinates(e,t){if(0===e.length)return[];if(e.length===t)return e;if(1===e.length)return Array(t).fill(e[0]);const i=[],o=e.length-1;for(let n=0;n<t;n++){const s=n/(t-1)*o,r=Math.floor(s),a=s-r;if(r>=o)i.push(e[o]);else{const t=e[r],o=e[r+1];i.push([t[0]+(o[0]-t[0])*a,t[1]+(o[1]-t[1])*a])}}return i}_interpolateGeometry(e,t,i){if(e.type!==t.type)return i<.5?e:t;if("Polygon"===e.type&&"Polygon"===t.type){const o=e.coordinates,n=t.coordinates,s=Math.max(o.length,n.length),r=[];for(let e=0;e<s;e++){r.push(this._interpolateCoordinates(o[e]||o[0]||[],n[e]||n[0]||[],i))}return{type:"Polygon",coordinates:r}}if("MultiPolygon"===e.type&&"MultiPolygon"===t.type){const o=e.coordinates,n=t.coordinates,s=Math.max(o.length,n.length),r=[];for(let e=0;e<s;e++){const t=o[e]||o[0]||[[]],s=n[e]||n[0]||[[]],a=Math.max(t.length,s.length),c=[];for(let e=0;e<a;e++){c.push(this._interpolateCoordinates(t[e]||t[0]||[],s[e]||s[0]||[],i))}r.push(c)}return{type:"MultiPolygon",coordinates:r}}return i<.5?e:t}_animateGeometryTransition(e,t,i,o,n){const s=this._activeTransitions.get(e);s&&cancelAnimationFrame(s);const r=this._getTransitionDurationMs(),a=performance.now(),c=this._layers.get(e);if(!c)return;const l=s=>{const d=Math.min((s-a)/r,1),h=1-Math.pow(1-d,3),p=this._interpolateGeometry(i,o,h),u=Ft(t,p);try{c.clearLayers(),c.addData(u),c.setStyle(n)}catch(t){return console.error("ABC Emergency Map: Error animating GeoJSON layer:",t),void this._removeIncidentPolygon(e)}if(d<1){const t=requestAnimationFrame(l);this._activeTransitions.set(e,t)}else this._activeTransitions.delete(e),this._previousGeometries.set(e,o)},d=requestAnimationFrame(l);this._activeTransitions.set(e,d)}setPolygonsEnabled(e){if(this._polygonsEnabled=e,!e)for(const e of[...this._layers.keys()])this._removeIncidentPolygon(e)}updateConfig(e){this._config=e}updatePolygonsForEntities(e,t){const i=new Set(t);if(!this._polygonsEnabled)return;for(const e of[...this._layers.keys()])i.has(e)||(this._removeIncidentPolygon(e),this._incidents.delete(e));const o=[];for(const i of t){const t=e.states[i];if(!t||!jt(t)||!Ee(t.attributes.geojson||t.attributes.geometry)){this._removeIncidentPolygon(i);continue}const n=Rt(i,t);if(!n){this._removeIncidentPolygon(i);continue}const s=Ht(t);if(!s){this._removeIncidentPolygon(i);continue}const r=!this._knownEntityIds.has(i),a=this._hashIncident(n),c=this._incidentHashes.get(i),l=!r&&c!==a;this._incidents.set(i,n),this._incidentHashes.set(i,a),this._knownEntityIds.add(i),o.push({entityId:i,entity:t,incident:n,geometry:s,isNew:r,isUpdated:l})}o.sort((e,t)=>Zt(e.incident.alert_level)-Zt(t.incident.alert_level));const n=e=>!this._layers.has(e.entityId)||e.isNew||e.isUpdated||this._hasGeometryChanged(e.entityId,e.geometry);if(!o.some(n))return;const s=new Map;for(const e of o){if(!n(e))continue;const t=this._layers.get(e.entityId);if(t){const i=this._openPopupLatLng(t);i&&s.set(e.entityId,i),t.remove(),this._layers.delete(e.entityId)}}for(const e of o)n(e)&&this._updatePolygonLayer(e.entityId,e.incident,e.geometry,e.isNew,e.isUpdated);for(const[e,t]of s){const i=this._layers.get(e);i&&this._reopenPopup(i,t)}for(const e of o){const t=this._layers.get(e.entityId);t?.bringToFront?.()}}_openPopupLatLng(e){let t=null;return e.eachLayer?.(e=>{!t&&e.isPopupOpen?.()&&(t=e.getPopup?.()?.getLatLng?.()??null)}),t}_reopenPopup(e,t){e.eachLayer?.(e=>{e.openPopup?.(t)})}_removeIncidentPolygon(e){const t=this._layers.get(e);t&&(t.remove(),this._layers.delete(e));const i=this._activeTransitions.get(e);void 0!==i&&(cancelAnimationFrame(i),this._activeTransitions.delete(e)),this._previousGeometries.delete(e),this._incidentHashes.delete(e)}_updatePolygonLayer(e,t,i,o=!1,n=!1){const s=this._layers.get(e),r=Ft(t,i),a=function(e,t){const i=we(e,t);return{color:i,weight:2,opacity:.8,fillColor:i,fillOpacity:.35}}(t.alert_level,this._config),c=this._hasGeometryChanged(e,i),l=this._previousGeometries.get(e);if(s)if(c&&l&&this._geometryTransitionsEnabled()&&"Point"!==i.type)this._animateGeometryTransition(e,t,l,i,a),n&&this._applyAnimation(s,t,"updated");else{try{s.clearLayers(),s.addData(r),s.setStyle(a)}catch(t){return console.error("ABC Emergency Map: Error updating GeoJSON layer:",t),void this._removeIncidentPolygon(e)}this._previousGeometries.set(e,i),n&&this._applyAnimation(s,t,"updated")}else try{const n=L.geoJSON(r,{style:()=>a,onEachFeature:(e,i)=>{this._bindPopup(i,t)}}).addTo(this._map);this._layers.set(e,n),this._previousGeometries.set(e,i),o&&this._applyAnimation(n,t,"new")}catch(t){console.error("ABC Emergency Map: Error creating GeoJSON layer:",t),this._removeIncidentPolygon(e)}if("extreme"===t.alert_level){const i=this._layers.get(e);i&&this._applyAnimation(i,t,"extreme")}}_bindPopup(e,t){const i=we(t.alert_level,this._config),o=this._getAlertLabel(t.alert_level),n=function(e){if(!e)return"";const t=new Date(e);if(isNaN(t.getTime()))return"";const i=(new Date).getTime()-t.getTime(),o=Math.floor(i/6e4),n=Math.floor(i/36e5),s=Math.floor(i/864e5);return o<1?"Just now":1===o?"1 min ago":o<60?`${o} mins ago`:1===n?"1 hour ago":n<24?`${n} hours ago`:1===s?"1 day ago":`${s} days ago`}(t.last_updated),s=`incident-popup-${t.id.replace(/[^a-zA-Z0-9]/g,"-")}`,r=document.createElement("article");r.className="incident-popup",r.style.overflowWrap="anywhere",r.style.wordBreak="break-word",r.setAttribute("role","dialog"),r.setAttribute("aria-labelledby",`${s}-title`);const a=document.createElement("header");a.className="incident-popup-header",a.style.borderLeft=`4px solid ${i}`,a.style.paddingLeft="8px";const c=document.createElement("h3");c.id=`${s}-title`,c.className="incident-popup-title",c.textContent=t.headline,a.appendChild(c),r.appendChild(a);const l=document.createElement("div");l.className="incident-popup-body";const d=document.createElement("div");d.className="incident-alert-badge",d.style.background=i,d.style.color=this._getContrastColor(i),d.setAttribute("role","status"),d.setAttribute("aria-label",`Alert level: ${o}`);const h=document.createElement("span");if(h.setAttribute("aria-hidden","true"),h.textContent=o,d.appendChild(h),l.appendChild(d),t.event_type&&"unknown"!==t.event_type&&l.appendChild(this._createRow("Type:",t.event_type)),n&&l.appendChild(this._createRow("Updated:",n)),t.alert_text){const e=document.createElement("div");e.className="incident-popup-advice",e.textContent=t.alert_text,l.appendChild(e)}const p=ot(t.external_link);if(p){const e=document.createElement("div");e.className="incident-popup-link";const t=document.createElement("a");t.href=p,t.target="_blank",t.rel="noopener noreferrer",t.textContent="More Info →",e.appendChild(t),l.appendChild(e)}r.appendChild(l),e.on?.("popupopen",e=>this._clearControlColumn(e.popup)),e.bindPopup(r,{maxWidth:260,minWidth:200,className:"incident-popup-container",keepInView:!0,...lt(this._map)})}_clearControlColumn(e){dt(this._map,e)}_createRow(e,t){const i=document.createElement("div");i.className="incident-popup-row";const o=document.createElement("span");return o.className="incident-popup-label",o.textContent=e,i.appendChild(o),i.appendChild(document.createTextNode(" ")),i.appendChild(document.createTextNode(t)),i}_getContrastColor(e){const t=e.replace("#","");return(.299*parseInt(t.substring(0,2),16)+.587*parseInt(t.substring(2,4),16)+.114*parseInt(t.substring(4,6),16))/255>.5?"#000000":"#ffffff"}_getAlertLabel(e){return{extreme:"Emergency Warning",severe:"Watch and Act",moderate:"Advice",minor:"Information",unknown:"Severity unknown"}[e]||"Severity unknown"}_applyAnimation(e,t,i){this._animationsEnabled()&&e.eachLayer(e=>{const o=e.getElement?.();o&&this._applyAnimationToElement(o,t,i)})}_applyAnimationToElement(e,t,i){const o=we(t.alert_level,this._config);switch(e.style.setProperty("--incident-glow-color",`${o}80`),e.style.setProperty("--incident-animation-duration",this._getAnimationDuration()),e.classList.remove("incident-layer-new","incident-layer-updated","incident-layer-extreme"),i){case"new":e.classList.add("incident-layer-new");break;case"updated":e.classList.add("incident-layer-updated");break;case"extreme":e.classList.add("incident-layer-extreme")}}getPolygonBounds(){if(0===this._layers.size)return null;let e=null;for(const t of this._layers.values()){const i=t.getBounds();i.isValid()&&(e?e.extend(i):e=i)}return e}getIncidentPositions(){const e=[];for(const t of this._incidents.values())e.push([t.latitude,t.longitude]);return e}get polygonCount(){return this._layers.size}openPolygonPopup(e){const t=this._layers.get(e);return!!t&&(t.eachLayer?.(e=>{e.openPopup?.()}),!0)}isPolygonDrawn(e){return this._layers.has(e)}get incidentCount(){return this._incidents.size}clear(){for(const e of this._activeTransitions.values())cancelAnimationFrame(e);this._activeTransitions.clear();for(const e of this._layers.values())e.remove();this._layers.clear(),this._incidents.clear(),this._incidentHashes.clear(),this._knownEntityIds.clear(),this._previousGeometries.clear()}destroy(){this.clear()}}class Vt{constructor(e=Date.now){this._now=e,this._hasBaseline=!1,this._known=new Set,this._firstSeen=new Map}update(e){const t=new Set(e),i=this._now();if(this._hasBaseline)for(const e of t)this._known.has(e)||(this._known.add(e),this._firstSeen.set(e,i));else this._hasBaseline=!0,this._known=t;let o=0;for(const e of t){const t=this._firstSeen.get(e);void 0!==t&&i-t<=3e5&&o++}return{count:t.size,newCount:o}}}const qt=["top-left","top-right","bottom-left","bottom-right"];const Kt=2;let Jt=class{constructor(e){}get _$AU(){return this._$AM._$AU}_$AT(e,t,i){this._$Ct=e,this._$AM=t,this._$Ci=i}_$AS(e,t){return this.update(e,t)}update(e,t){return this.render(...t)}};const{I:Yt}=se,Qt=e=>e,Xt=()=>document.createComment(""),ei=(e,t,i)=>{const o=e._$AA.parentNode,n=void 0===t?e._$AB:t._$AA;if(void 0===i){const t=o.insertBefore(Xt(),n),s=o.insertBefore(Xt(),n);i=new Yt(t,s,e,e.options)}else{const t=i._$AB.nextSibling,s=i._$AM,r=s!==e;if(r){let t;i._$AQ?.(e),i._$AM=e,void 0!==i._$AP&&(t=e._$AU)!==s._$AU&&i._$AP(t)}if(t!==n||r){let e=i._$AA;for(;e!==t;){const t=Qt(e).nextSibling;Qt(o).insertBefore(e,n),e=t}}}return i},ti=(e,t,i=e)=>(e._$AI(t,i),e),ii={},oi=(e,t=ii)=>e._$AH=t,ni=e=>{e._$AR(),e._$AA.remove()},si=(e,t,i)=>{const o=new Map;for(let n=t;n<=i;n++)o.set(e[n],n);return o},ri=(e=>(...t)=>({_$litDirective$:e,values:t}))(class extends Jt{constructor(e){if(super(e),e.type!==Kt)throw Error("repeat() can only be used in text expressions")}dt(e,t,i){let o;void 0===i?i=t:void 0!==t&&(o=t);const n=[],s=[];let r=0;for(const t of e)n[r]=o?o(t,r):r,s[r]=i(t,r),r++;return{values:s,keys:n}}render(e,t,i){return this.dt(e,t,i).values}update(e,[t,i,o]){const n=(e=>e._$AH)(e),{values:s,keys:r}=this.dt(t,i,o);if(!Array.isArray(n))return this.ut=r,s;const a=this.ut??=[],c=[];let l,d,h=0,p=n.length-1,u=0,g=s.length-1;for(;h<=p&&u<=g;)if(null===n[h])h++;else if(null===n[p])p--;else if(a[h]===r[u])c[u]=ti(n[h],s[u]),h++,u++;else if(a[p]===r[g])c[g]=ti(n[p],s[g]),p--,g--;else if(a[h]===r[g])c[g]=ti(n[h],s[g]),ei(e,c[g+1],n[h]),h++,g--;else if(a[p]===r[u])c[u]=ti(n[p],s[u]),ei(e,n[h],n[p]),p--,u++;else if(void 0===l&&(l=si(r,u,g),d=si(a,h,p)),l.has(a[h]))if(l.has(a[p])){const t=d.get(r[u]),i=void 0!==t?n[t]:null;if(null===i){const t=ei(e,n[h]);ti(t,s[u]),c[u]=t}else c[u]=ti(i,s[u]),ei(e,n[h],i),n[t]=null;u++}else ni(n[p]),p--;else ni(n[h]),h++;for(;u<=g;){const t=ei(e,c[g+1]);ti(t,s[u]),c[u++]=t}for(;h<=p;){const e=n[h++];null!==e&&ni(e)}return this.ut=r,oi(e,c),Z}}),ai={unknown:-1,minor:0,moderate:1,severe:2,extreme:3},ci={unknown:"Unknown",minor:"Minor",moderate:"Moderate",severe:"Severe",extreme:"Extreme"},li=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];function di(e){return!0===e.show_incident_list}function hi(e,t){const i=[];for(const o of new Set(t)){const t=e.states[o];if(!t)continue;const{latitude:n,longitude:s,alert_level:r,friendly_name:a}=t.attributes;if("number"!=typeof n||"number"!=typeof s)continue;const c="string"==typeof r?r.toLowerCase():"",l="extreme"===c||"severe"===c||"moderate"===c||"minor"===c?c:"unknown";i.push({id:o,headline:"string"==typeof a&&a?a:o,severity:l,severityText:ci[l],updated:t.last_updated||t.last_changed})}return function(e){return[...e].sort((e,t)=>{const i=ai[t.severity]-ai[e.severity];return 0!==i?i:e.id<t.id?-1:e.id>t.id?1:0})}(i)}function pi(e,t,i,o=!1){return di(e)?0===t.length?W`<div class="incident-list-empty" data-incident-list>No incidents to list.</div>`:W`
    <ul class="incident-list" data-incident-list aria-label="Incidents">
      ${ri(t,e=>e.id,e=>W`
          <li>
            <button
              type="button"
              class="incident-row"
              data-incident-id=${e.id}
              @click=${()=>i(e.id)}
            >
              <span class="incident-row-severity">${e.severityText}</span>
              <span class="incident-row-headline">${e.headline}</span>
              ${e.updated?W`<time class="incident-row-time" datetime=${e.updated}>${function(e){const t=Date.parse(e);if(Number.isNaN(t))return e;const i=new Date(t);return`${String(i.getUTCHours()).padStart(2,"0")}:${String(i.getUTCMinutes()).padStart(2,"0")} ${i.getUTCDate()} ${li[i.getUTCMonth()]} ${i.getUTCFullYear()}`}(e.updated)}</time>`:G}
            </button>
          </li>
        `)}
    </ul>
    ${o?W`<div class="incident-list-more">More incidents below</div>`:G}
  `:G}const ui=["entity_ids","containing_entity_ids"];class gi{constructor(e,t,i=!0){this.configured=new Set,this.sources=new Set,this.members=new Map,this.zones=new Set,this.pending=new Set,this.changedSources=new Set,this.pendingRelevant=!1,this.changedZoneIds=new Set,this.zonesEnabled=i;for(const t of e)this.configured.add(t);for(const e of t)this.sources.add(e)}setZonesEnabled(e){this.zonesEnabled=e,e||this.zones.clear()}seedSource(e,t){this.sources.has(e)&&!this.changedSources.has(e)&&this.members.set(e,this.readMembers(t))}seedZone(e){this.zonesEnabled&&e.startsWith("zone.")&&!this.changedZoneIds.has(e)&&this.zones.add(e)}clearZones(){this.zones.clear(),this.zonesEnabled=!1}handle(e){const t=e.data?.entity_id;if(t){if(this.sources.has(t)){const i=this.members.get(t)??new Set,o=this.readMembers(e.data?.new_state?.attributes);this.members.set(t,o),this.changedSources.add(t),this.pending.add(t),this.pendingRelevant=!0;for(const e of i)this.pending.add(e);for(const e of o)this.pending.add(e);return}if(t.startsWith("zone.")){if(!this.zonesEnabled)return;return this.changedZoneIds.add(t),null===e.data?.new_state?this.zones.delete(t):this.zones.add(t),this.pending.add(t),void(this.pendingRelevant=!0)}this.isRelevant(t)&&this.pending.add(t)}}isRelevant(e){if(this.configured.has(e)||this.sources.has(e)||this.zones.has(e))return!0;for(const t of this.members.values())if(t.has(e))return!0;return!1}consume(){const e=this.pendingRelevant||this.pending.size>0;return this.pending.clear(),this.changedSources.clear(),this.pendingRelevant=!1,e}getZoneIds(){return this.zones}readMembers(e){const t=new Set;for(const i of ui){const o=e?.[i];if(Array.isArray(o))for(const e of o)"string"==typeof e&&t.add(e)}return t}}class mi{constructor(){this.generation=0}start(e,t,i){const o=++this.generation;this.unsubscribe?.(),this.unsubscribe=void 0,e(e=>{this.generation===o&&t(e)}).then(e=>{this.generation===o?(this.unsubscribe=e,i?.()):e()}).catch(()=>{})}stop(){this.generation++;const e=this.unsubscribe;this.unsubscribe=void 0,e&&e()}}class _i{constructor(e){this.pending=!1,this.visible=e}setVisible(e){this.visible=e}request(){return!!this.visible||(this.pending=!0,!1)}takePending(){const e=this.pending;return this.pending=!1,e}}const fi=[{value:"osm",label:"OpenStreetMap"},{value:"cartodb",label:"CartoDB"},{value:"mapbox",label:"Mapbox (requires API key)"},{value:"custom",label:"Custom URL"}],yi=[{value:"auto",label:"Auto (from Home Assistant)"},{value:"light",label:"Always Light"},{value:"dark",label:"Always Dark"}],vi=[{value:"australian",label:"Australian Warning System (Default)"},{value:"us_nws",label:"US National Weather Service"},{value:"eu_meteo",label:"European Meteorological"},{value:"high_contrast",label:"High Contrast (Accessibility)"},{value:"custom",label:"Custom Colors"}],bi=[{level:"extreme",label:"Emergency Warning"},{level:"severe",label:"Watch and Act"},{level:"moderate",label:"Advice"},{level:"minor",label:"Information"}];let wi=class extends ce{constructor(){super(...arguments),this._nativeSourceSubscription=new At}static{this.styles=r`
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
  `}setConfig(e){this._config=e}disconnectedCallback(){super.disconnectedCallback(),this._nativeSourceSubscription.stop(),this._nativeSourceIndex=void 0}connectedCallback(){super.connectedCallback(),this._ensureNativeSourceSubscription()}render(){return this.hass&&this._config?W`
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
              @closed=${e=>e.stopPropagation()}
            >
              ${fi.map(e=>W`
                  <mwc-list-item .value=${e.value}>
                    ${e.label}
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
              @closed=${e=>e.stopPropagation()}
            >
              ${yi.map(e=>W`
                  <mwc-list-item .value=${e.value}>
                    ${e.label}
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
              @closed=${e=>e.stopPropagation()}
            >
              ${vi.map(e=>W`
                  <mwc-list-item .value=${e.value}>
                    ${e.label}
                  </mwc-list-item>
                `)}
            </ha-select>
          </div>

          ${"custom"===this._getEffectivePreset()?this._renderCustomColors():G}

          <!-- Color Preview -->
          <div class="color-preview-row">
            ${bi.map(({level:e,label:t})=>{const i=this._getEffectiveColor(e),o=this._getContrastColor(i);return W`
                <div
                  class="color-preview-swatch"
                  style="background: ${i}; color: ${o};"
                  title="${t}"
                >
                  ${e.charAt(0).toUpperCase()}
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
              ${0===this._getNativeSourceOptions().length?W`<div class="help-text">No native source values are available yet.</div>`:this._getNativeSourceOptions().map(({source:e,entityCount:t})=>W`
                    <label class="source-option">
                      <input
                        type="checkbox"
                        aria-describedby="native-source-help"
                        .checked=${(this._config?.native_geo_location_sources??[]).includes(e)}
                        @change=${t=>this._nativeGeoLocationSourceChanged(t,e)}
                      />
                      <span>${e} (${t} entities)</span>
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
    `:W``}_renderToggle(e,t,i,o){return W`
      <div class="toggle-row">
        <div>
          <div class="toggle-label">${e}</div>
          <div class="toggle-description">${t}</div>
        </div>
        <ha-switch
          aria-label="${e}"
          .checked=${o}
          @change=${e=>this._toggleChanged(e,i)}
        ></ha-switch>
      </div>
    `}_renderSlider(e,t,i,o,n){return W`
      <div class="slider-row">
        <div class="slider-header">
          <span class="slider-label">${e}</span>
          <span class="slider-value">${i}</span>
        </div>
        <ha-slider
          .label=${e}
          .value=${i}
          .min=${o}
          .max=${n}
          .step=${1}
          pin
          @change=${e=>this._sliderChanged(e,t)}
        ></ha-slider>
      </div>
    `}_renderOptionalSlider(e,t,i,o,n,s){const r=o??0,a=0===r?"Always":String(r);return W`
      <div class="slider-row">
        <div class="slider-header">
          <div>
            <span class="slider-label">${e}</span>
            <div class="toggle-description">${t}</div>
          </div>
          <span class="slider-value">${a}</span>
        </div>
        <ha-slider
          .label=${e}
          .value=${r}
          .min=${n}
          .max=${s}
          .step=${1}
          pin
          @change=${e=>this._optionalSliderChanged(e,i)}
        ></ha-slider>
      </div>
    `}_renderConfigWarnings(){if(!this._config)return G;const e=Ce(this._config);return 0===e.length?G:W`
      ${e.map(e=>W`
          <div class="config-warning severity-${e.severity}">
            <div class="config-warning-message">${e.message}</div>
            ${e.suggestion?W`<div class="config-warning-suggestion">
                  ${e.suggestion}
                </div>`:G}
          </div>
        `)}
    `}_optionalSliderChanged(e,t){const i=Number(e.target.value);this._updateConfig({[t]:0===i?void 0:i})}_renderNumberInputWithUnit(e,t,i,o,n,s,r,a=100){return W`
      <div class="form-row">
        <div class="input-header">
          <span class="input-label">${e}</span>
          <div class="toggle-description">${t}</div>
        </div>
        <div class="input-with-unit">
          <ha-textfield
            type="number"
            .value=${String(o??"")}
            .min=${String(s)}
            .max=${String(r)}
            .step=${String(a)}
            @change=${e=>this._numberInputChanged(e,i)}
            placeholder="Disabled"
          ></ha-textfield>
          <span class="unit-label">${n}</span>
        </div>
      </div>
    `}_numberInputChanged(e,t){const i=e.target.value.trim();if(""===i||"0"===i)this._updateConfig({[t]:void 0});else{const e=Number(i);!isNaN(e)&&e>0&&this._updateConfig({[t]:e})}}_valueChanged(e){const t=e.target,i=t.configKey,o=t.value;i&&this._updateConfig({[i]:o||void 0})}_entityChanged(e){this._updateConfig({entity:e.detail.value||void 0})}_tileProviderChanged(e){this._updateConfig({tile_provider:e.target.value})}_normalizeDarkMode(e){return void 0===e?"auto":"boolean"==typeof e?e?"dark":"light":e}_darkModeChanged(e){this._updateConfig({dark_mode:e.target.value})}_toggleChanged(e,t){const i=e.target;this._updateConfig({[t]:i.checked})}_sliderChanged(e,t){const i=e.target;this._updateConfig({[t]:Number(i.value)})}_ensureNativeSourceSubscription(){this.hass?.connection&&(this._nativeSourceIndex||(this._nativeSourceIndex=new ft(this.hass.states)),this._nativeSourceSubscription.start(this.hass.connection,e=>{const t=e.data?.entity_id;t&&(this._nativeSourceIndex?.apply({entity_id:t,new_state:e.data?.new_state??null}),t.startsWith("geo_location.")&&this.requestUpdate())}))}_getNativeSourceOptions(){if(!this.hass?.states)return[];this._ensureNativeSourceSubscription();const e=new Map;for(const t of this._nativeSourceIndex?.getSourceNames()??[])e.set(t,this._nativeSourceIndex?.getEntityIds([t]).length??0);return[...e.entries()].map(([e,t])=>({source:e,entityCount:t})).sort((e,t)=>e.source.localeCompare(t.source))}_nativeGeoLocationSourceChanged(e,t){const i=e.currentTarget.checked,o=new Set(this._config?.native_geo_location_sources??[]);i?o.add(t):o.delete(t),this._updateConfig({native_geo_location_sources:o.size?[...o]:void 0})}_geoLocationSourcesChanged(e){const t=e.target.value.trim();if(!t)return void this._updateConfig({geo_location_sources:void 0});const i=t.split(",").map(e=>e.trim()).filter(e=>e.length>0);this._updateConfig({geo_location_sources:i.length>0?i:void 0})}_getEffectivePreset(){return this._config?.alert_colors&&Object.keys(this._config.alert_colors).length>0?"custom":this._config?.alert_color_preset||"australian"}_getEffectiveColor(e){if(this._config?.alert_colors?.[e])return this._config.alert_colors[e];const t=this._config?.alert_color_preset||"australian";return be[t]?.[e]||ve[e]}_getContrastColor(e){const t=e.replace("#","");return(.299*parseInt(t.substring(0,2),16)+.587*parseInt(t.substring(2,4),16)+.114*parseInt(t.substring(4,6),16))/255>.5?"#000000":"#ffffff"}_alertColorPresetChanged(e){const t=e.target.value;if("custom"===t){const e={};for(const{level:t}of bi)e[t]=this._getEffectiveColor(t);this._updateConfig({alert_color_preset:void 0,alert_colors:e})}else this._updateConfig({alert_color_preset:t,alert_colors:void 0})}_renderCustomColors(){return W`
      <div class="form-row">
        ${bi.map(({level:e,label:t})=>{const i=this._config?.alert_colors?.[e]||ve[e];return W`
            <div class="color-row">
              <input
                type="color"
                class="color-picker"
                .value=${i}
                @input=${t=>this._customColorChanged(t,e)}
              />
              <span class="color-label">${t}</span>
              <input
                type="text"
                class="color-input"
                .value=${i}
                @input=${t=>this._customColorTextChanged(t,e)}
                placeholder="#000000"
              />
            </div>
          `})}
      </div>
    `}_customColorChanged(e,t){this._updateAlertColor(t,e.target.value)}_customColorTextChanged(e,t){const i=e.target.value.trim();/^#[0-9A-Fa-f]{6}$/.test(i)&&this._updateAlertColor(t,i)}_updateAlertColor(e,t){this._updateConfig({alert_colors:{...this._config?.alert_colors||{},[e]:t}})}_updateConfig(e){if(!this._config)return;const t={...this._config,...e};this._config=t;const i=new CustomEvent("config-changed",{detail:{config:t},bubbles:!0,composed:!0});this.dispatchEvent(i)}};e([ue({attribute:!1})],wi.prototype,"hass",void 0),e([ge()],wi.prototype,"_config",void 0),wi=e([de("abc-emergency-map-card-editor")],wi);const xi=[-25.2744,133.7751];let Ci=class extends ce{constructor(){super(...arguments),this._loadingState="loading",this._currentDarkMode=!1,this._badgeTracker=new Vt,this._badgeState={count:0,newCount:0},this._incidentRows=[],this._incidentOverflow=!1,this._nativeSourceSubscription=new At,this._visibilityGate=new _i(!0),this._zoomListenerAttached=!1,this._previousMarkerCount=0,this._previousMarkersVisible=!0,this._stateEventSubscription=new mi}static{this.styles=me}setConfig(e){if(!e)throw new Error("Invalid configuration");Ce(e).forEach(e=>{const t="ABC Emergency Map: Config";"warning"===e.severity?(console.warn(`${t} Warning - ${e.message}`),e.suggestion&&console.warn(`${t} Suggestion - ${e.suggestion}`)):(console.info(`${t} Info - ${e.message}`),e.suggestion&&console.info(`${t} Suggestion - ${e.suggestion}`))}),this._config={title:"ABC Emergency Map",default_zoom:10,hours_to_show:24,dark_mode:_e,show_warning_levels:!0,...e},this._map&&(this._reconcileZoomListener(),this._updateTileLayer()),this._map&&this.hass&&(this._configureStateTracker(this.hass),this._updateMapData())}_reconcileZoomListener(){if(!this._map)return;const e=void 0!==this._config?.marker_min_zoom;e&&!this._zoomListenerAttached?(this._boundZoomHandler=()=>this._updateMarkerZoomVisibility(),this._map.on("zoomend",this._boundZoomHandler),this._zoomListenerAttached=!0,this._updateMarkerZoomVisibility()):!e&&this._zoomListenerAttached&&this._boundZoomHandler&&(this._map.off("zoomend",this._boundZoomHandler),this._boundZoomHandler=void 0,this._zoomListenerAttached=!1,this._markerManager?.setZoomVisibility(!0),this._previousMarkersVisible=!0)}render(){if(!this._config)return W`<ha-card>Invalid configuration</ha-card>`;return W`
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
        <div
          class="map-wrapper"
          role="region"
          aria-label="${this._config.title||"Map"}"
        >
          ${this._renderMapContent()}
          ${this._renderBadge()}
        </div>
        ${pi(this._config,this._incidentRows,e=>this._selectIncident(e),this._incidentOverflow)}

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
    `}_handleSkipLink(e){e.preventDefault();const t=this.shadowRoot?.getElementById("map-content-end");t&&t.focus()}_selectIncident(e){this._listOpenerId=e,this._markerManager?.openMarkerPopup(e)||this._incidentManager?.openPolygonPopup(e)}_restoreListFocus(){const e=this._listOpenerId;if(this._listOpenerId=void 0,!e)return;const t=this.shadowRoot?.querySelector(`[data-incident-id="${CSS.escape(e)}"]`);t?.focus()}_renderBadge(){if(!(this._config?.show_badge??true)||0===this._badgeState.count)return"";const e=this._config?.show_new_indicator??true,t=(i=this._config?.badge_position,qt.includes(i)?i:"top-right");var i;const o=function(e,t){const i=t&&e.newCount>0?`+${e.newCount} new`:null;return{count:String(e.count),newText:i}}(this._badgeState,e);return W`
      <div
        class="incident-badge badge-${t}"
        role="status"
        aria-label="${o.newText?`${o.count} incidents, ${o.newText}`:`${o.count} incidents`}"
      >
        <span class="badge-count" aria-hidden="true">${o.count}</span>
        ${o.newText?W`<span class="badge-new" aria-hidden="true">${o.newText}</span>`:""}
      </div>
    `}_renderMapContent(){const e=Te();switch(this._loadingState){case"loading":return W`
          <div class="loading-container" role="status" aria-label="Loading map">
            <ha-circular-progress indeterminate></ha-circular-progress>
            <div class="loading-text">
              Loading map${e?" (Cast mode)":""}...
            </div>
          </div>
        `;case"error":return W`
          <div class="error-container" role="alert">
            <ha-icon icon="mdi:alert-circle" aria-hidden="true"></ha-icon>
            <div class="error-text">
              ${this._errorMessage||"Failed to load map"}
            </div>
            ${e?W`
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
        `}}_handleMapKeydown(e){if(!this._map)return;const t=100;switch(e.key){case"ArrowUp":e.preventDefault(),this._map.panBy([0,-100]);break;case"ArrowDown":e.preventDefault(),this._map.panBy([0,t]);break;case"ArrowLeft":e.preventDefault(),this._map.panBy([-100,0]);break;case"ArrowRight":e.preventDefault(),this._map.panBy([t,0]);break;case"+":case"=":e.preventDefault(),this._map.zoomIn(1);break;case"-":case"_":e.preventDefault(),this._map.zoomOut(1);break;case"Home":if(e.preventDefault(),this._boundsManager){const e=[];this._markerManager&&e.push(...this._markerManager.getMarkerPositions()),this._zoneManager&&e.push(...this._zoneManager.getZonePositions()),this._incidentManager&&e.push(...this._incidentManager.getIncidentPositions()),this._boundsManager.fitToPositions(e,!0)}}}_measureIncidentOverflow(){const e=this.renderRoot?.querySelector("ul.incident-list"),t=!!e&&e.scrollHeight>e.clientHeight;t!==this._incidentOverflow&&(this._incidentOverflow=t)}_measureListOverflow(){this._measureIncidentOverflow()}async firstUpdated(e){super.firstUpdated(e),await this._initializeMap()}updated(e){if(super.updated(e),this._measureListOverflow(),e.has("hass")&&this.hass){const t=e.get("hass");this._stateEventConnection!==this.hass.connection&&this._configureStateTracker(this.hass),this._ensureNativeSourceSubscription();const i=this._stateTracker?.consume()??!t;this._isDarkMode()!==this._currentDarkMode&&(this._checkThemeChange(),this._updateTileLayer()),i&&this._visibilityGate.request()&&this._updateMapData()}}_observeVisibility(){this._visibilityObserver||"undefined"==typeof IntersectionObserver||(this._visibilityObserver=new IntersectionObserver(e=>{const t=e.some(e=>e.isIntersecting);this._visibilityGate.setVisible(t),t&&this._map&&this._visibilityGate.takePending()&&this._updateMapData()}),this._visibilityObserver.observe(this))}_unobserveVisibility(){this._visibilityObserver?.disconnect(),this._visibilityObserver=void 0,this._visibilityGate.setVisible(!0),this._visibilityGate.takePending()}_configureStateTracker(e){if(!this._config)return;this._stateEventSubscription.stop(),this._stateEventConnection=e.connection;const t=new gi([...this._config.entity?[this._config.entity]:[],...this._config.entities??[]],this._config.geo_location_sources??[],!1!==this._config.show_zones);this._stateTracker=t,this._stateEventSubscription.start(t=>e.connection.subscribeEvents(t,"state_changed"),e=>t.handle(e),()=>{if(!1!==this._config?.show_zones)for(const i of Object.keys(e.states))i.startsWith("zone.")&&t.seedZone(i);for(const i of this._config?.geo_location_sources??[])t.seedSource(i,e.states[i]?.attributes)})}_ensureNativeSourceSubscription(){this.hass?.connection&&(this._nativeSourceIndex||(this._nativeSourceIndex=new ft(this.hass.states)),this._nativeSourceSubscription.start(this.hass.connection,e=>{const t=e.data?.entity_id;t&&(this._nativeSourceIndex?.apply({entity_id:t,new_state:e.data?.new_state??null}),t.startsWith("geo_location.")&&this._visibilityGate.request()&&this._map&&(this._visibilityGate.takePending(),this._updateMapData()))}))}_checkThemeChange(){const e=this._isDarkMode();e!==this._currentDarkMode&&(this._currentDarkMode=e,this._currentTileConfig=void 0)}disconnectedCallback(){super.disconnectedCallback(),this._removeThemeListener(),this._stateEventSubscription.stop(),this._stateEventConnection=void 0,this._stateTracker=void 0,this._unobserveVisibility(),this._cleanup()}connectedCallback(){super.connectedCallback(),this._addThemeListener(),this._observeVisibility(),"ready"!==this._loadingState||this._map||this._initializeMap()}_addThemeListener(){this._boundThemeHandler=()=>{this._checkThemeChange(),this._map&&this._updateTileLayer()},window.addEventListener("settheme",this._boundThemeHandler),window.addEventListener("theme-changed",this._boundThemeHandler)}_removeThemeListener(){this._boundThemeHandler&&(window.removeEventListener("settheme",this._boundThemeHandler),window.removeEventListener("theme-changed",this._boundThemeHandler),this._boundThemeHandler=void 0)}async _initializeMap(){const e=Te();console.log("ABC Emergency Map: Initializing map (v2.1 - Cast compatibility)"+(e?" [Cast Environment]":"")),this._loadingState="loading",this._errorMessage=void 0,this._currentDarkMode=this._isDarkMode();try{await et(),this.shadowRoot&&await async function(e){if(console.log("ABC Emergency Map: Injecting Leaflet CSS into shadow root"),e.querySelector("style[data-leaflet-css]"))return void console.log("ABC Emergency Map: Leaflet CSS already injected");const t=await Ge();console.log("ABC Emergency Map: Fetched Leaflet CSS, length:",t.length);const i=document.createElement("style");i.setAttribute("data-leaflet-css","true"),i.textContent=t,e.insertBefore(i,e.firstChild),console.log("ABC Emergency Map: Leaflet CSS injected successfully")}(this.shadowRoot),this._loadingState="ready";const t=await async function(e,t,i,o=10){for(let n=0;n<o;n++){const o=e()?.querySelector(`[id="${t}"]`)??null;if(o)return o;await i(),await new Promise(e=>setTimeout(e,0))}return null}(()=>this.shadowRoot,"map",()=>this.updateComplete);if(!t)throw new Error("Map container not found in shadow DOM");const i=this._getInitialCenter();this._map=L.map(t,{center:i,zoom:this._config?.default_zoom??4,zoomControl:!0,attributionControl:!0}),this._updateTileLayer(),this._ensureNativeSourceSubscription(),this._markerManager=new kt(this._map),this._zoneManager=new Tt(this._map,this._config),this._boundsManager=new Lt(this._map,this._config),this._boundsManager.addFitControl(),this._historyManager=new Bt(this._map,this._config),this._incidentManager=new Gt(this._map,this._config),this._map.on("popupclose",()=>this._restoreListFocus()),void 0!==this._config?.marker_min_zoom&&(this._boundZoomHandler=()=>this._updateMarkerZoomVisibility(),this._map.on("zoomend",this._boundZoomHandler),this._zoomListenerAttached=!0,this._updateMarkerZoomVisibility()),this._setupResizeObserver(t),this._handleResize(),this.hass&&(this._configureStateTracker(this.hass),this._visibilityGate.request()&&(this._visibilityGate.takePending(),this._updateMapData())),e&&console.log("ABC Emergency Map: Successfully initialized in Cast environment")}catch(t){if(console.error("ABC Emergency Map: Failed to initialize map:",t),this._loadingState="error",e){const e=function(e){if(!(e instanceof Error))return ze.UNKNOWN;const t=e.message.toLowerCase();return t.includes("cors")||t.includes("cross-origin")||t.includes("access-control")?ze.CORS_BLOCKED:t.includes("failed to fetch")||t.includes("network")||t.includes("load")?ze.RESOURCE_LOAD_FAILED:t.includes("litelement")||t.includes("lit-element")?ze.LITELEMENT_UNAVAILABLE:ze.UNKNOWN}(t);this._errorMessage=function(e){switch(e){case ze.CORS_BLOCKED:return"Unable to load map resources on Cast device due to CORS restrictions. Try using the built-in map card for Cast, or configure CORS headers.";case ze.RESOURCE_LOAD_FAILED:return"Failed to load map library. Cast devices may have restricted network access.";case ze.LITELEMENT_UNAVAILABLE:return"Unable to initialize card in Cast environment. Home Assistant Cast compatibility issue detected.";case ze.NETWORK_RESTRICTED:return"Network request blocked in Cast environment.";default:return"An error occurred loading the map on Cast device."}}(e),console.error(`ABC Emergency Map: Cast error type: ${e}`,t)}else this._errorMessage=t instanceof Error?t.message:"Unknown error occurred"}}_getInitialCenter(){return void 0!==this.hass?.config?.latitude&&void 0!==this.hass?.config?.longitude?[this.hass.config.latitude,this.hass.config.longitude]:xi}_isDarkMode(){const e=this._config?.dark_mode??_e;if("boolean"==typeof e)return e;switch(e){case"dark":return!0;case"light":return!1;default:return this._detectHADarkMode()}}_detectHADarkMode(){const e=this.hass?.themes;if(void 0!==e?.darkMode)return e.darkMode;if(window.matchMedia?.("(prefers-color-scheme: dark)").matches)return!0;const t=this.hass?.themes?.theme;return!(!t||!t.toLowerCase().includes("dark"))}_updateTileLayer(){if(!this._map||!this._config)return;const e=this._isDarkMode(),t=it(this._config,e);this._currentTileConfig&&this._currentTileConfig.url===t.url&&this._currentTileConfig.attribution===t.attribution||(this._tileLayer&&this._tileLayer.remove(),this._tileLayer=L.tileLayer(t.url,{attribution:t.attribution,maxZoom:t.maxZoom,...void 0!==t.subdomains?{subdomains:t.subdomains}:{}}).addTo(this._map),this._currentTileConfig=t)}_setupResizeObserver(e){this._resizeObserver&&this._resizeObserver.disconnect(),this._resizeObserver=new ResizeObserver(()=>{this._resizeDebounce&&window.clearTimeout(this._resizeDebounce),this._resizeDebounce=window.setTimeout(()=>{this._handleResize()},100)}),this._resizeContainer=e,this._resizeObserver.observe(e)}_handleResize(){if(!this._map||!this._resizeContainer)return;const e=this._resizeContainer.clientWidth,t=this._resizeContainer.clientHeight;if(0===e||0===t)return;const i=`${e}x${t}`;i!==this._lastInvalidatedSize&&(this._map.invalidateSize({animate:!1}),this._lastInvalidatedSize=i,this._measureListOverflow())}_cleanup(){this._resizeDebounce&&(window.clearTimeout(this._resizeDebounce),this._resizeDebounce=void 0),this._resizeObserver&&(this._resizeObserver.disconnect(),this._resizeObserver=void 0),this._tileLayer&&(this._tileLayer.remove(),this._tileLayer=void 0),this._nativeSourceSubscription.stop(),this._nativeSourceIndex=void 0,this._markerManager&&(this._markerManager.destroy(),this._markerManager=void 0),this._zoneManager&&(this._zoneManager.destroy(),this._zoneManager=void 0),this._boundsManager&&(this._boundsManager.destroy(),this._boundsManager=void 0),this._historyManager&&(this._historyManager.destroy(),this._historyManager=void 0),this._incidentManager&&(this._incidentManager.destroy(),this._incidentManager=void 0),this._currentTileConfig=void 0,this._map&&this._boundZoomHandler&&(this._map.off("zoomend",this._boundZoomHandler),this._boundZoomHandler=void 0,this._zoomListenerAttached=!1),this._map&&(this._map.remove(),this._map=void 0)}async _retryLoad(){await this._initializeMap()}_updateMarkerZoomVisibility(){if(!this._map||!this._markerManager||!this._config)return;const e=this._config.marker_min_zoom;if(void 0===e)return;const t=this._map.getZoom()>=e;if(this._markerManager.setZoomVisibility(t),t!==this._previousMarkersVisible){this._previousMarkersVisible=t;this._announceChange(t?"Entity markers now visible":"Entity markers hidden at current zoom level")}}_announceChange(e){this._liveRegion||(this._liveRegion=this.shadowRoot?.getElementById("accessibility-live-region")),this._liveRegion&&e&&(this._liveRegion.textContent="",requestAnimationFrame(()=>{this._liveRegion&&(this._liveRegion.textContent=e)}))}_updateMapData(){if(!this._map||!this.hass||!this._config)return;if(this._zoneManager){this._zoneManager.updateConfig(this._config);const e=function(e,t){const i=[];for(const o of t??Object.keys(e.states).filter(St)){if(!St(o))continue;const t=Et(o,e.states[o]);t&&i.push(t)}return i}(this.hass,this._stateTracker?.getZoneIds());this._zoneManager.updateZones(e)}const e=this._markerManager?vt(this.hass,this._config,this._nativeSourceIndex):[],t=this._config.hide_markers_for_polygons??true,i=!1!==this._config.show_warning_levels,o=this._config.marker_polygon_threshold,n=this._markerManager?function(e,t,i){const o=[];t.entity&&o.push(t.entity),t.entities&&o.push(...t.entities),t.geo_location_sources&&t.geo_location_sources.length>0&&o.push(..._t(e,t.geo_location_sources));const n=t.native_geo_location_sources??[];n.length>0&&i&&o.push(...yt(i,n));const s=new Set;for(const t of o)t.startsWith("geo_location.")&&e.states[t]&&s.add(t);return[...s]}(this.hass,this._config,this._nativeSourceIndex):[];if(this._badgeState=this._badgeTracker.update(n),this._incidentRows=di(this._config)?hi(this.hass,n):[],this._incidentManager){this._incidentManager.updateConfig(this._config);const t=e.map(e=>e.entityId);this._incidentManager.setPolygonsEnabled(i),this._incidentManager.updatePolygonsForEntities(this.hass,t)}const s=t&&i?e.filter(e=>{const n=this.hass.states[e.entityId];if(!n)return!0;const s=n.attributes.geojson||n.attributes.geometry;if(!s)return!0;const r=s.type||n.attributes.geometry_type;if(!(this._incidentManager?.isPolygonDrawn(e.entityId)??!1)||!function(e,t,i,o){return!(!i||!o)&&(!!e&&(function(e){return!!e&&("Polygon"===e||"MultiPolygon"===e||"GeometryCollection"===e)}(e.type||t)&&Ee(e)))}(s,r,i,t))return!0;if(void 0!==o){const t=$e.getExtent(e.entityId,s);return t>=o?(console.log("ABC Emergency Map: Large polygon, showing marker:",e.entityId,"extent:",Math.round(t),"m"),!0):(console.log("ABC Emergency Map: Small polygon, hiding marker:",e.entityId,"extent:",Math.round(t),"m, threshold:",o,"m"),!1)}return console.log("ABC Emergency Map: Skipping marker for polygon entity:",e.entityId,"type:",r),!1}):e;if(void 0!==o){const t=new Set(e.map(e=>e.entityId));$e.cleanup(t)}if(this._markerManager){this._markerManager.updateMarkers(s),this._updateMarkerZoomVisibility();const e=this._markerManager.markerCount;if(e!==this._previousMarkerCount&&(this._previousMarkerCount=e,e>0)){this._announceChange(`${e} entity ${1===e?"marker":"markers"} displayed`)}}if(this._historyManager){this._historyManager.updateConfig(this._config);const e=s.map(e=>e.entityId);this._historyManager.updateTrails(this.hass,e)}if(this._boundsManager){this._boundsManager.updateConfig(this._config);const e=[];this._markerManager&&e.push(...this._markerManager.getMarkerPositions()),this._zoneManager&&e.push(...this._zoneManager.getZonePositions());const t=this._incidentManager?.getPolygonBounds();this._boundsManager.fitToPositionsAndBounds(e,t)}}getCardSize(){return 5}static getConfigElement(){return document.createElement("abc-emergency-map-card-editor")}static getStubConfig(){return{type:"custom:abc-emergency-map-card",title:"ABC Emergency Map"}}};e([ue({attribute:!1})],Ci.prototype,"hass",void 0),e([ge()],Ci.prototype,"_config",void 0),e([ge()],Ci.prototype,"_loadingState",void 0),e([ge()],Ci.prototype,"_errorMessage",void 0),e([ge()],Ci.prototype,"_currentDarkMode",void 0),e([ge()],Ci.prototype,"_badgeState",void 0),e([ge()],Ci.prototype,"_incidentRows",void 0),e([ge()],Ci.prototype,"_incidentOverflow",void 0),Ci=e([de("abc-emergency-map-card")],Ci),window.customCards=window.customCards||[],window.customCards.push({type:"abc-emergency-map-card",name:"ABC Emergency Map Card",description:"Display ABC Emergency incident polygons on a Leaflet map with Australian Warning System colors",preview:!0});export{Ci as ABCEmergencyMapCard};
//# sourceMappingURL=abc-emergency-map-card.js.map
