function e(e,t,i,o){var n,s=arguments.length,a=s<3?t:null===o?o=Object.getOwnPropertyDescriptor(t,i):o;if("object"==typeof Reflect&&"function"==typeof Reflect.decorate)a=Reflect.decorate(e,t,i,o);else for(var r=e.length-1;r>=0;r--)(n=e[r])&&(a=(s<3?n(a):s>3?n(t,i,a):n(t,i))||a);return s>3&&a&&Object.defineProperty(t,i,a),a}console.groupCollapsed("%c🗞️ RSS ACCORDION%cv0.14.0","color: orange; font-weight: bold; background: black; padding: 2px 4px; border-radius: 2px 0 0 2px;","color: white; font-weight: bold; background: dimgray; padding: 2px 4px; border-radius: 0 2px 2px 0;"),console.info("A custom Lovelace card for Home Assistant to display RSS feed items in an accordion style."),console.info("Github:  https://github.com/timmaurice/lovelace-rss-accordion.git"),console.info("Sponsor: https://buymeacoffee.com/timmaurice"),console.groupEnd(),"function"==typeof SuppressedError&&SuppressedError;
/**
 * @license
 * Copyright 2019 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */
const t=globalThis,i=t.ShadowRoot&&(void 0===t.ShadyCSS||t.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,o=Symbol(),n=new WeakMap;let s=class{constructor(e,t,i){if(this._$cssResult$=!0,i!==o)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=e,this.t=t}get styleSheet(){let e=this.o;const t=this.t;if(i&&void 0===e){const i=void 0!==t&&1===t.length;i&&(e=n.get(t)),void 0===e&&((this.o=e=new CSSStyleSheet).replaceSync(this.cssText),i&&n.set(t,e))}return e}toString(){return this.cssText}};const a=e=>new s("string"==typeof e?e:e+"",void 0,o),r=(e,...t)=>{const i=1===e.length?e[0]:t.reduce((t,i,o)=>t+(e=>{if(!0===e._$cssResult$)return e.cssText;if("number"==typeof e)return e;throw Error("Value passed to 'css' function must be a 'css' function result: "+e+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(i)+e[o+1],e[0]);return new s(i,e,o)},l=i?e=>e:e=>e instanceof CSSStyleSheet?(e=>{let t="";for(const i of e.cssRules)t+=i.cssText;return a(t)})(e):e,{is:c,defineProperty:d,getOwnPropertyDescriptor:h,getOwnPropertyNames:u,getOwnPropertySymbols:_,getPrototypeOf:p}=Object,m=globalThis,g=m.trustedTypes,f=g?g.emptyScript:"",y=m.reactiveElementPolyfillSupport,v=(e,t)=>e,b={toAttribute(e,t){switch(t){case Boolean:e=e?f:null;break;case Object:case Array:e=null==e?e:JSON.stringify(e)}return e},fromAttribute(e,t){let i=e;switch(t){case Boolean:i=null!==e;break;case Number:i=null===e?null:Number(e);break;case Object:case Array:try{i=JSON.parse(e)}catch(e){i=null}}return i}},k=(e,t)=>!c(e,t),w={attribute:!0,type:String,converter:b,reflect:!1,useDefault:!1,hasChanged:k};
/**
 * @license
 * Copyright 2017 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */Symbol.metadata??=Symbol("metadata"),m.litPropertyMetadata??=new WeakMap;let $=class extends HTMLElement{static addInitializer(e){this._$Ei(),(this.l??=[]).push(e)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(e,t=w){if(t.state&&(t.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(e)&&((t=Object.create(t)).wrapped=!0),this.elementProperties.set(e,t),!t.noAccessor){const i=Symbol(),o=this.getPropertyDescriptor(e,i,t);void 0!==o&&d(this.prototype,e,o)}}static getPropertyDescriptor(e,t,i){const{get:o,set:n}=h(this.prototype,e)??{get(){return this[t]},set(e){this[t]=e}};return{get:o,set(t){const s=o?.call(this);n?.call(this,t),this.requestUpdate(e,s,i)},configurable:!0,enumerable:!0}}static getPropertyOptions(e){return this.elementProperties.get(e)??w}static _$Ei(){if(this.hasOwnProperty(v("elementProperties")))return;const e=p(this);e.finalize(),void 0!==e.l&&(this.l=[...e.l]),this.elementProperties=new Map(e.elementProperties)}static finalize(){if(this.hasOwnProperty(v("finalized")))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(v("properties"))){const e=this.properties,t=[...u(e),..._(e)];for(const i of t)this.createProperty(i,e[i])}const e=this[Symbol.metadata];if(null!==e){const t=litPropertyMetadata.get(e);if(void 0!==t)for(const[e,i]of t)this.elementProperties.set(e,i)}this._$Eh=new Map;for(const[e,t]of this.elementProperties){const i=this._$Eu(e,t);void 0!==i&&this._$Eh.set(i,e)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(e){const t=[];if(Array.isArray(e)){const i=new Set(e.flat(1/0).reverse());for(const e of i)t.unshift(l(e))}else void 0!==e&&t.push(l(e));return t}static _$Eu(e,t){const i=t.attribute;return!1===i?void 0:"string"==typeof i?i:"string"==typeof e?e.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(e=>this.enableUpdating=e),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(e=>e(this))}addController(e){(this._$EO??=new Set).add(e),void 0!==this.renderRoot&&this.isConnected&&e.hostConnected?.()}removeController(e){this._$EO?.delete(e)}_$E_(){const e=new Map,t=this.constructor.elementProperties;for(const i of t.keys())this.hasOwnProperty(i)&&(e.set(i,this[i]),delete this[i]);e.size>0&&(this._$Ep=e)}createRenderRoot(){const e=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return((e,o)=>{if(i)e.adoptedStyleSheets=o.map(e=>e instanceof CSSStyleSheet?e:e.styleSheet);else for(const i of o){const o=document.createElement("style"),n=t.litNonce;void 0!==n&&o.setAttribute("nonce",n),o.textContent=i.cssText,e.appendChild(o)}})(e,this.constructor.elementStyles),e}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(e=>e.hostConnected?.())}enableUpdating(e){}disconnectedCallback(){this._$EO?.forEach(e=>e.hostDisconnected?.())}attributeChangedCallback(e,t,i){this._$AK(e,i)}_$ET(e,t){const i=this.constructor.elementProperties.get(e),o=this.constructor._$Eu(e,i);if(void 0!==o&&!0===i.reflect){const n=(void 0!==i.converter?.toAttribute?i.converter:b).toAttribute(t,i.type);this._$Em=e,null==n?this.removeAttribute(o):this.setAttribute(o,n),this._$Em=null}}_$AK(e,t){const i=this.constructor,o=i._$Eh.get(e);if(void 0!==o&&this._$Em!==o){const e=i.getPropertyOptions(o),n="function"==typeof e.converter?{fromAttribute:e.converter}:void 0!==e.converter?.fromAttribute?e.converter:b;this._$Em=o;const s=n.fromAttribute(t,e.type);this[o]=s??this._$Ej?.get(o)??s,this._$Em=null}}requestUpdate(e,t,i,o=!1,n){if(void 0!==e){const s=this.constructor;if(!1===o&&(n=this[e]),i??=s.getPropertyOptions(e),!((i.hasChanged??k)(n,t)||i.useDefault&&i.reflect&&n===this._$Ej?.get(e)&&!this.hasAttribute(s._$Eu(e,i))))return;this.C(e,t,i)}!1===this.isUpdatePending&&(this._$ES=this._$EP())}C(e,t,{useDefault:i,reflect:o,wrapped:n},s){i&&!(this._$Ej??=new Map).has(e)&&(this._$Ej.set(e,s??t??this[e]),!0!==n||void 0!==s)||(this._$AL.has(e)||(this.hasUpdated||i||(t=void 0),this._$AL.set(e,t)),!0===o&&this._$Em!==e&&(this._$Eq??=new Set).add(e))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(e){Promise.reject(e)}const e=this.scheduleUpdate();return null!=e&&await e,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(const[e,t]of this._$Ep)this[e]=t;this._$Ep=void 0}const e=this.constructor.elementProperties;if(e.size>0)for(const[t,i]of e){const{wrapped:e}=i,o=this[t];!0!==e||this._$AL.has(t)||void 0===o||this.C(t,void 0,i,o)}}let e=!1;const t=this._$AL;try{e=this.shouldUpdate(t),e?(this.willUpdate(t),this._$EO?.forEach(e=>e.hostUpdate?.()),this.update(t)):this._$EM()}catch(t){throw e=!1,this._$EM(),t}e&&this._$AE(t)}willUpdate(e){}_$AE(e){this._$EO?.forEach(e=>e.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(e)),this.updated(e)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(e){return!0}update(e){this._$Eq&&=this._$Eq.forEach(e=>this._$ET(e,this[e])),this._$EM()}updated(e){}firstUpdated(e){}};$.elementStyles=[],$.shadowRootOptions={mode:"open"},$[v("elementProperties")]=new Map,$[v("finalized")]=new Map,y?.({ReactiveElement:$}),(m.reactiveElementVersions??=[]).push("2.1.2");
/**
 * @license
 * Copyright 2017 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */
const x=globalThis,A=e=>e,E=x.trustedTypes,S=E?E.createPolicy("lit-html",{createHTML:e=>e}):void 0,C="$lit$",z=`lit$${Math.random().toFixed(9).slice(2)}$`,T="?"+z,P=`<${T}>`,M=document,O=()=>M.createComment(""),I=e=>null===e||"object"!=typeof e&&"function"!=typeof e,N=Array.isArray,L="[ \t\n\f\r]",R=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,U=/-->/g,H=/>/g,D=RegExp(`>|${L}(?:([^\\s"'>=/]+)(${L}*=${L}*(?:[^ \t\n\f\r"'\`<>=]|("|')|))|$)`,"g"),B=/'/g,j=/"/g,K=/^(?:script|style|textarea|title)$/i,F=(e=>(t,...i)=>({_$litType$:e,strings:t,values:i}))(1),V=Symbol.for("lit-noChange"),q=Symbol.for("lit-nothing"),W=new WeakMap,G=M.createTreeWalker(M,129);function J(e,t){if(!N(e)||!e.hasOwnProperty("raw"))throw Error("invalid template strings array");return void 0!==S?S.createHTML(t):t}class Z{constructor({strings:e,_$litType$:t},i){let o;this.parts=[];let n=0,s=0;const a=e.length-1,r=this.parts,[l,c]=((e,t)=>{const i=e.length-1,o=[];let n,s=2===t?"<svg>":3===t?"<math>":"",a=R;for(let t=0;t<i;t++){const i=e[t];let r,l,c=-1,d=0;for(;d<i.length&&(a.lastIndex=d,l=a.exec(i),null!==l);)d=a.lastIndex,a===R?"!--"===l[1]?a=U:void 0!==l[1]?a=H:void 0!==l[2]?(K.test(l[2])&&(n=RegExp("</"+l[2],"g")),a=D):void 0!==l[3]&&(a=D):a===D?">"===l[0]?(a=n??R,c=-1):void 0===l[1]?c=-2:(c=a.lastIndex-l[2].length,r=l[1],a=void 0===l[3]?D:'"'===l[3]?j:B):a===j||a===B?a=D:a===U||a===H?a=R:(a=D,n=void 0);const h=a===D&&e[t+1].startsWith("/>")?" ":"";s+=a===R?i+P:c>=0?(o.push(r),i.slice(0,c)+C+i.slice(c)+z+h):i+z+(-2===c?t:h)}return[J(e,s+(e[i]||"<?>")+(2===t?"</svg>":3===t?"</math>":"")),o]})(e,t);if(this.el=Z.createElement(l,i),G.currentNode=this.el.content,2===t||3===t){const e=this.el.content.firstChild;e.replaceWith(...e.childNodes)}for(;null!==(o=G.nextNode())&&r.length<a;){if(1===o.nodeType){if(o.hasAttributes())for(const e of o.getAttributeNames())if(e.endsWith(C)){const t=c[s++],i=o.getAttribute(e).split(z),a=/([.?@])?(.*)/.exec(t);r.push({type:1,index:n,name:a[2],strings:i,ctor:"."===a[1]?te:"?"===a[1]?ie:"@"===a[1]?oe:ee}),o.removeAttribute(e)}else e.startsWith(z)&&(r.push({type:6,index:n}),o.removeAttribute(e));if(K.test(o.tagName)){const e=o.textContent.split(z),t=e.length-1;if(t>0){o.textContent=E?E.emptyScript:"";for(let i=0;i<t;i++)o.append(e[i],O()),G.nextNode(),r.push({type:2,index:++n});o.append(e[t],O())}}}else if(8===o.nodeType)if(o.data===T)r.push({type:2,index:n});else{let e=-1;for(;-1!==(e=o.data.indexOf(z,e+1));)r.push({type:7,index:n}),e+=z.length-1}n++}}static createElement(e,t){const i=M.createElement("template");return i.innerHTML=e,i}}function Q(e,t,i=e,o){if(t===V)return t;let n=void 0!==o?i._$Co?.[o]:i._$Cl;const s=I(t)?void 0:t._$litDirective$;return n?.constructor!==s&&(n?._$AO?.(!1),void 0===s?n=void 0:(n=new s(e),n._$AT(e,i,o)),void 0!==o?(i._$Co??=[])[o]=n:i._$Cl=n),void 0!==n&&(t=Q(e,n._$AS(e,t.values),n,o)),t}class Y{constructor(e,t){this._$AV=[],this._$AN=void 0,this._$AD=e,this._$AM=t}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(e){const{el:{content:t},parts:i}=this._$AD,o=(e?.creationScope??M).importNode(t,!0);G.currentNode=o;let n=G.nextNode(),s=0,a=0,r=i[0];for(;void 0!==r;){if(s===r.index){let t;2===r.type?t=new X(n,n.nextSibling,this,e):1===r.type?t=new r.ctor(n,r.name,r.strings,this,e):6===r.type&&(t=new ne(n,this,e)),this._$AV.push(t),r=i[++a]}s!==r?.index&&(n=G.nextNode(),s++)}return G.currentNode=M,o}p(e){let t=0;for(const i of this._$AV)void 0!==i&&(void 0!==i.strings?(i._$AI(e,i,t),t+=i.strings.length-2):i._$AI(e[t])),t++}}class X{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(e,t,i,o){this.type=2,this._$AH=q,this._$AN=void 0,this._$AA=e,this._$AB=t,this._$AM=i,this.options=o,this._$Cv=o?.isConnected??!0}get parentNode(){let e=this._$AA.parentNode;const t=this._$AM;return void 0!==t&&11===e?.nodeType&&(e=t.parentNode),e}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(e,t=this){e=Q(this,e,t),I(e)?e===q||null==e||""===e?(this._$AH!==q&&this._$AR(),this._$AH=q):e!==this._$AH&&e!==V&&this._(e):void 0!==e._$litType$?this.$(e):void 0!==e.nodeType?this.T(e):(e=>N(e)||"function"==typeof e?.[Symbol.iterator])(e)?this.k(e):this._(e)}O(e){return this._$AA.parentNode.insertBefore(e,this._$AB)}T(e){this._$AH!==e&&(this._$AR(),this._$AH=this.O(e))}_(e){this._$AH!==q&&I(this._$AH)?this._$AA.nextSibling.data=e:this.T(M.createTextNode(e)),this._$AH=e}$(e){const{values:t,_$litType$:i}=e,o="number"==typeof i?this._$AC(e):(void 0===i.el&&(i.el=Z.createElement(J(i.h,i.h[0]),this.options)),i);if(this._$AH?._$AD===o)this._$AH.p(t);else{const e=new Y(o,this),i=e.u(this.options);e.p(t),this.T(i),this._$AH=e}}_$AC(e){let t=W.get(e.strings);return void 0===t&&W.set(e.strings,t=new Z(e)),t}k(e){N(this._$AH)||(this._$AH=[],this._$AR());const t=this._$AH;let i,o=0;for(const n of e)o===t.length?t.push(i=new X(this.O(O()),this.O(O()),this,this.options)):i=t[o],i._$AI(n),o++;o<t.length&&(this._$AR(i&&i._$AB.nextSibling,o),t.length=o)}_$AR(e=this._$AA.nextSibling,t){for(this._$AP?.(!1,!0,t);e!==this._$AB;){const t=A(e).nextSibling;A(e).remove(),e=t}}setConnected(e){void 0===this._$AM&&(this._$Cv=e,this._$AP?.(e))}}class ee{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(e,t,i,o,n){this.type=1,this._$AH=q,this._$AN=void 0,this.element=e,this.name=t,this._$AM=o,this.options=n,i.length>2||""!==i[0]||""!==i[1]?(this._$AH=Array(i.length-1).fill(new String),this.strings=i):this._$AH=q}_$AI(e,t=this,i,o){const n=this.strings;let s=!1;if(void 0===n)e=Q(this,e,t,0),s=!I(e)||e!==this._$AH&&e!==V,s&&(this._$AH=e);else{const o=e;let a,r;for(e=n[0],a=0;a<n.length-1;a++)r=Q(this,o[i+a],t,a),r===V&&(r=this._$AH[a]),s||=!I(r)||r!==this._$AH[a],r===q?e=q:e!==q&&(e+=(r??"")+n[a+1]),this._$AH[a]=r}s&&!o&&this.j(e)}j(e){e===q?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,e??"")}}class te extends ee{constructor(){super(...arguments),this.type=3}j(e){this.element[this.name]=e===q?void 0:e}}class ie extends ee{constructor(){super(...arguments),this.type=4}j(e){this.element.toggleAttribute(this.name,!!e&&e!==q)}}class oe extends ee{constructor(e,t,i,o,n){super(e,t,i,o,n),this.type=5}_$AI(e,t=this){if((e=Q(this,e,t,0)??q)===V)return;const i=this._$AH,o=e===q&&i!==q||e.capture!==i.capture||e.once!==i.once||e.passive!==i.passive,n=e!==q&&(i===q||o);o&&this.element.removeEventListener(this.name,this,i),n&&this.element.addEventListener(this.name,this,e),this._$AH=e}handleEvent(e){"function"==typeof this._$AH?this._$AH.call(this.options?.host??this.element,e):this._$AH.handleEvent(e)}}class ne{constructor(e,t,i){this.element=e,this.type=6,this._$AN=void 0,this._$AM=t,this.options=i}get _$AU(){return this._$AM._$AU}_$AI(e){Q(this,e)}}const se={I:X},ae=x.litHtmlPolyfillSupport;ae?.(Z,X),(x.litHtmlVersions??=[]).push("3.3.3");const re=(e,t,i)=>{const o=i?.renderBefore??t;let n=o._$litPart$;if(void 0===n){const e=i?.renderBefore??null;o._$litPart$=n=new X(t.insertBefore(O(),e),e,void 0,i??{})}return n._$AI(e),n
/**
 * @license
 * Copyright 2017 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */},le=globalThis;let ce=class extends ${constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){const e=super.createRenderRoot();return this.renderOptions.renderBefore??=e.firstChild,e}update(e){const t=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(e),this._$Do=re(t,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return V}};ce._$litElement$=!0,ce.finalized=!0,le.litElementHydrateSupport?.({LitElement:ce});const de=le.litElementPolyfillSupport;de?.({LitElement:ce}),(le.litElementVersions??=[]).push("4.2.2");
/**
 * @license
 * Copyright 2017 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */
const he={attribute:!0,type:String,converter:b,reflect:!1,hasChanged:k},ue=(e=he,t,i)=>{const{kind:o,metadata:n}=i;let s=globalThis.litPropertyMetadata.get(n);if(void 0===s&&globalThis.litPropertyMetadata.set(n,s=new Map),"setter"===o&&((e=Object.create(e)).wrapped=!0),s.set(i.name,e),"accessor"===o){const{name:o}=i;return{set(i){const n=t.get.call(this);t.set.call(this,i),this.requestUpdate(o,n,e,!0,i)},init(t){return void 0!==t&&this.C(o,void 0,e,t),t}}}if("setter"===o){const{name:o}=i;return function(i){const n=this[o];t.call(this,i),this.requestUpdate(o,n,e,!0,i)}}throw Error("Unsupported decorator location: "+o)};function _e(e){return(t,i)=>"object"==typeof i?ue(e,t,i):((e,t,i)=>{const o=t.hasOwnProperty(i);return t.constructor.createProperty(i,e),o?Object.getOwnPropertyDescriptor(t,i):void 0})(e,t,i)}
/**
 * @license
 * Copyright 2017 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */function pe(e){return _e({...e,state:!0,attribute:!1})}
/**
 * @license
 * Copyright 2017 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */const me=1,ge=2,fe=e=>(...t)=>({_$litDirective$:e,values:t});let ye=class{constructor(e){}get _$AU(){return this._$AM._$AU}_$AT(e,t,i){this._$Ct=e,this._$AM=t,this._$Ci=i}_$AS(e,t){return this.update(e,t)}update(e,t){return this.render(...t)}};
/**
 * @license
 * Copyright 2018 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */const ve="important",be=" !"+ve,ke=fe(class extends ye{constructor(e){if(super(e),e.type!==me||"style"!==e.name||e.strings?.length>2)throw Error("The `styleMap` directive must be used in the `style` attribute and must be the only part in the attribute.")}render(e){return Object.keys(e).reduce((t,i)=>{const o=e[i];return null==o?t:t+`${i=i.includes("-")?i:i.replace(/(?:^(webkit|moz|ms|o)|)(?=[A-Z])/g,"-$&").toLowerCase()}:${o};`},"")}update(e,[t]){const{style:i}=e.element;if(void 0===this.ft)return this.ft=new Set(Object.keys(t)),this.render(t);for(const e of this.ft)null==t[e]&&(this.ft.delete(e),e.includes("-")?i.removeProperty(e):i[e]=null);for(const e in t){const o=t[e];if(null!=o){this.ft.add(e);const t="string"==typeof o&&o.endsWith(be);e.includes("-")||t?i.setProperty(e,t?o.slice(0,-11):o,t?ve:""):i[e]=o}}return V}}),{I:we}=se,$e=e=>e,xe=()=>document.createComment(""),Ae=(e,t,i)=>{const o=e._$AA.parentNode,n=void 0===t?e._$AB:t._$AA;if(void 0===i){const t=o.insertBefore(xe(),n),s=o.insertBefore(xe(),n);i=new we(t,s,e,e.options)}else{const t=i._$AB.nextSibling,s=i._$AM,a=s!==e;if(a){let t;i._$AQ?.(e),i._$AM=e,void 0!==i._$AP&&(t=e._$AU)!==s._$AU&&i._$AP(t)}if(t!==n||a){let e=i._$AA;for(;e!==t;){const t=$e(e).nextSibling;$e(o).insertBefore(e,n),e=t}}}return i},Ee=(e,t,i=e)=>(e._$AI(t,i),e),Se={},Ce=(e,t=Se)=>e._$AH=t,ze=e=>{e._$AR(),e._$AA.remove()},Te=(e,t,i)=>{const o=new Map;for(let n=t;n<=i;n++)o.set(e[n],n);return o},Pe=fe(class extends ye{constructor(e){if(super(e),e.type!==ge)throw Error("repeat() can only be used in text expressions")}dt(e,t,i){let o;void 0===i?i=t:void 0!==t&&(o=t);const n=[],s=[];let a=0;for(const t of e)n[a]=o?o(t,a):a,s[a]=i(t,a),a++;return{values:s,keys:n}}render(e,t,i){return this.dt(e,t,i).values}update(e,[t,i,o]){const n=(e=>e._$AH)(e),{values:s,keys:a}=this.dt(t,i,o);if(!Array.isArray(n))return this.ut=a,s;const r=this.ut??=[],l=[];let c,d,h=0,u=n.length-1,_=0,p=s.length-1;for(;h<=u&&_<=p;)if(null===n[h])h++;else if(null===n[u])u--;else if(r[h]===a[_])l[_]=Ee(n[h],s[_]),h++,_++;else if(r[u]===a[p])l[p]=Ee(n[u],s[p]),u--,p--;else if(r[h]===a[p])l[p]=Ee(n[h],s[p]),Ae(e,l[p+1],n[h]),h++,p--;else if(r[u]===a[_])l[_]=Ee(n[u],s[_]),Ae(e,n[h],n[u]),u--,_++;else if(void 0===c&&(c=Te(a,_,p),d=Te(r,h,u)),c.has(r[h]))if(c.has(r[u])){const t=d.get(a[_]),i=void 0!==t?n[t]:null;if(null===i){const t=Ae(e,n[h]);Ee(t,s[_]),l[_]=t}else l[_]=Ee(i,s[_]),Ae(e,n[h],i),n[t]=null;_++}else ze(n[u]),u--;else ze(n[h]),h++;for(;_<=p;){const t=Ae(e,l[p+1]);Ee(t,s[_]),l[_++]=t}for(;h<=u;){const e=n[h++];null!==e&&ze(e)}return this.ut=a,Ce(e,l),V}});
/**
 * @license
 * Copyright 2020 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */const Me={de:{editor:{groups:{core:"Grundeinstellungen",feed:"Feed-Einträge & Verhalten",item_images:"Bilder der Einträge",channel:"Kanalinformationen"},title:"Titel (Optional)",entity:"Feed-Entität",allow_multiple:"Erlaube das Öffnen mehrerer Einträge",open_behavior:"Standard-Öffnungsverhalten",open_behavior_options:{none:"Alle geschlossen",latest:"Neuesten Eintrag öffnen",all:"Alle Einträge öffnen"},max_items:"Maximale Einträge (Gesamt)",max_items_placeholder:"Alle Einträge",max_items_per_entity:"Maximale Einträge (Pro Feed)",max_items_per_entity_placeholder:"Alle Einträge",new_pill_duration_hours:"Dauer für 'NEU'-Anzeige (Stunden)",description_attribute:"Beschreibungs-Attribut (optional)",refresh_interval:"Aktualisierungsintervall (Minuten)",refresh_interval_placeholder:"30",image_ratio:"Bild-Seitenverhältnis (z.B. 16/9 oder 1.77)",image_ratio_validation_message:"Ungültiges Format. Beispiel: 'auto', '16/9' oder '1.77'.",image_fit_mode:"Bild-Anpassung",image_fit_mode_options:{cover:"Ausfüllen (Cover)",contain:"Einfassen (Contain)"},show_channel_info:"Kanal-Infos anzeigen (vom 'channel'-Attribut)",show_channel_published_date:"Letzte Aktualisierung des Kanals anzeigen",crop_channel_image:"Kanalbild als zugeschnittenen Kreis anzeigen",show_channel_description:"Kanalbeschreibung anzeigen",max_channel_description_length:"Maximale Länge der Kanalbeschreibung",show_audio_player:"Audio-Player anzeigen",audio_target:"Abspielen auf (optional, sonst in diesem Browser)",show_item_image:"Bilder der Einträge anzeigen",show_bookmarks:"Lesezeichen für Einträge aktivieren",use_multiple_entities:"Mehrere Entitäten verwenden",show_source:"Feed-Quelle anzeigen",add_entity:"Entität hinzufügen",remove_entity:"Entität entfernen",event_single_item:"Event-Entitäten enthalten nur den neuesten Feed-Eintrag, die Karte zeigt für sie daher genau einen Eintrag. Für eine Liste von Einträgen einen Feedparser-Sensor verwenden:"},card:{to_news_article:"Zum Nachrichtenartikel",new_pill:"NEU",untitled:"Eintrag ohne Titel",visit_channel:"Kanal besuchen",last_updated:"Zuletzt aktualisiert",listened:"Angehört",listened_on:"Angehört am: {date}",entity_not_found:"Entität nicht gefunden: {entity}",no_entries:"Keine Einträge im Feed verfügbar.",entity_unavailable:"Entität nicht verfügbar: {entity}",entity_no_feed:"Entität enthält keine Feed-Einträge: {entity}",no_bookmarked_entries:"Sie haben keine Lesezeichen.",channel_image_alt:"Kanalbild",add_bookmark:"Lesezeichen hinzufügen",remove_bookmark:"Lesezeichen entfernen",bookmark_failed:"Lesezeichen konnte nicht gespeichert werden: Der Browser-Speicher ist voll oder gesperrt.",show_bookmarked:"Lesezeichen anzeigen",no_bookmarks_yet_tooltip:"Markieren Sie einen Eintrag als Lesezeichen, um diesen Filter zu aktivieren",source:"Quelle",show_more:"Mehr anzeigen",show_less:"Weniger anzeigen",play:"Abspielen",pause:"Pause",rewind:"15 Sekunden zurück",forward:"30 Sekunden vor",seek:"Wiedergabeposition",audio_target_unavailable:"Lautsprecher nicht verfügbar: {entity}"}},en:{editor:{groups:{core:"Core Configuration",feed:"Feed Items & Behavior",item_images:"Item Images",channel:"Channel Information"},title:"Title (Optional)",entity:"Feed Entity",allow_multiple:"Allow multiple items to be open",open_behavior:"Default Open Behavior",open_behavior_options:{none:"Keep all closed",latest:"Open latest item",all:"Open all items"},max_items:"Maximum Items (Overall)",max_items_placeholder:"All items",max_items_per_entity:"Maximum Items (Per Feed)",max_items_per_entity_placeholder:"All items",new_pill_duration_hours:"Duration for 'NEW' pill (hours)",description_attribute:"Description attribute (optional)",refresh_interval:"Refresh Interval (minutes)",refresh_interval_placeholder:"30",image_ratio:"Image aspect ratio (e.g. 16/9 or 1.77)",image_ratio_validation_message:"Invalid format. Use 'auto', '16/9', or '1.77'.",image_fit_mode:"Image Fit Mode",image_fit_mode_options:{cover:"Cover (fill & crop)",contain:"Contain (fit inside)"},show_channel_info:"Show Channel Info (from 'channel' attribute)",show_channel_published_date:"Show channel's last update time",crop_channel_image:"Display channel image as a cropped circle",show_channel_description:"Show channel description",max_channel_description_length:"Maximum channel description length",show_audio_player:"Show Audio Player",audio_target:"Play on (optional, otherwise in this browser)",show_item_image:"Show Item Images",show_bookmarks:"Enable bookmarking for items",use_multiple_entities:"Use multiple entities",show_source:"Show item source",add_entity:"Add Entity",remove_entity:"Remove Entity",event_single_item:"Event entities only hold the newest feed entry, so the card shows a single item for them. For a list of entries, use a feedparser sensor:"},card:{to_news_article:"To the news article",new_pill:"NEW",untitled:"Untitled entry",visit_channel:"Visit channel",last_updated:"Last updated",listened:"Listened",listened_on:"Listened on: {date}",entity_not_found:"Entity not found: {entity}",no_entries:"No entries available in feed.",entity_unavailable:"Entity unavailable: {entity}",entity_no_feed:"Entity has no feed entries: {entity}",no_bookmarked_entries:"You have no bookmarked items.",channel_image_alt:"Channel Image",add_bookmark:"Bookmark item",remove_bookmark:"Remove bookmark",bookmark_failed:"Could not save the bookmark: the browser storage is full or blocked.",show_bookmarked:"Show Bookmarked",no_bookmarks_yet_tooltip:"Bookmark an item to enable this filter",source:"Source",show_more:"Show more",show_less:"Show less",play:"Play",pause:"Pause",rewind:"Back 15 seconds",forward:"Forward 30 seconds",seek:"Playback position",audio_target_unavailable:"Speaker unavailable: {entity}"}},es:{editor:{groups:{core:"Configuración principal",feed:"Elementos del feed y comportamiento",item_images:"Imágenes de los elementos",channel:"Información del canal"},title:"Título (opcional)",entity:"Entidad del feed",allow_multiple:"Permitir varios elementos abiertos",open_behavior:"Apertura predeterminada",open_behavior_options:{none:"Mantener todos cerrados",latest:"Abrir el elemento más reciente",all:"Abrir todos los elementos"},max_items:"Máximo de elementos (total)",max_items_placeholder:"Todos los elementos",max_items_per_entity:"Máximo de elementos (por feed)",max_items_per_entity_placeholder:"Todos los elementos",new_pill_duration_hours:"Duración de la etiqueta 'NUEVO' (horas)",description_attribute:"Atributo de descripción (opcional)",refresh_interval:"Intervalo de actualización (minutos)",refresh_interval_placeholder:"30",image_ratio:"Relación de aspecto de la imagen (p. ej., 16/9 o 1.77)",image_ratio_validation_message:"Formato no válido. Usa 'auto', '16/9' o '1.77'.",image_fit_mode:"Modo de ajuste de la imagen",image_fit_mode_options:{cover:"Cubrir (rellenar y recortar)",contain:"Ajustar (encajar por completo)"},show_channel_info:"Mostrar información del canal (del atributo 'channel')",show_channel_published_date:"Mostrar la hora de la última actualización del canal",crop_channel_image:"Mostrar la imagen del canal recortada en círculo",show_channel_description:"Mostrar la descripción del canal",max_channel_description_length:"Longitud máxima de la descripción del canal",show_audio_player:"Mostrar reproductor de audio",audio_target:"Reproducir en (opcional; si no, en este navegador)",show_item_image:"Mostrar imágenes de los elementos",show_bookmarks:"Permitir añadir elementos a marcadores",use_multiple_entities:"Usar varias entidades",show_source:"Mostrar la fuente del elemento",add_entity:"Añadir entidad",remove_entity:"Quitar entidad",event_single_item:"Las entidades de evento solo contienen la entrada más reciente del feed, así que la tarjeta muestra un único elemento para ellas. Para ver una lista de entradas, usa un sensor de feedparser:"},card:{to_news_article:"Ir a la noticia",new_pill:"NUEVO",untitled:"Entrada sin título",visit_channel:"Visitar el canal",last_updated:"Última actualización",listened:"Escuchado",listened_on:"Fecha de escucha: {date}",entity_not_found:"Entidad no encontrada: {entity}",no_entries:"No hay entradas disponibles en el feed.",entity_unavailable:"Entidad no disponible: {entity}",entity_no_feed:"La entidad no contiene entradas del feed: {entity}",no_bookmarked_entries:"No tienes elementos guardados en marcadores.",channel_image_alt:"Imagen del canal",add_bookmark:"Añadir a marcadores",remove_bookmark:"Quitar de marcadores",bookmark_failed:"No se pudo guardar el marcador: el almacenamiento del navegador está lleno o bloqueado.",show_bookmarked:"Mostrar elementos guardados",no_bookmarks_yet_tooltip:"Añade un elemento a marcadores para activar este filtro",source:"Fuente",show_more:"Mostrar más",show_less:"Mostrar menos",play:"Reproducir",pause:"Pausar",rewind:"Retroceder 15 segundos",forward:"Avanzar 30 segundos",seek:"Posición de reproducción",audio_target_unavailable:"Altavoz no disponible: {entity}"}},eu:{editor:{groups:{core:"Oinarrizko konfigurazioa",feed:"Jarioaren elementuak eta portaera",item_images:"Elementuen irudiak",channel:"Kanalaren informazioa"},title:"Izenburua (aukerakoa)",entity:"Jarioaren entitatea",allow_multiple:"Baimendu hainbat elementu irekita egotea",open_behavior:"Irekitzeko portaera lehenetsia",open_behavior_options:{none:"Mantendu guztiak itxita",latest:"Ireki azken elementua",all:"Ireki elementu guztiak"},max_items:"Gehieneko elementu kopurua (guztira)",max_items_placeholder:"Elementu guztiak",max_items_per_entity:"Gehieneko elementu kopurua (jario bakoitzeko)",max_items_per_entity_placeholder:"Elementu guztiak",new_pill_duration_hours:"'BERRIA' etiketaren iraupena (orduak)",description_attribute:"Deskribapen-atributua (aukerakoa)",refresh_interval:"Freskatze-tartea (minutuak)",refresh_interval_placeholder:"30",image_ratio:"Irudiaren aspektu-erlazioa (adib., 16/9 edo 1.77)",image_ratio_validation_message:"Formatu baliogabea. Erabili 'auto', '16/9' edo '1.77'.",image_fit_mode:"Irudia doitzeko modua",image_fit_mode_options:{cover:"Estali (bete eta moztu)",contain:"Doitu (irudi osoa erakutsi)"},show_channel_info:"Erakutsi kanalaren informazioa ('channel' atribututik)",show_channel_published_date:"Erakutsi kanalaren azken eguneratzearen ordua",crop_channel_image:"Erakutsi kanalaren irudia zirkulu-forman moztuta",show_channel_description:"Erakutsi kanalaren deskribapena",max_channel_description_length:"Kanalaren deskribapenaren gehieneko luzera",show_audio_player:"Erakutsi audio-erreproduzigailua",audio_target:"Erreproduzitu gailu honetan (aukerakoa; bestela, nabigatzaile honetan)",show_item_image:"Erakutsi elementuen irudiak",show_bookmarks:"Gaitu elementuak laster-marketan gordetzea",use_multiple_entities:"Erabili hainbat entitate",show_source:"Erakutsi elementuaren iturria",add_entity:"Gehitu entitatea",remove_entity:"Kendu entitatea",event_single_item:"Gertaera-entitateek jarioaren sarrerarik berriena soilik dute; beraz, txartelak elementu bakarra erakusten du haientzat. Sarrera-zerrenda bat ikusteko, erabili feedparser sentsore bat:"},card:{to_news_article:"Joan albistera",new_pill:"BERRIA",untitled:"Izenbururik gabeko sarrera",visit_channel:"Bisitatu kanala",last_updated:"Azken eguneratzea",listened:"Entzunda",listened_on:"Entzunaldiaren data: {date}",entity_not_found:"Ez da entitatea aurkitu: {entity}",no_entries:"Ez dago sarrerarik erabilgarri jarioan.",entity_unavailable:"Entitatea ez dago erabilgarri: {entity}",entity_no_feed:"Entitateak ez du jario-sarrerarik: {entity}",no_bookmarked_entries:"Ez duzu laster-markadun elementurik.",channel_image_alt:"Kanalaren irudia",add_bookmark:"Gehitu laster-marketara",remove_bookmark:"Kendu laster-marketatik",bookmark_failed:"Ezin izan da laster-marka gorde: nabigatzailearen biltegiratzea beteta edo blokeatuta dago.",show_bookmarked:"Erakutsi laster-marketan gordetakoak",no_bookmarks_yet_tooltip:"Gehitu elementu bat laster-marketara iragazki hau gaitzeko",source:"Iturria",show_more:"Erakutsi gehiago",show_less:"Erakutsi gutxiago",play:"Erreproduzitu",pause:"Pausatu",rewind:"Atzera 15 segundo",forward:"Aurrera 30 segundo",seek:"Erreprodukzio-posizioa",audio_target_unavailable:"Bozgorailua ez dago erabilgarri: {entity}"}},fr:{editor:{groups:{core:"Configuration de base",feed:"Éléments du flux et comportement",item_images:"Images des éléments",channel:"Informations sur le canal"},title:"Titre (Optionnel)",entity:"Entité du flux",allow_multiple:"Autoriser l'ouverture de plusieurs éléments",open_behavior:"Comportement d'ouverture par défaut",open_behavior_options:{none:"Tous fermés",latest:"Ouvrir le dernier élément",all:"Tout ouvrir"},max_items:"Nombre maximum d'éléments (Global)",max_items_placeholder:"Tous les éléments",max_items_per_entity:"Nombre maximum d'éléments (Par flux)",max_items_per_entity_placeholder:"Tous les éléments",new_pill_duration_hours:"Durée d'affichage de la pastille 'NOUVEAU' (heures)",description_attribute:"Attribut de description (facultatif)",refresh_interval:"Intervalle d'actualisation (minutes)",refresh_interval_placeholder:"30",image_ratio:"Ratio d'aspect de l'image (ex: 16/9 ou 1.77)",image_ratio_validation_message:"Format invalide. Utilisez 'auto', '16/9', ou '1.77'.",image_fit_mode:"Mode d'ajustement de l'image",image_fit_mode_options:{cover:"Couvrir (remplir et rogner)",contain:"Contenir (ajuster à l'intérieur)"},show_channel_info:"Afficher les informations du canal (de l'attribut 'channel')",show_channel_published_date:"Afficher la dernière heure de mise à jour du canal",crop_channel_image:"Afficher l'image du canal sous forme de cercle rogné",show_channel_description:"Afficher la description du canal",max_channel_description_length:"Longueur maximale de la description du canal",show_audio_player:"Afficher le lecteur audio",audio_target:"Lire sur (facultatif, sinon dans ce navigateur)",show_item_image:"Afficher les images des éléments",show_bookmarks:"Activer les favoris pour les éléments",use_multiple_entities:"Utiliser plusieurs entités",show_source:"Afficher la source",add_entity:"Ajouter une entité",remove_entity:"Supprimer l'entité",event_single_item:"Les entités event ne contiennent que la dernière entrée du flux, la carte n'affiche donc qu'un seul élément pour elles. Pour une liste d'entrées, utilisez un capteur feedparser :"},card:{to_news_article:"Vers l'article",new_pill:"NOUVEAU",untitled:"Entrée sans titre",visit_channel:"Visiter le canal",last_updated:"Dernière mise à jour",listened:"Écouté",listened_on:"Écouté le : {date}",entity_not_found:"Entité non trouvée : {entity}",no_entries:"Aucun élément disponible dans le flux.",entity_unavailable:"Entité indisponible : {entity}",entity_no_feed:"L'entité ne contient aucune entrée de flux : {entity}",no_bookmarked_entries:"Vous n'avez aucun favori.",channel_image_alt:"Image du canal",add_bookmark:"Ajouter aux favoris",remove_bookmark:"Retirer des favoris",bookmark_failed:"Impossible d'enregistrer le favori : le stockage du navigateur est plein ou bloqué.",show_bookmarked:"Afficher les favoris",no_bookmarks_yet_tooltip:"Ajoutez un élément aux favoris pour activer ce filtre",source:"Source",show_more:"Voir plus",show_less:"Voir moins",play:"Lire",pause:"Pause",rewind:"Reculer de 15 secondes",forward:"Avancer de 30 secondes",seek:"Position de lecture",audio_target_unavailable:"Enceinte indisponible : {entity}"}}};function Oe(e,t){let i=Me[e];for(const e of t){if("object"!=typeof i||null===i)return;i=i[e]}return"string"==typeof i?i:void 0}function Ie(e,t,i={}){const o=e.language||"en",n=t.replace("component.rss-accordion.","").split("."),s=Oe(o,n)??Oe("en",n);if("string"==typeof s){let e=s;for(const t in i)e=e.replace(`{${t}}`,String(i[t]));return e}return t}const Ne=new Set(["a","abbr","b","blockquote","br","caption","code","dd","div","dl","dt","em","figcaption","figure","h1","h2","h3","h4","h5","h6","hr","i","img","li","ol","p","pre","q","s","small","span","strong","sub","sup","table","tbody","td","tfoot","th","thead","tr","u","ul"]),Le=new Set(["applet","audio","base","button","canvas","embed","form","frame","frameset","iframe","input","link","math","meta","noscript","object","option","script","select","slot","style","svg","template","textarea","title","video"]),Re={"*":new Set(["title","dir","lang"]),a:new Set(["href"]),img:new Set(["src","alt","width","height"]),td:new Set(["colspan","rowspan"]),th:new Set(["colspan","rowspan","scope"]),ol:new Set(["start"])},Ue=new Set(["href","src"]),He=new Set(["http:","https:","mailto:","tel:"]),De=/^data:image\/(?:png|jpe?g|gif|webp|avif|bmp);base64,[a-z0-9+/=\s]+$/i;function Be(e,t=!1){if(!e)return!1;const i=e.trim();if(!i)return!1;if(t&&De.test(i))return!0;try{const e=new URL(i,document.baseURI);return He.has(e.protocol)}catch{return!1}}function je(e){const t=e.tagName.toLowerCase(),i=Re[t],o=Re["*"];for(const n of[...e.attributes]){const s=n.name.toLowerCase();i?.has(s)||o.has(s)?Ue.has(s)&&!Be(n.value,"img"===t)&&e.removeAttribute(n.name):e.removeAttribute(n.name)}"a"===t&&e.hasAttribute("href")&&(e.setAttribute("target","_blank"),e.setAttribute("rel","noopener noreferrer")),"img"!==t||e.hasAttribute("src")||e.remove()}function Ke(e,t){for(const i of[...e.childNodes]){if(i.nodeType===Node.TEXT_NODE)continue;if(i.nodeType!==Node.ELEMENT_NODE){i.parentNode?.removeChild(i);continue}const e=i,o=e.tagName.toLowerCase();Le.has(o)||t&&"img"===o?e.remove():(Ke(e,t),Ne.has(o)?je(e):e.replaceWith(...e.childNodes))}}function Fe(e,t=!1){if(!e)return"";const i=(new DOMParser).parseFromString(String(e),"text/html");return Ke(i.body,t),i.body.innerHTML}const Ve=(e,t,i,o)=>{const n=new CustomEvent(t,{bubbles:!0,cancelable:!1,composed:!0,...o,detail:i});e.dispatchEvent(n)};function qe(e,t){const i=new Date(e);if(isNaN(i.getTime()))return"";const o={year:"numeric",month:"short",day:"2-digit",hour:"numeric",minute:"2-digit"};return t.locale&&("12"===t.locale.time_format?o.hour12=!0:"24"===t.locale.time_format&&(o.hour12=!1)),i.toLocaleString(t.language,o)}const We=["published","updated"];function Ge(e){for(const t of We)for(const i of[e[`${t}_iso`],e[t]]){if("string"!=typeof i||!i)continue;const e=new Date(i);if(!isNaN(e.getTime()))return e}}function Je(e){return Ge(e)?.getTime()??NaN}function Ze(e,t){const i=Je(e),o=Je(t),n=Number.isNaN(i),s=Number.isNaN(o);return n||s?Number(n)-Number(s):o-i}function Qe(e){const{entries:t,events:i,items:o}=e?.attributes??{},n=t||i||o;return Array.isArray(n)?n:void 0}function Ye(e){return e.open_behavior||(e.initial_open?"latest":"none")}function Xe(e){const t=Number.isFinite(e)&&e>0?Math.floor(e):0,i=Math.floor(t/3600),o=Math.floor(t%3600/60),n=String(t%60).padStart(2,"0");return i>0?`${i}:${String(o).padStart(2,"0")}:${n}`:`${o}:${n}`}function et(e){if(!e)return!1;return e.replace(/<(?:[^>"']|"[^"]*"|'[^']*')*>/g,"").replace(/&(nbsp|hellip|#8230|#160);/gi,"").replace(/[\s.…]+/g,"").length>0}const tt=/^rss-accordion-(bookmark|progress)-([^-]+)-(.+)$/s,it=(e,t,i)=>`rss-accordion-${e}-${t}-${i}`;function ot(){const e=Array.from({length:localStorage.length},(e,t)=>localStorage.key(t)??"");return e.flatMap(e=>{const t=tt.exec(e);return t?[{name:e,kind:t[1],owner:t[2],key:t[3]}]:[]})}const nt=e=>e.completed?1/0:e.currentTime;class st{constructor(e){this._entities=e,this._unmigrated=this._migrate().filter(t=>t.split(",").some(t=>e.includes(t)))}_migrate(){const e=new Set;try{for(const{name:t,kind:i,owner:o,key:n}of ot()){const s=o.includes(",");if(s||"bookmark"===i&&/\|(undefined|null)?$/.test(n))try{const e=localStorage.getItem(t),s=JSON.parse(e),a="bookmark"===i,r=(a&&s.source_entity_id?[s.source_entity_id]:o.split(",")).filter(e=>e).map(e=>it(i,e,a?this.getBookmarkKey(s):n));if(0===r.length||r.includes(t))continue;for(const t of r){const i=localStorage.getItem(t);(null===i||!a&&nt(s)>nt(JSON.parse(i)))&&localStorage.setItem(t,e)}localStorage.removeItem(t)}catch(i){console.error(`Error migrating ${t} in localStorage`,i),s&&e.add(o)}}}catch(e){console.error("Error reading localStorage",e)}return[...e]}_owners(e){return[...new Set([...e?[e]:[],...this._entities,...this._unmigrated])]}getAudioProgress(e,t){try{for(const i of this._owners(t)){const t=localStorage.getItem(it("progress",i,e));if(t)return JSON.parse(t)}}catch(e){console.error("Error reading audio progress from localStorage",e)}return null}setAudioProgress(e,t,i){try{localStorage.setItem(it("progress",this._owners(i)[0],e),JSON.stringify(t))}catch(e){console.error("Error saving audio progress to localStorage",e)}}getBookmarkKey(e){if("string"==typeof e.id&&e.id)return e.id;const t=e.published??e.updated,i=`${e.link}|${t}`;return t?i:e.link?`${i}|${e.title}`:`${i}|${e.title}|${e.summary??""}`}_bookmarkStorageKeys(e){const t=[this.getBookmarkKey(e),`${e.link}|${e.published}`];return this._owners(e.source_entity_id).flatMap(e=>t.map(t=>it("bookmark",e,t)))}isBookmarked(e){try{return this._bookmarkStorageKeys(e).some(e=>null!==localStorage.getItem(e))}catch(e){return console.error("Error reading bookmark from localStorage",e),!1}}setBookmark(e,t){const i=this._bookmarkStorageKeys(e);try{return t?localStorage.setItem(i[0],JSON.stringify(e)):i.forEach(e=>localStorage.removeItem(e)),!0}catch(e){return console.error("Error saving bookmark to localStorage",e),!1}}getBookmarkedItems(){const e=[];try{const t=this._owners();for(const{name:i,kind:o,owner:n}of ot())if("bookmark"===o&&t.includes(n))try{const t=JSON.parse(localStorage.getItem(i));n.includes(",")||(t.source_entity_id=n),t.source_entity_id&&!this._entities.includes(t.source_entity_id)||e.push(t)}catch(e){console.error(`Error parsing bookmarked item from localStorage for key: ${i}`,e)}}catch(e){console.error("Error reading bookmarks from localStorage",e)}return e}}class at extends EventTarget{constructor(e=new Audio){super(),this._audio=e,this._audio.preload="metadata";const t=()=>{this.dispatchEvent(new Event("change"))};for(const e of["play","pause","durationchange","seeked","emptied"])this._audio.addEventListener(e,t);this._audio.addEventListener("loadedmetadata",()=>{this._restoreProgress(),t()}),this._audio.addEventListener("timeupdate",()=>{this._saveProgress(),t()}),this._audio.addEventListener("ended",()=>{this._markCompleted(),t()})}get state(){const e=this._audio.duration;return{url:this._track?.url,playing:!!this._track&&!this._audio.paused&&!this._audio.ended,position:this._audio.currentTime||0,duration:Number.isFinite(e)?e:0}}async play(e){this._track?.url!==e.url?(this._track=e,this._lastSave=void 0,this._audio.src=e.url):this._track=e,this._updateMediaSession();try{await this._audio.play()}catch(e){console.warn("rss-accordion: playback failed",e)}}pause(){this._audio.pause()}seek(e){if(!this._track)return;const t=this.state.duration;this._audio.currentTime=Math.max(0,t?Math.min(e,t):e),this._lastSave=void 0,this._saveProgress()}_restoreProgress(){if(!this._track)return;const e=this._track.storage.getAudioProgress(this._track.url,this._track.entityId);e&&!e.completed&&e.currentTime>0&&(this._audio.currentTime=e.currentTime)}_saveProgress(){if(!this._track)return;const e=Date.now();if(void 0!==this._lastSave&&e-this._lastSave<=5e3)return;if(0===this._audio.currentTime)return;const{storage:t,url:i,entityId:o}=this._track,n=t.getAudioProgress(i,o)||{currentTime:0,completed:!1};n.completed||(t.setAudioProgress(i,{...n,currentTime:this._audio.currentTime,duration:this.state.duration||n.duration},o),this._lastSave=e)}_markCompleted(){if(!this._track)return;const{storage:e,url:t,entityId:i}=this._track,o=e.getAudioProgress(t,i)||{currentTime:0,completed:!1};e.setAudioProgress(t,{...o,currentTime:0,completed:!0,completedAt:(new Date).toISOString()},i)}_updateMediaSession(){if(!this._track||"undefined"==typeof navigator||!("mediaSession"in navigator))return;const e=navigator.mediaSession;"undefined"!=typeof MediaMetadata&&(e.metadata=new MediaMetadata({title:this._track.title,artist:this._track.artist??"",artwork:this._track.artwork?[{src:this._track.artwork}]:[]}));const t=[["play",()=>{this._audio.play()}],["pause",()=>this.pause()],["seekbackward",e=>this.seek(this.state.position-(e.seekOffset??15))],["seekforward",e=>this.seek(this.state.position+(e.seekOffset??30))],["seekto",e=>void 0!==e.seekTime&&this.seek(e.seekTime)]];for(const[i,o]of t)try{e.setActionHandler(i,o)}catch{}}}const rt=Symbol.for("rss-accordion.audio-player");function lt(){const e=window;return e[rt]??=new at}function ct(e,t=Date.now()){if(!e)return{playing:!1,position:0,duration:0};const i=e.attributes,o="playing"===e.state,n=Number(i.media_duration)||0;let s=Number(i.media_position)||0;const a=Date.parse(i.media_position_updated_at);return o&&Number.isFinite(a)&&(s+=Math.max(0,(t-a)/1e3)),n&&(s=Math.min(s,n)),{url:i.media_content_id,playing:o,position:s,duration:n}}const dt=r`﻿:host{display:flex;flex-direction:column;height:100%}ha-card{display:flex;flex:1;flex-direction:column;height:100%}.card-content{flex:1;min-height:0;overflow-y:auto;padding:16px}.warning{color:var(--error-color);padding:16px}.channel-info{align-items:center;border-bottom:1px solid var(--divider-color);display:flex;gap:16px;margin-bottom:8px;padding-bottom:16px}.channel-info .channel-image{border-radius:0;height:auto;object-fit:contain;width:calc(25% - 8px)}.channel-info .channel-text{display:flex;flex-direction:column;flex-grow:1;justify-content:center;min-width:0}.channel-info .channel-title{color:var(--primary-text-color);font-size:1.2em;font-weight:bold;margin:0 0 4px 0}.channel-info .channel-description-container{display:flex;flex-direction:column;gap:4px;margin:0 0 8px 0;position:relative;transition:all .3s cubic-bezier(0.4, 0, 0.2, 1)}.channel-info .channel-description-container .channel-description{color:var(--secondary-text-color);font-size:.9em;line-height:1.5;margin:0;transition:all .3s cubic-bezier(0.4, 0, 0.2, 1)}.channel-info .channel-description-container .toggle-description{align-items:center;align-self:flex-start;background:none;border:none;color:var(--primary-color);cursor:pointer;display:flex;font-size:.85em;font-weight:bold;gap:4px;padding:4px 0;transition:all .2s ease}.channel-info .channel-description-container .toggle-description::after{content:"▸";display:inline-block;font-size:.8em;transform:rotate(90deg);transition:transform .3s ease}.channel-info .channel-description-container .toggle-description:hover{opacity:.8}.channel-info .channel-description-container .toggle-description:active{transform:scale(0.98)}.channel-info .channel-description-container:not(.expanded) .channel-description{overflow:hidden}.channel-info .channel-description-container.expanded .channel-description{color:var(--primary-text-color)}.channel-info .channel-description-container.expanded .toggle-description::after{transform:rotate(-90deg)}.channel-info .channel-published{color:var(--secondary-text-color);font-size:.85em;margin:-4px 0 8px 0}.channel-info .channel-published .label{font-weight:bold;margin-right:4px}.channel-info .channel-actions{align-items:center;container-type:inline-size;display:flex;gap:8px;justify-content:space-between;margin-top:8px}.channel-info .channel-link{color:var(--primary-color);flex-shrink:0;font-weight:bold;text-decoration:none}.channel-info .channel-link:hover{text-decoration:underline}.channel-info.cropped-image{align-items:center;flex-direction:row}.channel-info.cropped-image .channel-image{border-radius:50%;flex-shrink:0;height:60px;margin-bottom:0;object-fit:cover;width:60px}.accordion-header{cursor:pointer;font-weight:bold;list-style:none;padding:12px 0;padding-left:20px;position:relative}.accordion-header::-webkit-details-marker{display:none}.accordion-header::before{content:"▸";left:0;position:absolute;top:50%;transform:translateY(-50%);transition:transform .2s ease-in-out}.accordion-header .header-main{align-items:center;display:grid;gap:8px;grid-template-columns:1fr auto;width:100%}.accordion-header .header-main .header-badges{align-items:center;display:flex;gap:8px}.accordion-header .header-main .title-link{color:var(--primary-text-color);cursor:default;overflow-wrap:break-word;pointer-events:none;text-decoration:none;white-space:normal}.accordion-header .header-main .title-link:visited{color:var(--secondary-text-color)}.accordion-header .header-main .new-pill{background-color:var(--primary-color);border-radius:10px;color:var(--text-primary-color);font-size:.7em;font-weight:bold;padding:2px 8px}.accordion-header .header-main .bookmark-button{background:none;border:none;color:var(--accent-color);cursor:pointer;font:inherit;padding:0}.accordion-content{color:var(--secondary-text-color);font-size:.9em;max-height:0;overflow:hidden;padding:0 0 0 20px;transition:max-height .3s ease-in-out,padding-bottom .3s ease-in-out}.accordion-content .item-published{color:var(--secondary-text-color);font-size:1em;margin-bottom:1em}.accordion-content .item-source{color:var(--secondary-text-color);font-size:.9em;font-weight:500;margin-bottom:8px}.accordion-content .item-image{border-radius:var(--ha-card-border-radius, 4px);display:block;height:auto;margin-bottom:1em;max-width:100%}.accordion-content .item-link{color:var(--primary-color);display:inline-block;font-weight:bold;margin-top:8px;text-decoration:none}.accordion-content .item-link:hover{text-decoration:underline}.accordion-item{border-bottom:1px solid var(--divider-color)}.accordion-item:last-of-type{border-bottom:none}.accordion-item[open]>.accordion-header::before{transform:translateY(-50%) rotate(90deg)}.accordion-item[open]>.accordion-content{padding-bottom:12px}.accordion-item.loading>.accordion-header .header-main .new-pill{display:none}.accordion-item.loading>.accordion-header .header-main::after{animation:spin 1s linear infinite;border:2px solid var(--primary-color);border-radius:50%;border-top-color:rgba(0,0,0,0);content:"";display:inline-block;flex-shrink:0;height:16px;margin-left:8px;width:16px}@keyframes spin{to{transform:rotate(360deg)}}.audio-player-container{margin-bottom:1em}.audio-player{align-items:center;background:var(--secondary-background-color);border-radius:28px;display:flex;gap:4px;padding:6px 8px 6px 6px}.audio-button{align-items:center;background:none;border:none;border-radius:50%;color:var(--primary-text-color);cursor:pointer;display:inline-flex;flex:none;height:36px;justify-content:center;padding:0;width:36px}.audio-button:hover:not(:disabled){background:rgba(127,127,127,.15)}.audio-button:disabled{color:var(--disabled-text-color);cursor:default}.audio-button.audio-play{background:var(--primary-color);color:var(--text-primary-color, #fff)}.audio-button.audio-play:hover:not(:disabled){background:var(--primary-color);filter:brightness(1.1)}.audio-button.audio-play:disabled{background:var(--disabled-text-color)}.audio-track{display:flex;flex:1 1 auto;flex-direction:column;gap:2px;min-width:0;padding:0 4px}.audio-seek{accent-color:var(--primary-color);margin:0;width:100%}.audio-time{color:var(--secondary-text-color);display:flex;font-size:.8em;font-variant-numeric:tabular-nums;justify-content:space-between;line-height:1.2}.audio-target{align-items:center;color:var(--secondary-text-color);display:flex;font-size:.85em;gap:4px;margin-top:4px}.audio-target ha-icon{--mdc-icon-size: 16px}.audio-target.unavailable{color:var(--error-color)}.listened-icon{color:var(--primary-color);vertical-align:middle}.bookmark-filter-button{--wa-color-border-loud: var(--divider-color);--wa-color-on-quiet: var(--primary-text-color);--ha-font-size-m: 12px;--icon-color: var(--primary-text-color)}.bookmark-filter-button ha-icon{--mdc-icon-size: 12px;margin-right:.5em;transform:translate(0, -1px)}.bookmark-filter-button.active{--wa-color-on-loud: var(--text-primary-color);--button-color-fill-loud-hover: var(--accent-color);--wa-color-fill-loud: var(--accent-color);--icon-color: var(--text-primary-color)}.bookmark-filter-button[disabled]{color:var(--disabled-text-color);cursor:not-allowed}@container (max-width: 245px){.bookmark-filter-button ha-icon{--mdc-icon-size: 14px;margin-right:0;transform:none}.bookmark-filter-button .button-text{display:none}}:host img.image-failed{display:none}`,ht="rss-accordion",ut=`${ht}-editor`;function _t(e,t){return t.startsWith("event.")||void 0!==Qe(e?.[t])}const pt="feedreader",mt=[{type:"device"},{type:"entity"}],gt={max_items:5};class ft extends ce{constructor(){super(...arguments),this._showOnlyBookmarks=!1,this._isDescriptionExpanded=!1,this._entities=[],this._renderedAudioUrls=new Map,this._targetSeenMidway=new Set,this._openKeys=new Set,this._seenKeys=new Set,this._latestOpened=!1,this._lastReported=new Map,this._onPlayerChange=()=>{if(this._config?.audio_target)return;const{url:e,playing:t}=lt().state,i=this._lastPlayerUrl;this._lastPlayerUrl=e,(e&&this._renderedAudioUrls.has(e)||i&&this._renderedAudioUrls.has(i))&&(t&&e===i?this._renderAudio(e):this.requestUpdate())}}setConfig(e){if(!e||!e.entity&&(!e.entities||0===e.entities.length))throw new Error("You need to define an entity or a list of entities");this._config=e,e.entities&&e.entities.length>0?this._entities=[...e.entities]:e.entity?this._entities=[e.entity]:this._entities=[],this._storageHelper=new st(this._entities),this._startRefreshTimer()}static async getConfigElement(){const e=window.loadCardHelpers;if(!e)throw new Error("This card requires Home Assistant 2026.4+ and `loadCardHelpers` is not available.");const t=await e(),i=await t.createCardElement({type:"entities",entities:[]});return await i.constructor.getConfigElement(),await Promise.resolve().then(function(){return wt}),document.createElement(ut)}static getStubConfig(e,t){return{entity:(t?.length?t:Object.keys(e?.states??{})).find(t=>_t(e?.states,t))??"sensor.your_rss_feed_sensor",...gt}}getCardSize(){if(!this.hass||0===this._entities.length)return 1;const e=this._getAllDisplayableItems().length,t=this._config.max_items??e,i=Math.min(e,t);let o=(this._config.title?1:0)+(i||1);const n=this._entities.length>0?this.hass.states[this._entities[0]]:void 0,s=n?.attributes.channel;return this._shouldRenderChannelInfo(s)&&(o+=2),o}getGridOptions(){return{columns:"full",min_columns:6,rows:"auto",min_rows:1}}connectedCallback(){super.connectedCallback(),this._resizeObserver||(this._resizeObserver=new ResizeObserver(()=>this._handleResize())),this._resizeObserver.observe(this),this._startRefreshTimer(),lt().addEventListener("change",this._onPlayerChange)}disconnectedCallback(){super.disconnectedCallback(),this._resizeObserver&&this._resizeObserver.disconnect(),this._stopRefreshTimer(),this._stopTargetTicker(),lt().removeEventListener("change",this._onPlayerChange)}_startRefreshTimer(){this._stopRefreshTimer(),this._lastReported.clear(),this.isConnected&&this._config?.refresh_interval&&this._config.refresh_interval>0&&(this._refreshTimer=window.setInterval(()=>{this._refreshEntities()},60*this._config.refresh_interval*1e3))}_stopRefreshTimer(){this._refreshTimer&&(clearInterval(this._refreshTimer),this._refreshTimer=void 0)}async _refreshEntities(){if(this.hass&&!document.hidden)try{await Promise.all(this._entities.map(e=>this._refreshEntity(e)))}catch(e){console.error("Failed to refresh RSS feed entities:",e)}}async _refreshEntity(e){const t=this._lastReported.get(e),i=t&&await this._fetchLastReported(e);i&&i!==t?this._lastReported.set(e,i):(await this.hass.callService("homeassistant","update_entity",{entity_id:e}),this._lastReported.set(e,await this._fetchLastReported(e)))}_fetchLastReported(e){return new Promise(t=>{const i=this.hass.connection.subscribeMessage(({result:e})=>{t(e),i.then(e=>e()).catch(()=>{})},{type:"render_template",template:"{{ states[entity_id].last_reported }}",variables:{entity_id:e}});i.catch(()=>t(void 0))})}_handleResize(){this.shadowRoot?.querySelectorAll(".accordion-item[open]").forEach(e=>{this._measureOpenPanel(e,!1)})}async _measureOpenPanel(e,t){const i=e.querySelector(".accordion-content");if(!i)return;const o=Array.from(i.querySelectorAll("img")).filter(e=>!e.complete);o.length>0&&(e.classList.add("loading"),await Promise.all(o.map(e=>new Promise(t=>{e.addEventListener("load",t,{once:!0}),e.addEventListener("error",t,{once:!0})}))),e.classList.remove("loading"));const n=e.dataset.key;(void 0===n||this._openKeys.has(n))&&(t||(i.style.transition="none"),requestAnimationFrame(()=>{i.style.maxHeight=`${i.scrollHeight}px`,t||requestAnimationFrame(()=>i.style.removeProperty("transition"))}))}shouldUpdate(e){if(e.has("_config"))return!0;const t=e.get("hass");if(t){let e=!1;for(const i of this._entities)if(t.states[i]!==this.hass.states[i]){e=!0;break}const i=this._config.audio_target;return i&&t.states[i]!==this.hass.states[i]&&(e=!0),!(!e&&t.language===this.hass.language&&t.formatEntityName===this.hass.formatEntityName)}return!0}updated(e){if(super.updated(e),!this._config)return;this._renderAudio(),this._syncTarget();const t="all"===Ye(this._config);this._pruneKeys(),this._enforceSingleOpen(),this.shadowRoot?.querySelectorAll(".accordion-item").forEach(e=>{const i=e.dataset.key;if(void 0===i)return;const o=!this._seenKeys.has(i);if(this._seenKeys.add(i),t&&o)return void this._openAccordion(e);const n=e.querySelector(".accordion-content");n&&(this._openKeys.has(i)?(e.setAttribute("open",""),this._measureOpenPanel(e,!1)):e.open&&!e.classList.contains("closing")&&(e.removeAttribute("open"),n.style.maxHeight="0px"))}),"latest"!==Ye(this._config)||this._latestOpened||setTimeout(()=>{const e=this.shadowRoot?.querySelector(".accordion-item");e&&!this._latestOpened&&(this._latestOpened=!0,e.open||this._openAccordion(e))},0)}_pruneKeys(){const e=this._getAllDisplayableItems();if(0===e.length)return;const t=new Set(e.map(e=>this._storageHelper.getBookmarkKey(e)));for(const e of[this._openKeys,this._seenKeys])for(const i of e)t.has(i)||e.delete(i)}_enforceSingleOpen(){if(this._config.allow_multiple||"all"===Ye(this._config)||this._openKeys.size<=1)return;const e=[...this._openKeys];this._openKeys=new Set([e[e.length-1]])}async _onSummaryClick(e){const t=e.target;if(t.closest&&t.closest("a.title-link"))return;e.preventDefault();const i=e.currentTarget.closest(".accordion-item");i&&(i.open?this._closeAccordion(i):await this._openAccordion(i))}_closeAccordion(e){e.classList.remove("loading");const t=e.dataset.key;t&&this._openKeys.delete(t);const i=e.querySelector(".accordion-content");if(!i)return;if("0px"===getComputedStyle(i).maxHeight)return void e.removeAttribute("open");i.style.maxHeight="0px",e.classList.add("closing");const o=()=>{e.classList.remove("closing"),e.removeAttribute("open"),i.removeEventListener("transitionend",o)};i.addEventListener("transitionend",o)}async _openAccordion(e){if(!e.querySelector(".accordion-content"))return;this._config.allow_multiple||"all"===Ye(this._config)||this.shadowRoot?.querySelectorAll(".accordion-item[open]").forEach(t=>{t!==e&&this._closeAccordion(t)}),e.classList.remove("closing"),e.setAttribute("open","");const t=e.dataset.key;t&&(this._openKeys.delete(t),this._openKeys.add(t)),await this._measureOpenPanel(e,!0)}_targetStateObj(){const e=this._config?.audio_target;return e?this.hass?.states[e]:void 0}_playbackFor(e,t){const i=this._config.audio_target,o=this._targetStateObj(),n=i?ct(o):lt().state,s=!i||function(e){return!!e&&"unavailable"!==e.state&&"unknown"!==e.state}(o);if(n.url===e)return{...n,active:!0,available:s,canSeek:s&&(!i||this._targetCanSeek())};const a=this._storageHelper.getAudioProgress(e,t);return{url:e,playing:!1,position:a&&!a.completed?a.currentTime:0,duration:a?.duration??0,active:!1,available:s,canSeek:!1}}_togglePlay(e,t){this._playbackFor(t).playing?this._pauseEpisode():this._playEpisode(e,t)}_playEpisode(e,t){const{image:i}=e,o={url:t,title:e.title?.trim()||Ie(this.hass,"component.rss-accordion.card.untitled"),artist:this._getItemSourceName(e)||void 0,artwork:Be(i,!0)?i:void 0,storage:this._storageHelper,entityId:e.source_entity_id};if(!this._config.audio_target)return void lt().play(o);const n=this._targetStateObj();if(ct(n).url===t&&"paused"===n?.state)return void this._callTarget("media_play");const s=this._storageHelper.getAudioProgress(t,e.source_entity_id);this._pendingTargetSeek=s&&!s.completed&&s.currentTime>0?{url:t,position:s.currentTime,until:Date.now()+3e4}:void 0,this._lastTargetSave=void 0,this._targetStartedAt={url:t,at:Date.now()},this._targetSeenMidway.delete(t),this._callTarget("play_media",{media_content_id:t,media_content_type:"music",extra:{title:o.title,...o.artwork?{thumb:o.artwork}:{}}})}_pauseEpisode(){this._config.audio_target?this._callTarget("media_pause"):lt().pause()}_seekEpisode(e,t){const i=this._playbackFor(e);if(!i.active||!i.canSeek)return;const o=Math.max(0,i.duration?Math.min(t,i.duration):t);this._config.audio_target?this._seekTarget(o,!0):lt().seek(o)}_skipEpisode(e,t){this._seekEpisode(e,this._playbackFor(e).position+t)}_onSeekInput(e,t){this._scrub={url:t,value:Number(e.target.value)}}_onSeekChange(e,t){this._scrub=void 0,this._seekEpisode(t,Number(e.target.value))}_callTarget(e,t={},i=!0){const o=this._config.audio_target;return o&&this.hass?this.hass.callService("media_player",e,{entity_id:o,...t},void 0,i).then(()=>!0).catch(t=>(console.error(`rss-accordion: media_player.${e} on ${o} failed`,t),!1)):Promise.resolve(!1)}_targetCanSeek(){const e=this._config.audio_target;return!!e&&this._seekFailedOn!==e&&(t=this._targetStateObj(),!!(2&(Number(t?.attributes.supported_features)||0)));var t}_seekTarget(e,t){const i=this._config.audio_target;this._callTarget("media_seek",{seek_position:e},t).then(e=>{!e&&i&&(this._seekFailedOn=i,this.requestUpdate())})}_syncTarget(){const e=ct(this._targetStateObj()),t=this._pendingTargetSeek;t&&Date.now()>t.until?this._pendingTargetSeek=void 0:t&&e.url===t.url&&e.playing&&(this._pendingTargetSeek=void 0,this._targetCanSeek()&&e.position<t.position-2&&(this._seekTarget(t.position,!1),this._lastTargetSave=Date.now()));const i=!!e.url&&this._renderedAudioUrls.has(e.url);this._config.audio_target&&i&&e.playing&&this.isConnected?this._startTargetTicker():this._stopTargetTicker()}_startTargetTicker(){void 0===this._targetTicker&&(this._targetTicker=window.setInterval(()=>{this._saveTargetProgress(),this._renderAudio(ct(this._targetStateObj()).url)},1e3))}_stopTargetTicker(){void 0!==this._targetTicker&&(clearInterval(this._targetTicker),this._targetTicker=void 0)}_saveTargetProgress(){const e=this._targetStateObj(),t=ct(e),i=t.url;if(!i||!t.playing||!this._renderedAudioUrls.has(i))return;const o=Date.parse(e?.attributes.media_position_updated_at),n=this._targetStartedAt;if(n?.url===i&&!(o>=n.at))return;if(t.duration&&Number(e?.attributes.media_position)>t.duration+1)return;const s=!!t.duration&&t.position>=t.duration-10;if(s||this._targetSeenMidway.add(i),this._pendingTargetSeek?.url===i)return;const a=Date.now();if(void 0!==this._lastTargetSave&&a-this._lastTargetSave<=5e3)return;this._lastTargetSave=a;const r=this._renderedAudioUrls.get(i),l=this._storageHelper.getAudioProgress(i,r)||{currentTime:0,completed:!1};l.completed||(s&&this._targetSeenMidway.has(i)?(this._storageHelper.setAudioProgress(i,{...l,currentTime:0,completed:!0,completedAt:(new Date).toISOString(),duration:t.duration},r),this.requestUpdate()):!s&&t.position>0&&this._storageHelper.setAudioProgress(i,{...l,currentTime:t.position,duration:t.duration||l.duration},r))}_renderAudio(e){this.shadowRoot?.querySelectorAll(".audio-player-container").forEach(t=>{const i=t.item.audio;e&&i!==e||re(this._renderAudioControls(t.item,i),t)})}_renderAudioControls(e,t){const i=(e,t)=>Ie(this.hass,`component.rss-accordion.card.${e}`,t),o=this._playbackFor(t,e.source_entity_id),n=this._scrub?.url===t?this._scrub.value:o.position,s=this._config.audio_target,a=s?this._getEntityName(s):s;return F`
      <div class="audio-player ${o.active?"active":""}">
        <button
          class="audio-button audio-play"
          ?disabled=${!o.available}
          aria-label=${o.playing?i("pause"):i("play")}
          title=${o.playing?i("pause"):i("play")}
          @click=${()=>this._togglePlay(e,t)}
        >
          <ha-icon icon=${o.playing?"mdi:pause":"mdi:play"}></ha-icon>
        </button>
        <button
          class="audio-button audio-rewind"
          ?disabled=${!o.canSeek}
          aria-label=${i("rewind")}
          title=${i("rewind")}
          @click=${()=>this._skipEpisode(t,-15)}
        >
          <ha-icon icon="mdi:rewind-15"></ha-icon>
        </button>
        <div class="audio-track">
          <input
            class="audio-seek"
            type="range"
            min="0"
            max=${Math.floor(o.duration)||0}
            step="1"
            .value=${String(Math.floor(n))}
            ?disabled=${!o.canSeek||!o.duration}
            aria-label=${i("seek")}
            @input=${e=>this._onSeekInput(e,t)}
            @change=${e=>this._onSeekChange(e,t)}
          />
          <div class="audio-time">
            <span class="audio-position">${Xe(n)}</span>
            <span class="audio-duration">${o.duration?Xe(o.duration):"--:--"}</span>
          </div>
        </div>
        <button
          class="audio-button audio-forward"
          ?disabled=${!o.canSeek}
          aria-label=${i("forward")}
          title=${i("forward")}
          @click=${()=>this._skipEpisode(t,30)}
        >
          <ha-icon icon="mdi:fast-forward-30"></ha-icon>
        </button>
      </div>
      ${s?F`<div class="audio-target ${o.available?"":"unavailable"}">
              <ha-icon icon=${o.available?"mdi:speaker":"mdi:speaker-off"}></ha-icon>
              <span> ${o.available?a:i("audio_target_unavailable",{entity:s})} </span>
            </div>`:""}
    `}_toggleBookmark(e,t){e.stopPropagation(),e.preventDefault();const i=this._storageHelper.isBookmarked(t);this._storageHelper.setBookmark(t,!i)||Ve(this,"hass-notification",{message:Ie(this.hass,"component.rss-accordion.card.bookmark_failed")}),this.requestUpdate()}_getAllDisplayableItems(){const e=new Map;if(this._config.show_bookmarks){const t=this._storageHelper.getBookmarkedItems();for(const i of t)e.set(this._storageHelper.getBookmarkKey(i),i)}const t=this._getFeedItems();for(const i of t)e.set(this._storageHelper.getBookmarkKey(i),i);const i=Array.from(e.values());return i.sort(Ze),i}_getFeedItems(){const e=[];for(const t of this._entities){const i=this.hass.states[t];if(!i)continue;const o=Qe(i);if(o){let i=[...o].sort(Ze);this._config.max_items_per_entity&&(i=i.slice(0,this._config.max_items_per_entity));const n=i.map(e=>({...e,source_entity_id:t}));e.push(...n)}else if(t.startsWith("event.")){const{title:o,link:n,summary:s,description:a,image:r}=i.attributes;"string"==typeof o&&"string"==typeof n&&e.push({title:o,link:n,summary:s??void 0,description:a??void 0,image:r??void 0,...this._config.description_attribute?{[this._config.description_attribute]:i.attributes[this._config.description_attribute]}:{},published:i.state,source_entity_id:t})}}return e}_getEntityName(e){const t=this.hass.states[e];return t&&(this.hass.formatEntityName?.(t,mt)||t.attributes.friendly_name)||e}_getItemSourceName(e){const t=e.source_entity_id?this._getEntityName(e.source_entity_id):"";let i="";return e.source&&"string"==typeof e.source?i=e.source:e.category&&("string"==typeof e.category&&(i=e.category),Array.isArray(e.category)&&(i=e.category.join(", "))),this._entities.length>1?i?`${t} (${i})`:t:i||t}_shouldRenderChannelInfo(e){return!(!this._config.show_channel_info||!e)&&!!(e.title||!1!==this._config.show_channel_description&&(e.description||e.subtitle)||e.image||e.link||this._config.show_published_date&&(e.published||e.updated))}_renderChannelActions(e,t){return F`
      <div class="channel-actions">
        ${e&&Be(e)?F`<a class="channel-link" href="${e}" target="_blank" rel="noopener noreferrer"
                >${Ie(this.hass,"component.rss-accordion.card.visit_channel")}</a
              >`:""}
        ${this._renderBookmarkFilter(t)}
      </div>
    `}_renderChannelInfo(e,t){if(!e)return F``;const i=e.title,o=e.link,n=e.description||e.subtitle;let s;if(n){const e=(new DOMParser).parseFromString(n,"text/html");e.querySelectorAll("script, style, noscript").forEach(e=>e.remove()),s=e.body.textContent?.replace(/\s+/g," ").trim()}const a=e.image,r=Be(a,!0)?a:void 0,l=void 0!==r&&this._failedChannelImage===r,c=Ge(e),d=c?qe(c,this.hass):void 0;return F`
      <div class="channel-info ${this._config.crop_channel_image&&!l?"cropped-image":""}">
        ${r?F`<img
                class="channel-image"
                src="${r}"
                alt="${i||Ie(this.hass,"component.rss-accordion.card.channel_image_alt")}"
                @error=${this._onChannelImageError}
                @load=${this._onChannelImageLoad}
              />`:""}
        <div class="channel-text">
          ${i?F`<h2 class="channel-title">${i}</h2>`:""}
          ${this._config.show_published_date&&d?F`<p class="channel-published">
                  <span class="label">${Ie(this.hass,"component.rss-accordion.card.last_updated")}:</span>
                  ${d}
                </p>`:""}
          ${!1!==this._config.show_channel_description&&s?F`<div
                  class="channel-description-container ${this._isDescriptionExpanded?"expanded":""}"
                  style="${this._isDescriptionExpanded?"max-height: 1000px":""}"
                >
                  <p class="channel-description">
                    ${this._isDescriptionExpanded?s:(h=s,u=this._config.max_channel_description_length??180,h.length<=u?h:h.substring(0,u).trim()+"...")}
                  </p>
                  ${s.length>(this._config.max_channel_description_length??180)?F`<button class="toggle-description" @click=${this._toggleDescription}>
                          ${Ie(this.hass,this._isDescriptionExpanded?"component.rss-accordion.card.show_less":"component.rss-accordion.card.show_more")}
                        </button>`:""}
                </div>`:""}
          ${this._renderChannelActions(o,t)}
        </div>
      </div>
    `;var h,u}_onImageError(e){e.target.classList.add("image-failed")}_onImageLoad(e){e.target.classList.remove("image-failed")}_onChannelImageError(e){const t=e.target;t.classList.add("image-failed"),this._failedChannelImage=t.getAttribute("src")??void 0}_onChannelImageLoad(e){e.target.classList.remove("image-failed"),this._failedChannelImage=void 0}_toggleDescription(){this._isDescriptionExpanded=!this._isDescriptionExpanded}_attributeText(e){if("string"==typeof e)return e;return(Array.isArray(e)?e:e&&"object"==typeof e?[e]:[]).map(e=>"string"==typeof e?e:e?.value).filter(e=>"string"==typeof e&&et(e)).join("\n")}_getItemContent(e){const t=this._config.description_attribute,i=t?this._attributeText(e[t]):"";return et(i)?i:et(e.summary)?e.summary:e.description||e.summary||""}_renderItem(e){const t=!1!==this._config.show_item_image&&Be(e.image,!0),i=Fe(this._getItemContent(e),t),o=Ge(e),n=o?qe(o,this.hass):"",s=this._config.new_pill_duration_hours??1,a=o?(Date.now()-o.getTime())/6e4:NaN,r=a>=0&&a<60*s,l=this._storageHelper.isBookmarked(e),c=e.audio;c&&!1!==this._config.show_audio_player&&this._renderedAudioUrls.set(c,e.source_entity_id);const d=c?this._storageHelper.getAudioProgress(c,e.source_entity_id):null,h=d?.completed??!1;let u=Ie(this.hass,"component.rss-accordion.card.listened");if(h&&d?.completedAt){const e=qe(d.completedAt,this.hass);e&&(u=Ie(this.hass,"component.rss-accordion.card.listened_on",{date:e}))}const _={aspectRatio:this._config.image_ratio,objectFit:this._config.image_fit_mode||"cover"},p=e.title?.trim()||Ie(this.hass,"component.rss-accordion.card.untitled");return F`
      <details class="accordion-item" data-key=${this._storageHelper.getBookmarkKey(e)}>
        <summary class="accordion-header" @click=${this._onSummaryClick}>
          <div class="header-main">
            ${Be(e.link)?F`<a class="title-link" href="${e.link}" target="_blank" rel="noopener noreferrer">
                    ${p}
                  </a>`:F`<span class="title-link">${p}</span>`}
            <div class="header-badges">
              ${this._config.show_bookmarks?F`<button
                      type="button"
                      class="bookmark-button"
                      aria-pressed=${l?"true":"false"}
                      aria-label=${Ie(this.hass,"component.rss-accordion.card.add_bookmark")}
                      title="${Ie(this.hass,l?"component.rss-accordion.card.remove_bookmark":"component.rss-accordion.card.add_bookmark")}"
                      @click=${t=>this._toggleBookmark(t,e)}
                    >
                      <ha-icon icon=${l?"mdi:star":"mdi:star-outline"}></ha-icon>
                    </button>`:""}
              ${r?F`<span class="new-pill">${Ie(this.hass,"component.rss-accordion.card.new_pill")}</span>`:""}
              ${c&&h?F`<ha-icon
                      class="listened-icon"
                      icon="mdi:check-circle-outline"
                      title="${u}"
                    ></ha-icon>`:""}
            </div>
          </div>
        </summary>
        <div class="accordion-content">
          ${(void 0!==this._config.show_source?this._config.show_source:this._entities.length>1)&&(e.source_entity_id||e.category||e.source)?F`<div class="item-source">
                  ${Ie(this.hass,"component.rss-accordion.card.source")}: ${this._getItemSourceName(e)}
                </div>`:""}
          ${n?F`<div class="item-published">${n}</div>`:""}
          ${t?F`<img
                  class="item-image"
                  src="${e.image}"
                  alt="${p}"
                  style=${ke(_)}
                  @error=${this._onImageError}
                  @load=${this._onImageLoad}
                />`:""}
          ${!1!==this._config.show_audio_player&&e.audio?F`<div class="audio-player-container" .item=${e}></div>`:""}
          ${et(i)||/<img/i.test(i)?F`<div class="item-summary" .innerHTML=${i}></div>`:""}
          ${Be(e.link)?F`<a class="item-link" href="${e.link}" target="_blank" rel="noopener noreferrer">
                  ${Ie(this.hass,"component.rss-accordion.card.to_news_article")}
                </a>`:""}
        </div>
      </details>
    `}render(){if(this._renderedAudioUrls.clear(),!this._config||!this.hass)return F``;if(0===this._entities.length)return F`
        <ha-card .header=${this._config.title}>
          <div class="card-content warning">
            ${Ie(this.hass,"component.rss-accordion.card.entity_not_found",{entity:"No entity configured"})}
          </div>
        </ha-card>
      `;if(!this._entities.some(e=>this.hass.states[e]))return F`
        <ha-card .header=${this._config.title}>
          <div class="card-content warning">
            ${Ie(this.hass,"component.rss-accordion.card.entity_not_found",{entity:this._entities.join(", ")})}
          </div>
        </ha-card>
      `;const e=this.hass.states[this._entities[0]],t=e?.attributes.channel;let i=this._getAllDisplayableItems();const o=!(!this._config.show_bookmarks||!i.some(e=>this._storageHelper.isBookmarked(e))),n=this._shouldRenderChannelInfo(t);this._config.show_bookmarks&&this._showOnlyBookmarks&&(i=i.filter(e=>this._storageHelper.isBookmarked(e)));const s=this._config.max_items??i.length,a=i.slice(0,s);return 0===a.length?this._showOnlyBookmarks?F`
          <ha-card .header=${this._config.title}>
            <div class="card-content">
              ${n?this._renderChannelInfo(t,o):this._renderChannelActions(void 0,o)}
              <i>${Ie(this.hass,"component.rss-accordion.card.no_bookmarked_entries")}</i>
            </div>
          </ha-card>
        `:F`<ha-card .header=${this._config.title}>${this._renderEmptyState()}</ha-card>`:F`
      <ha-card .header=${this._config.title}>
        <div class="card-content">
          ${n?this._renderChannelInfo(t,o):this._renderChannelActions(void 0,o)}
          ${Pe(a,e=>this._storageHelper.getBookmarkKey(e),e=>this._renderItem(e))}
        </div>
      </ha-card>
    `}_renderEmptyState(){const e=this._entities.filter(e=>this.hass.states[e]),t=e.filter(e=>["unavailable","unknown"].includes(this.hass.states[e].state));if(t.length===e.length)return F`<div class="card-content warning">
        ${Ie(this.hass,"component.rss-accordion.card.entity_unavailable",{entity:t.join(", ")})}
      </div>`;const i=e.filter(e=>!_t(this.hass.states,e));return i.length===e.length?F`<div class="card-content warning">
        ${Ie(this.hass,"component.rss-accordion.card.entity_no_feed",{entity:i.join(", ")})}
      </div>`:F`<div class="card-content">
      <i>${Ie(this.hass,"component.rss-accordion.card.no_entries")}</i>
    </div>`}_buttonSize(){const e=this.hass?.config?.version,t=/^(\d+)\.(\d+)/.exec(e??"");if(!t)return"s";const[i,o]=[Number(t[1]),Number(t[2])];return i>2026||2026===i&&o>=7?"s":"small"}_renderBookmarkFilter(e){return this._config.show_bookmarks?F`
      <ha-button
        appearance=${this._showOnlyBookmarks?"accent":"outlined"}
        class="bookmark-filter-button ${this._showOnlyBookmarks?"active":""}"
        ?disabled=${!e}
        size=${this._buttonSize()}
        title="${Ie(this.hass,e?"component.rss-accordion.card.show_bookmarked":"component.rss-accordion.card.no_bookmarks_yet_tooltip")}"
        @click=${()=>{e&&(this._showOnlyBookmarks=!this._showOnlyBookmarks)}}
      >
        <ha-icon icon="mdi:star"></ha-icon>
        <span class="button-text">${Ie(this.hass,"component.rss-accordion.card.show_bookmarked")}</span>
      </ha-button>
    `:F``}}ft.styles=[r`
      ${a(dt)}
    `],e([_e({attribute:!1})],ft.prototype,"hass",void 0),e([pe()],ft.prototype,"_config",void 0),e([pe()],ft.prototype,"_showOnlyBookmarks",void 0),e([pe()],ft.prototype,"_isDescriptionExpanded",void 0),e([pe()],ft.prototype,"_failedChannelImage",void 0),e([pe()],ft.prototype,"_entities",void 0),e([pe()],ft.prototype,"_scrub",void 0),customElements.get(ht)||customElements.define(ht,ft),"undefined"!=typeof window&&(window.customCards=window.customCards||[],window.customCards.some(e=>e.type===ht)||window.customCards.push({type:ht,name:"RSS Accordion",description:"A card to display RSS feed items in an accordion style.",documentationURL:"https://github.com/timmaurice/lovelace-rss-accordion",preview:!0,getEntitySuggestion:(e,t)=>function(e,t){const i=e.entities?.[t]?.platform,o=e.states?.[t]?.attributes;if(t.startsWith("event.")){const e=o?.event_types;return i===pt||Array.isArray(e)&&e.includes(pt)}return("feedparser"===i||"Data retrieved using RSS feedparser"===o?.attribution)&&_t(e.states,t)}(e,t)?{config:{type:`custom:${ht}`,entity:t,...gt}}:null}));const yt=r`.card-config{display:flex;flex-direction:column;gap:16px}.group{border:1px solid var(--divider-color);border-radius:var(--ha-card-border-radius, 4px);display:flex;flex-direction:column;gap:8px;padding:16px}.group-header{color:var(--primary-text-color);font-size:1.1em;font-weight:bold;margin-bottom:8px}.row{align-items:flex-start;display:flex;flex-direction:row;gap:16px}.row>*{flex:1 1 50%;min-width:0}ha-switch{padding-bottom:8px}.entities-list{display:flex;flex-direction:column;gap:8px}.entity-row{align-items:flex-end;display:flex;flex-direction:row;gap:8px}.entity-row ha-entity-picker{flex:1}.entity-row ha-icon-button{flex-shrink:0;margin-bottom:4px}.dropdown-wrapper{width:100%}.dropdown-wrapper ha-dropdown{width:100%}.dropdown-trigger{width:100%}.dropdown-textfield{width:100%}`,vt="rss-accordion-editor";function bt(e){return!!e?.attributes.audio||!!Qe(e)?.some(e=>!!e.audio)}class kt extends ce{setConfig(e){this._config=e}_valueChanged(e){if(!this._config||!this.hass)return;const t=e.target;if(!t.configValue)return;const i=t.configValue,o={...this._config};let n="HA-SWITCH"===t.tagName?t.checked:t.value;if("image_fit_mode"===i&&"cover"===n&&(n=void 0),"show_item_image"===i)n?delete o.show_item_image:(o.show_item_image=!1,delete o.image_ratio,delete o.image_fit_mode);else if("show_audio_player"===i)n?delete o.show_audio_player:(o.show_audio_player=!1,delete o.audio_target);else if("show_channel_description"===i)n?delete o.show_channel_description:(o.show_channel_description=!1,delete o.max_channel_description_length);else if("open_behavior"===i)"none"===n?delete o.open_behavior:o.open_behavior=n,delete o.initial_open;else if("show_source"===i){n===this._getEntities().length>1?delete o.show_source:o.show_source=n}else""===n||!1===n||void 0===n?(delete o[i],"show_channel_info"===i&&(delete o.show_published_date,delete o.crop_channel_image,delete o.show_channel_description,delete o.max_channel_description_length)):o[i]="number"===t.type?Number(n):n;"image_ratio"===i&&(o.image_ratio&&"auto"!==o.image_ratio||delete o.image_fit_mode),Ve(this,"config-changed",{config:o})}_getEntities(){return this._config.entities&&this._config.entities.length>0?this._config.entities:this._config.entity?[this._config.entity]:[]}_isMultiEntityMode(){return!!(this._config.entities&&this._config.entities.length>0)}_toggleMultiEntityMode(e){if(!this._config||!this.hass)return;const t=e.target.checked,i=this._getEntities(),o={...this._config};t?(o.entities=i.length>0?i:[""],delete o.entity,delete o.show_channel_info,delete o.crop_channel_image,delete o.show_published_date,delete o.show_channel_description,delete o.max_channel_description_length):(o.entity=i[0]||"",delete o.entities),Ve(this,"config-changed",{config:o})}_singleEntityChanged(e){if(!this._config||!this.hass)return;const t=e.detail.value,i={...this._config,entity:t},o=t?this.hass.states[t]:void 0,n=o?.attributes.channel;n?(Ge(n)||delete i.show_published_date,n.image||delete i.crop_channel_image,n.description||n.subtitle||(delete i.show_channel_description,delete i.max_channel_description_length)):(delete i.show_channel_info,delete i.crop_channel_image,delete i.show_published_date,delete i.show_channel_description,delete i.max_channel_description_length),bt(o)||(delete i.show_audio_player,delete i.audio_target),Ve(this,"config-changed",{config:i})}_entityChanged(e,t){if(!this._config||!this.hass)return;const i=t.detail.value,o=[...this._getEntities()];o[e]=i;const n={...this._config,entities:o};delete n.entity,delete n.show_channel_info,delete n.crop_channel_image,delete n.show_published_date,delete n.show_channel_description,delete n.max_channel_description_length;o.some(e=>bt(this.hass.states[e]))||(delete n.show_audio_player,delete n.audio_target),Ve(this,"config-changed",{config:n})}_audioTargetChanged(e){if(!this._config||!this.hass)return;const t=e.detail.value;if((t||void 0)===this._config.audio_target)return;const i={...this._config};t?i.audio_target=t:delete i.audio_target,Ve(this,"config-changed",{config:i})}_addEntity(){const e=[...this._getEntities(),""],t={...this._config,entities:e};delete t.entity,Ve(this,"config-changed",{config:t})}_removeEntity(e){const t=[...this._getEntities()];t.splice(e,1);const i={...this._config,entities:t};delete i.entity,Ve(this,"config-changed",{config:i})}render(){if(!this.hass||!this._config)return F``;const e=this._getEntities(),t=e[0],i=t?this.hass.states[t]:void 0,o=i?.attributes.channel,n=o?.image,s=o?Ge(o):void 0,a=e.some(e=>bt(this.hass.states[e])),r=Ye(this._config),l=Ie(this.hass,"all"===r?"component.rss-accordion.editor.open_behavior_options.all":"latest"===r?"component.rss-accordion.editor.open_behavior_options.latest":"component.rss-accordion.editor.open_behavior_options.none"),c=this._config.image_fit_mode||"cover",d=Ie(this.hass,"contain"===c?"component.rss-accordion.editor.image_fit_mode_options.contain":"component.rss-accordion.editor.image_fit_mode_options.cover");return F`
      <ha-card>
        <div class="card-content card-config">
          <div class="group">
            <div class="group-header">${Ie(this.hass,"component.rss-accordion.editor.groups.core")}</div>
            <ha-input
              .label=${Ie(this.hass,"component.rss-accordion.editor.title")}
              .value=${this._config.title||""}
              .configValue=${"title"}
              @input=${this._valueChanged}
            ></ha-input>
            <ha-switch .checked=${this._isMultiEntityMode()} @change=${this._toggleMultiEntityMode}
              >${Ie(this.hass,"component.rss-accordion.editor.use_multiple_entities")}</ha-switch
            >
            ${this._isMultiEntityMode()?F`
                    <div class="entities-list">
                      ${this._getEntities().map((e,t)=>F`
                          <div class="entity-row">
                            <ha-entity-picker
                              .hass=${this.hass}
                              .label=${Ie(this.hass,"component.rss-accordion.editor.entity")}
                              .value=${e}
                              .includeDomains=${["sensor","event"]}
                              @value-changed=${e=>this._entityChanged(t,e)}
                              allow-custom-entity
                              required
                            ></ha-entity-picker>
                            <ha-icon-button
                              .label=${Ie(this.hass,"component.rss-accordion.editor.remove_entity")}
                              .path=${"M19,6.41L17.59,5L12,10.59L6.41,5L5,6.41L10.59,12L5,17.59L6.41,19L12,13.41L17.59,19L19,17.59L13.41,12L19,6.41Z"}
                              @click=${()=>this._removeEntity(t)}
                            ></ha-icon-button>
                          </div>
                        `)}
                      <ha-button @click=${this._addEntity}>
                        ${Ie(this.hass,"component.rss-accordion.editor.add_entity")}
                      </ha-button>
                    </div>
                  `:F`
                    <ha-entity-picker
                      .hass=${this.hass}
                      .label=${Ie(this.hass,"component.rss-accordion.editor.entity")}
                      .value=${this._config.entity||""}
                      .includeDomains=${["sensor","event"]}
                      @value-changed=${this._singleEntityChanged}
                      allow-custom-entity
                      required
                    ></ha-entity-picker>
                  `}
            ${e.some(e=>e.startsWith("event."))?F`
                    <ha-alert class="event-hint" alert-type="info">
                      ${Ie(this.hass,"component.rss-accordion.editor.event_single_item")}
                      <a href="https://github.com/timmaurice/feedparser" target="_blank" rel="noopener noreferrer"
                        >A better Feedparser</a
                      >
                    </ha-alert>
                  `:""}
          </div>

          <div class="group">
            <div class="group-header">${Ie(this.hass,"component.rss-accordion.editor.groups.feed")}</div>
            <ha-input
              .label=${Ie(this.hass,"component.rss-accordion.editor.description_attribute")}
              .value=${this._config.description_attribute||""}
              .configValue=${"description_attribute"}
              @input=${this._valueChanged}
              .placeholder=${"summary"}
            ></ha-input>
            <div class="row">
              <ha-input
                .label=${Ie(this.hass,"component.rss-accordion.editor.max_items")}
                type="number"
                min="1"
                .value=${this._config.max_items||""}
                .configValue=${"max_items"}
                @input=${this._valueChanged}
                .placeholder=${Ie(this.hass,"component.rss-accordion.editor.max_items_placeholder")}
              ></ha-input>
              <ha-input
                .label=${Ie(this.hass,"component.rss-accordion.editor.max_items_per_entity")}
                type="number"
                min="1"
                .value=${this._config.max_items_per_entity||""}
                .configValue=${"max_items_per_entity"}
                @input=${this._valueChanged}
                .placeholder=${Ie(this.hass,"component.rss-accordion.editor.max_items_per_entity_placeholder")}
              ></ha-input>
            </div>
            <div class="row">
              <ha-input
                .label=${Ie(this.hass,"component.rss-accordion.editor.new_pill_duration_hours")}
                type="number"
                min="1"
                .value=${this._config.new_pill_duration_hours||""}
                .configValue=${"new_pill_duration_hours"}
                @input=${this._valueChanged}
                .placeholder="1"
              ></ha-input>
              <ha-input
                .label=${Ie(this.hass,"component.rss-accordion.editor.refresh_interval")}
                type="number"
                min="0"
                .value=${this._config.refresh_interval||""}
                .configValue=${"refresh_interval"}
                @input=${this._valueChanged}
                .placeholder=${Ie(this.hass,"component.rss-accordion.editor.refresh_interval_placeholder")}
              ></ha-input>
            </div>
            <div class="dropdown-wrapper">
              <ha-dropdown
                @wa-select=${e=>{const t={configValue:"open_behavior",value:e.detail.item.value};this._valueChanged({target:t})}}
                @closed=${e=>e.stopPropagation()}
                fixedMenuPosition
                naturalMenuWidth
              >
                <div slot="trigger" class="dropdown-trigger">
                  <ha-input
                    readonly
                    .label=${Ie(this.hass,"component.rss-accordion.editor.open_behavior")}
                    .value=${l}
                    class="dropdown-textfield"
                  >
                    <ha-icon slot="end" icon="mdi:menu-down"></ha-icon>
                  </ha-input>
                </div>
                <ha-dropdown-item value="none"
                  >${Ie(this.hass,"component.rss-accordion.editor.open_behavior_options.none")}</ha-dropdown-item
                >
                <ha-dropdown-item value="latest"
                  >${Ie(this.hass,"component.rss-accordion.editor.open_behavior_options.latest")}</ha-dropdown-item
                >
                <ha-dropdown-item value="all"
                  >${Ie(this.hass,"component.rss-accordion.editor.open_behavior_options.all")}</ha-dropdown-item
                >
              </ha-dropdown>
            </div>
            <ha-switch
              .checked=${!!this._config.allow_multiple}
              .configValue=${"allow_multiple"}
              @change=${this._valueChanged}
              >${Ie(this.hass,"component.rss-accordion.editor.allow_multiple")}</ha-switch
            >
            ${a?F`
                    <ha-switch
                      .checked=${!1!==this._config.show_audio_player}
                      .configValue=${"show_audio_player"}
                      @change=${this._valueChanged}
                      >${Ie(this.hass,"component.rss-accordion.editor.show_audio_player")}</ha-switch
                    >
                    ${!1!==this._config.show_audio_player?F`<ha-entity-picker
                            .hass=${this.hass}
                            .label=${Ie(this.hass,"component.rss-accordion.editor.audio_target")}
                            .value=${this._config.audio_target||""}
                            .includeDomains=${["media_player"]}
                            @value-changed=${this._audioTargetChanged}
                          ></ha-entity-picker>`:""}
                  `:""}
            <ha-switch
              .checked=${!!this._config.show_bookmarks}
              .configValue=${"show_bookmarks"}
              @change=${this._valueChanged}
              >${Ie(this.hass,"component.rss-accordion.editor.show_bookmarks")}</ha-switch
            >
            <ha-switch
              .checked=${void 0!==this._config.show_source?this._config.show_source:this._getEntities().length>1}
              .configValue=${"show_source"}
              @change=${this._valueChanged}
              >${Ie(this.hass,"component.rss-accordion.editor.show_source")}</ha-switch
            >
            <ha-switch
              .checked=${!1!==this._config.show_item_image}
              .configValue=${"show_item_image"}
              @change=${this._valueChanged}
              >${Ie(this.hass,"component.rss-accordion.editor.show_item_image")}</ha-switch
            >
          </div>

          ${!1!==this._config.show_item_image?F`
                  <div class="group">
                    <div class="group-header">
                      ${Ie(this.hass,"component.rss-accordion.editor.groups.item_images")}
                    </div>
                    <div class="row">
                      <ha-input
                        .label=${Ie(this.hass,"component.rss-accordion.editor.image_ratio")}
                        .value=${this._config.image_ratio||""}
                        .configValue=${"image_ratio"}
                        @input=${this._valueChanged}
                        .placeholder=${"auto"}
                        .pattern=${"^auto$|^\\d+(\\.\\d+)?$|^\\d+(\\.\\d+)?\\s*\\/\\s*\\d+(\\.\\d+)?$"}
                        .validationMessage=${Ie(this.hass,"component.rss-accordion.editor.image_ratio_validation_message")}
                      ></ha-input>
                      ${this._config.image_ratio&&"auto"!==this._config.image_ratio?F`
                              <div class="dropdown-wrapper">
                                <ha-dropdown
                                  @wa-select=${e=>{const t={configValue:"image_fit_mode",value:e.detail.item.value};this._valueChanged({target:t})}}
                                  @closed=${e=>e.stopPropagation()}
                                  fixedMenuPosition
                                  naturalMenuWidth
                                >
                                  <div slot="trigger" class="dropdown-trigger">
                                    <ha-input
                                      readonly
                                      .label=${Ie(this.hass,"component.rss-accordion.editor.image_fit_mode")}
                                      .value=${d}
                                      class="dropdown-textfield"
                                    >
                                      <ha-icon slot="end" icon="mdi:menu-down"></ha-icon>
                                    </ha-input>
                                  </div>
                                  <ha-dropdown-item value="cover"
                                    >${Ie(this.hass,"component.rss-accordion.editor.image_fit_mode_options.cover")}</ha-dropdown-item
                                  >
                                  <ha-dropdown-item value="contain"
                                    >${Ie(this.hass,"component.rss-accordion.editor.image_fit_mode_options.contain")}</ha-dropdown-item
                                  >
                                </ha-dropdown>
                              </div>
                            `:""}
                    </div>
                  </div>
                `:""}
          ${o&&!this._isMultiEntityMode()?F`
                  <div class="group">
                    <div class="group-header">
                      ${Ie(this.hass,"component.rss-accordion.editor.groups.channel")}
                    </div>
                    <ha-switch
                      .checked=${!!this._config.show_channel_info}
                      .configValue=${"show_channel_info"}
                      @change=${this._valueChanged}
                      >${Ie(this.hass,"component.rss-accordion.editor.show_channel_info")}</ha-switch
                    >
                    ${this._config.show_channel_info&&n?F`
                            <ha-switch
                              .checked=${!!this._config.crop_channel_image}
                              .configValue=${"crop_channel_image"}
                              @change=${this._valueChanged}
                              >${Ie(this.hass,"component.rss-accordion.editor.crop_channel_image")}</ha-switch
                            >
                          `:""}
                    ${this._config.show_channel_info&&s?F`
                            <ha-switch
                              .checked=${!!this._config.show_published_date}
                              .configValue=${"show_published_date"}
                              @change=${this._valueChanged}
                              >${Ie(this.hass,"component.rss-accordion.editor.show_channel_published_date")}</ha-switch
                            >
                          `:""}
                    ${this._config.show_channel_info&&(o.description||o.subtitle)?F`
                            <ha-switch
                              .checked=${!1!==this._config.show_channel_description}
                              .configValue=${"show_channel_description"}
                              @change=${this._valueChanged}
                              >${Ie(this.hass,"component.rss-accordion.editor.show_channel_description")}</ha-switch
                            >
                            ${this._config.show_channel_description??!0?F`
                                    <ha-input
                                      .label=${Ie(this.hass,"component.rss-accordion.editor.max_channel_description_length")}
                                      type="number"
                                      min="1"
                                      .value=${this._config.max_channel_description_length||""}
                                      .configValue=${"max_channel_description_length"}
                                      @input=${this._valueChanged}
                                      .placeholder="180"
                                    ></ha-input>
                                  `:""}
                          `:""}
                  </div>
                `:""}
        </div>
      </ha-card>
    `}}kt.styles=r`
    ${a(yt)}
  `,e([_e({attribute:!1})],kt.prototype,"hass",void 0),e([pe()],kt.prototype,"_config",void 0),customElements.get(vt)||customElements.define(vt,kt);var wt=Object.freeze({__proto__:null,RssAccordionEditor:kt});export{ft as RssAccordion};
