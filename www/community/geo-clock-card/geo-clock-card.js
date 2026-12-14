function e(e,t,i,o){var r,s=arguments.length,n=s<3?t:null===o?o=Object.getOwnPropertyDescriptor(t,i):o;if("object"==typeof Reflect&&"function"==typeof Reflect.decorate)n=Reflect.decorate(e,t,i,o);else for(var a=e.length-1;a>=0;a--)(r=e[a])&&(n=(s<3?r(n):s>3?r(t,i,n):r(t,i))||n);return s>3&&n&&Object.defineProperty(t,i,n),n}"function"==typeof SuppressedError&&SuppressedError;
/**
 * @license
 * Copyright 2019 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */
const t=globalThis,i=t.ShadowRoot&&(void 0===t.ShadyCSS||t.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,o=Symbol(),r=new WeakMap;let s=class{constructor(e,t,i){if(this._$cssResult$=!0,i!==o)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=e,this.t=t}get styleSheet(){let e=this.o;const t=this.t;if(i&&void 0===e){const i=void 0!==t&&1===t.length;i&&(e=r.get(t)),void 0===e&&((this.o=e=new CSSStyleSheet).replaceSync(this.cssText),i&&r.set(t,e))}return e}toString(){return this.cssText}};const n=(e,...t)=>{const i=1===e.length?e[0]:t.reduce((t,i,o)=>t+(e=>{if(!0===e._$cssResult$)return e.cssText;if("number"==typeof e)return e;throw Error("Value passed to 'css' function must be a 'css' function result: "+e+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(i)+e[o+1],e[0]);return new s(i,e,o)},a=i?e=>e:e=>e instanceof CSSStyleSheet?(e=>{let t="";for(const i of e.cssRules)t+=i.cssText;return(e=>new s("string"==typeof e?e:e+"",void 0,o))(t)})(e):e,{is:l,defineProperty:h,getOwnPropertyDescriptor:c,getOwnPropertyNames:d,getOwnPropertySymbols:p,getPrototypeOf:u}=Object,m=globalThis,f=m.trustedTypes,g=f?f.emptyScript:"",v=m.reactiveElementPolyfillSupport,y=(e,t)=>e,b={toAttribute(e,t){switch(t){case Boolean:e=e?g:null;break;case Object:case Array:e=null==e?e:JSON.stringify(e)}return e},fromAttribute(e,t){let i=e;switch(t){case Boolean:i=null!==e;break;case Number:i=null===e?null:Number(e);break;case Object:case Array:try{i=JSON.parse(e)}catch(e){i=null}}return i}},w=(e,t)=>!l(e,t),k={attribute:!0,type:String,converter:b,reflect:!1,useDefault:!1,hasChanged:w};
/**
 * @license
 * Copyright 2017 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */Symbol.metadata??=Symbol("metadata"),m.litPropertyMetadata??=new WeakMap;let $=class extends HTMLElement{static addInitializer(e){this._$Ei(),(this.l??=[]).push(e)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(e,t=k){if(t.state&&(t.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(e)&&((t=Object.create(t)).wrapped=!0),this.elementProperties.set(e,t),!t.noAccessor){const i=Symbol(),o=this.getPropertyDescriptor(e,i,t);void 0!==o&&h(this.prototype,e,o)}}static getPropertyDescriptor(e,t,i){const{get:o,set:r}=c(this.prototype,e)??{get(){return this[t]},set(e){this[t]=e}};return{get:o,set(t){const s=o?.call(this);r?.call(this,t),this.requestUpdate(e,s,i)},configurable:!0,enumerable:!0}}static getPropertyOptions(e){return this.elementProperties.get(e)??k}static _$Ei(){if(this.hasOwnProperty(y("elementProperties")))return;const e=u(this);e.finalize(),void 0!==e.l&&(this.l=[...e.l]),this.elementProperties=new Map(e.elementProperties)}static finalize(){if(this.hasOwnProperty(y("finalized")))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(y("properties"))){const e=this.properties,t=[...d(e),...p(e)];for(const i of t)this.createProperty(i,e[i])}const e=this[Symbol.metadata];if(null!==e){const t=litPropertyMetadata.get(e);if(void 0!==t)for(const[e,i]of t)this.elementProperties.set(e,i)}this._$Eh=new Map;for(const[e,t]of this.elementProperties){const i=this._$Eu(e,t);void 0!==i&&this._$Eh.set(i,e)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(e){const t=[];if(Array.isArray(e)){const i=new Set(e.flat(1/0).reverse());for(const e of i)t.unshift(a(e))}else void 0!==e&&t.push(a(e));return t}static _$Eu(e,t){const i=t.attribute;return!1===i?void 0:"string"==typeof i?i:"string"==typeof e?e.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(e=>this.enableUpdating=e),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(e=>e(this))}addController(e){(this._$EO??=new Set).add(e),void 0!==this.renderRoot&&this.isConnected&&e.hostConnected?.()}removeController(e){this._$EO?.delete(e)}_$E_(){const e=new Map,t=this.constructor.elementProperties;for(const i of t.keys())this.hasOwnProperty(i)&&(e.set(i,this[i]),delete this[i]);e.size>0&&(this._$Ep=e)}createRenderRoot(){const e=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return((e,o)=>{if(i)e.adoptedStyleSheets=o.map(e=>e instanceof CSSStyleSheet?e:e.styleSheet);else for(const i of o){const o=document.createElement("style"),r=t.litNonce;void 0!==r&&o.setAttribute("nonce",r),o.textContent=i.cssText,e.appendChild(o)}})(e,this.constructor.elementStyles),e}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(e=>e.hostConnected?.())}enableUpdating(e){}disconnectedCallback(){this._$EO?.forEach(e=>e.hostDisconnected?.())}attributeChangedCallback(e,t,i){this._$AK(e,i)}_$ET(e,t){const i=this.constructor.elementProperties.get(e),o=this.constructor._$Eu(e,i);if(void 0!==o&&!0===i.reflect){const r=(void 0!==i.converter?.toAttribute?i.converter:b).toAttribute(t,i.type);this._$Em=e,null==r?this.removeAttribute(o):this.setAttribute(o,r),this._$Em=null}}_$AK(e,t){const i=this.constructor,o=i._$Eh.get(e);if(void 0!==o&&this._$Em!==o){const e=i.getPropertyOptions(o),r="function"==typeof e.converter?{fromAttribute:e.converter}:void 0!==e.converter?.fromAttribute?e.converter:b;this._$Em=o;const s=r.fromAttribute(t,e.type);this[o]=s??this._$Ej?.get(o)??s,this._$Em=null}}requestUpdate(e,t,i,o=!1,r){if(void 0!==e){const s=this.constructor;if(!1===o&&(r=this[e]),i??=s.getPropertyOptions(e),!((i.hasChanged??w)(r,t)||i.useDefault&&i.reflect&&r===this._$Ej?.get(e)&&!this.hasAttribute(s._$Eu(e,i))))return;this.C(e,t,i)}!1===this.isUpdatePending&&(this._$ES=this._$EP())}C(e,t,{useDefault:i,reflect:o,wrapped:r},s){i&&!(this._$Ej??=new Map).has(e)&&(this._$Ej.set(e,s??t??this[e]),!0!==r||void 0!==s)||(this._$AL.has(e)||(this.hasUpdated||i||(t=void 0),this._$AL.set(e,t)),!0===o&&this._$Em!==e&&(this._$Eq??=new Set).add(e))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(e){Promise.reject(e)}const e=this.scheduleUpdate();return null!=e&&await e,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(const[e,t]of this._$Ep)this[e]=t;this._$Ep=void 0}const e=this.constructor.elementProperties;if(e.size>0)for(const[t,i]of e){const{wrapped:e}=i,o=this[t];!0!==e||this._$AL.has(t)||void 0===o||this.C(t,void 0,i,o)}}let e=!1;const t=this._$AL;try{e=this.shouldUpdate(t),e?(this.willUpdate(t),this._$EO?.forEach(e=>e.hostUpdate?.()),this.update(t)):this._$EM()}catch(t){throw e=!1,this._$EM(),t}e&&this._$AE(t)}willUpdate(e){}_$AE(e){this._$EO?.forEach(e=>e.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(e)),this.updated(e)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(e){return!0}update(e){this._$Eq&&=this._$Eq.forEach(e=>this._$ET(e,this[e])),this._$EM()}updated(e){}firstUpdated(e){}};$.elementStyles=[],$.shadowRootOptions={mode:"open"},$[y("elementProperties")]=new Map,$[y("finalized")]=new Map,v?.({ReactiveElement:$}),(m.reactiveElementVersions??=[]).push("2.1.2");
/**
 * @license
 * Copyright 2017 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */
const A=globalThis,x=e=>e,z=A.trustedTypes,M=z?z.createPolicy("lit-html",{createHTML:e=>e}):void 0,C="$lit$",T=`lit$${Math.random().toFixed(9).slice(2)}$`,S="?"+T,_=`<${S}>`,E=document,P=()=>E.createComment(""),D=e=>null===e||"object"!=typeof e&&"function"!=typeof e,L=Array.isArray,N="[ \t\n\f\r]",I=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,O=/-->/g,U=/>/g,H=RegExp(`>|${N}(?:([^\\s"'>=/]+)(${N}*=${N}*(?:[^ \t\n\f\r"'\`<>=]|("|')|))|$)`,"g"),R=/'/g,B=/"/g,F=/^(?:script|style|textarea|title)$/i,V=e=>(t,...i)=>({_$litType$:e,strings:t,values:i}),q=V(1),j=V(2),G=Symbol.for("lit-noChange"),K=Symbol.for("lit-nothing"),Q=new WeakMap,J=E.createTreeWalker(E,129);function W(e,t){if(!L(e)||!e.hasOwnProperty("raw"))throw Error("invalid template strings array");return void 0!==M?M.createHTML(t):t}const Z=(e,t)=>{const i=e.length-1,o=[];let r,s=2===t?"<svg>":3===t?"<math>":"",n=I;for(let t=0;t<i;t++){const i=e[t];let a,l,h=-1,c=0;for(;c<i.length&&(n.lastIndex=c,l=n.exec(i),null!==l);)c=n.lastIndex,n===I?"!--"===l[1]?n=O:void 0!==l[1]?n=U:void 0!==l[2]?(F.test(l[2])&&(r=RegExp("</"+l[2],"g")),n=H):void 0!==l[3]&&(n=H):n===H?">"===l[0]?(n=r??I,h=-1):void 0===l[1]?h=-2:(h=n.lastIndex-l[2].length,a=l[1],n=void 0===l[3]?H:'"'===l[3]?B:R):n===B||n===R?n=H:n===O||n===U?n=I:(n=H,r=void 0);const d=n===H&&e[t+1].startsWith("/>")?" ":"";s+=n===I?i+_:h>=0?(o.push(a),i.slice(0,h)+C+i.slice(h)+T+d):i+T+(-2===h?t:d)}return[W(e,s+(e[i]||"<?>")+(2===t?"</svg>":3===t?"</math>":"")),o]};class Y{constructor({strings:e,_$litType$:t},i){let o;this.parts=[];let r=0,s=0;const n=e.length-1,a=this.parts,[l,h]=Z(e,t);if(this.el=Y.createElement(l,i),J.currentNode=this.el.content,2===t||3===t){const e=this.el.content.firstChild;e.replaceWith(...e.childNodes)}for(;null!==(o=J.nextNode())&&a.length<n;){if(1===o.nodeType){if(o.hasAttributes())for(const e of o.getAttributeNames())if(e.endsWith(C)){const t=h[s++],i=o.getAttribute(e).split(T),n=/([.?@])?(.*)/.exec(t);a.push({type:1,index:r,name:n[2],strings:i,ctor:"."===n[1]?oe:"?"===n[1]?re:"@"===n[1]?se:ie}),o.removeAttribute(e)}else e.startsWith(T)&&(a.push({type:6,index:r}),o.removeAttribute(e));if(F.test(o.tagName)){const e=o.textContent.split(T),t=e.length-1;if(t>0){o.textContent=z?z.emptyScript:"";for(let i=0;i<t;i++)o.append(e[i],P()),J.nextNode(),a.push({type:2,index:++r});o.append(e[t],P())}}}else if(8===o.nodeType)if(o.data===S)a.push({type:2,index:r});else{let e=-1;for(;-1!==(e=o.data.indexOf(T,e+1));)a.push({type:7,index:r}),e+=T.length-1}r++}}static createElement(e,t){const i=E.createElement("template");return i.innerHTML=e,i}}function X(e,t,i=e,o){if(t===G)return t;let r=void 0!==o?i._$Co?.[o]:i._$Cl;const s=D(t)?void 0:t._$litDirective$;return r?.constructor!==s&&(r?._$AO?.(!1),void 0===s?r=void 0:(r=new s(e),r._$AT(e,i,o)),void 0!==o?(i._$Co??=[])[o]=r:i._$Cl=r),void 0!==r&&(t=X(e,r._$AS(e,t.values),r,o)),t}class ee{constructor(e,t){this._$AV=[],this._$AN=void 0,this._$AD=e,this._$AM=t}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(e){const{el:{content:t},parts:i}=this._$AD,o=(e?.creationScope??E).importNode(t,!0);J.currentNode=o;let r=J.nextNode(),s=0,n=0,a=i[0];for(;void 0!==a;){if(s===a.index){let t;2===a.type?t=new te(r,r.nextSibling,this,e):1===a.type?t=new a.ctor(r,a.name,a.strings,this,e):6===a.type&&(t=new ne(r,this,e)),this._$AV.push(t),a=i[++n]}s!==a?.index&&(r=J.nextNode(),s++)}return J.currentNode=E,o}p(e){let t=0;for(const i of this._$AV)void 0!==i&&(void 0!==i.strings?(i._$AI(e,i,t),t+=i.strings.length-2):i._$AI(e[t])),t++}}class te{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(e,t,i,o){this.type=2,this._$AH=K,this._$AN=void 0,this._$AA=e,this._$AB=t,this._$AM=i,this.options=o,this._$Cv=o?.isConnected??!0}get parentNode(){let e=this._$AA.parentNode;const t=this._$AM;return void 0!==t&&11===e?.nodeType&&(e=t.parentNode),e}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(e,t=this){e=X(this,e,t),D(e)?e===K||null==e||""===e?(this._$AH!==K&&this._$AR(),this._$AH=K):e!==this._$AH&&e!==G&&this._(e):void 0!==e._$litType$?this.$(e):void 0!==e.nodeType?this.T(e):(e=>L(e)||"function"==typeof e?.[Symbol.iterator])(e)?this.k(e):this._(e)}O(e){return this._$AA.parentNode.insertBefore(e,this._$AB)}T(e){this._$AH!==e&&(this._$AR(),this._$AH=this.O(e))}_(e){this._$AH!==K&&D(this._$AH)?this._$AA.nextSibling.data=e:this.T(E.createTextNode(e)),this._$AH=e}$(e){const{values:t,_$litType$:i}=e,o="number"==typeof i?this._$AC(e):(void 0===i.el&&(i.el=Y.createElement(W(i.h,i.h[0]),this.options)),i);if(this._$AH?._$AD===o)this._$AH.p(t);else{const e=new ee(o,this),i=e.u(this.options);e.p(t),this.T(i),this._$AH=e}}_$AC(e){let t=Q.get(e.strings);return void 0===t&&Q.set(e.strings,t=new Y(e)),t}k(e){L(this._$AH)||(this._$AH=[],this._$AR());const t=this._$AH;let i,o=0;for(const r of e)o===t.length?t.push(i=new te(this.O(P()),this.O(P()),this,this.options)):i=t[o],i._$AI(r),o++;o<t.length&&(this._$AR(i&&i._$AB.nextSibling,o),t.length=o)}_$AR(e=this._$AA.nextSibling,t){for(this._$AP?.(!1,!0,t);e!==this._$AB;){const t=x(e).nextSibling;x(e).remove(),e=t}}setConnected(e){void 0===this._$AM&&(this._$Cv=e,this._$AP?.(e))}}class ie{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(e,t,i,o,r){this.type=1,this._$AH=K,this._$AN=void 0,this.element=e,this.name=t,this._$AM=o,this.options=r,i.length>2||""!==i[0]||""!==i[1]?(this._$AH=Array(i.length-1).fill(new String),this.strings=i):this._$AH=K}_$AI(e,t=this,i,o){const r=this.strings;let s=!1;if(void 0===r)e=X(this,e,t,0),s=!D(e)||e!==this._$AH&&e!==G,s&&(this._$AH=e);else{const o=e;let n,a;for(e=r[0],n=0;n<r.length-1;n++)a=X(this,o[i+n],t,n),a===G&&(a=this._$AH[n]),s||=!D(a)||a!==this._$AH[n],a===K?e=K:e!==K&&(e+=(a??"")+r[n+1]),this._$AH[n]=a}s&&!o&&this.j(e)}j(e){e===K?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,e??"")}}class oe extends ie{constructor(){super(...arguments),this.type=3}j(e){this.element[this.name]=e===K?void 0:e}}class re extends ie{constructor(){super(...arguments),this.type=4}j(e){this.element.toggleAttribute(this.name,!!e&&e!==K)}}class se extends ie{constructor(e,t,i,o,r){super(e,t,i,o,r),this.type=5}_$AI(e,t=this){if((e=X(this,e,t,0)??K)===G)return;const i=this._$AH,o=e===K&&i!==K||e.capture!==i.capture||e.once!==i.once||e.passive!==i.passive,r=e!==K&&(i===K||o);o&&this.element.removeEventListener(this.name,this,i),r&&this.element.addEventListener(this.name,this,e),this._$AH=e}handleEvent(e){"function"==typeof this._$AH?this._$AH.call(this.options?.host??this.element,e):this._$AH.handleEvent(e)}}class ne{constructor(e,t,i){this.element=e,this.type=6,this._$AN=void 0,this._$AM=t,this.options=i}get _$AU(){return this._$AM._$AU}_$AI(e){X(this,e)}}const ae=A.litHtmlPolyfillSupport;ae?.(Y,te),(A.litHtmlVersions??=[]).push("3.3.2");const le=globalThis;
/**
 * @license
 * Copyright 2017 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */let he=class extends ${constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){const e=super.createRenderRoot();return this.renderOptions.renderBefore??=e.firstChild,e}update(e){const t=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(e),this._$Do=((e,t,i)=>{const o=i?.renderBefore??t;let r=o._$litPart$;if(void 0===r){const e=i?.renderBefore??null;o._$litPart$=r=new te(t.insertBefore(P(),e),e,void 0,i??{})}return r._$AI(e),r})(t,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return G}};he._$litElement$=!0,he.finalized=!0,le.litElementHydrateSupport?.({LitElement:he});const ce=le.litElementPolyfillSupport;ce?.({LitElement:he}),(le.litElementVersions??=[]).push("4.2.2");
/**
 * @license
 * Copyright 2017 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */
const de=e=>(t,i)=>{void 0!==i?i.addInitializer(()=>{customElements.define(e,t)}):customElements.define(e,t)},pe={attribute:!0,type:String,converter:b,reflect:!1,hasChanged:w},ue=(e=pe,t,i)=>{const{kind:o,metadata:r}=i;let s=globalThis.litPropertyMetadata.get(r);if(void 0===s&&globalThis.litPropertyMetadata.set(r,s=new Map),"setter"===o&&((e=Object.create(e)).wrapped=!0),s.set(i.name,e),"accessor"===o){const{name:o}=i;return{set(i){const r=t.get.call(this);t.set.call(this,i),this.requestUpdate(o,r,e,!0,i)},init(t){return void 0!==t&&this.C(o,void 0,e,t),t}}}if("setter"===o){const{name:o}=i;return function(i){const r=this[o];t.call(this,i),this.requestUpdate(o,r,e,!0,i)}}throw Error("Unsupported decorator location: "+o)};
/**
 * @license
 * Copyright 2017 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */function me(e){return(t,i)=>"object"==typeof i?ue(e,t,i):((e,t,i)=>{const o=t.hasOwnProperty(i);return t.constructor.createProperty(i,e),o?Object.getOwnPropertyDescriptor(t,i):void 0})(e,t,i)}
/**
 * @license
 * Copyright 2017 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */function fe(e){return me({...e,state:!0,attribute:!1})}
/**
 * @license
 * Copyright 2017 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */let ge=class{constructor(e){}get _$AU(){return this._$AM._$AU}_$AT(e,t,i){this._$Ct=e,this._$AM=t,this._$Ci=i}_$AS(e,t){return this.update(e,t)}update(e,t){return this.render(...t)}};
/**
 * @license
 * Copyright 2018 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */const ve={},ye=(e=>(...t)=>({_$litDirective$:e,values:t}))(class extends ge{constructor(){super(...arguments),this.ot=ve}render(e,t){return t()}update(e,[t,i]){if(Array.isArray(t)){if(Array.isArray(this.ot)&&this.ot.length===t.length&&t.every((e,t)=>e===this.ot[t]))return G}else if(this.ot===t)return G;return this.ot=Array.isArray(t)?Array.from(t):t,this.render(t,i)}});function be(e,t,i){return Math.max(t,Math.min(i,e))}function we(e,t){if(null==e)return t;const i="number"==typeof e?e:Number(e);return Number.isFinite(i)?i:t}function ke(e){if(e)try{return new Intl.DateTimeFormat(e),e}catch{return void console.warn(`geo-clock-card: invalid locale "${e}" — using the browser default`)}}function $e(e){return 12===e||"12"===e?"12":24===e||"24"===e?"24":(null!=e&&"auto"!==e&&console.warn(`geo-clock-card: invalid timeFormat "${String(e)}" — using auto`),"auto")}function Ae(e){if("string"!=typeof e)return;const t=e.trim();return/^#(?:[0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})$/i.test(t)||/^(?:rgb|rgba|hsl|hsla)\([\d.,%\s/]+\)$/i.test(t)||/^[a-z]+$/i.test(t)?"undefined"!=typeof CSS&&"function"==typeof CSS.supports?CSS.supports("color",t)?t:void 0:t:void 0}function xe(e){if(!e||"object"!=typeof e||Array.isArray(e))return;const t=e.action;return"string"==typeof t&&""!==t&&"none"!==t?e:void 0}function ze(e,t){return{config:{entity:e,tap_action:t},action:"tap"}}const Me=Math.PI/180,Ce=180/Math.PI,Te=Date.UTC(2e3,0,1,12,0,0),Se=e=>((e+180)%360+360)%360-180;function _e(e){const t=(e.getTime()-Te)/864e5,i=280.46+.9856474*t,o=(357.528+.9856003*t)*Me,r=(i+1.915*Math.sin(o)+.02*Math.sin(2*o))*Me,s=(23.439-4e-7*t)*Me,n=Math.asin(Math.sin(s)*Math.sin(r))*Ce,a=Math.atan2(Math.cos(s)*Math.sin(r),Math.cos(r))*Ce,l=Se(i-a),h=e.getUTCHours()+e.getUTCMinutes()/60+e.getUTCSeconds()/3600+e.getUTCMilliseconds()/36e5;return{lat:n,lon:Se(-15*(h-12)-l)}}const Ee=Math.PI/180,Pe=180/Math.PI,De=Date.UTC(2e3,0,1,12,0,0),Le=e=>Math.sin(e*Ee);function Ne(e,t,i){return function(e,t,i){const o=e*Me,r=i.lat*Me,s=(t-i.lon)*Me;return Math.asin(Math.sin(o)*Math.sin(r)+Math.cos(o)*Math.cos(r)*Math.cos(s))*Ce}(e,t,i)>0}const Ie=Math.PI/180,Oe=180/Math.PI,Ue=1e-4;function He(e,t,i,o,r=180){return{x:((t-(r-180))%360+360)%360/360*i,y:(90-e)/180*o}}function Re(e,t,i){const o=[];for(const[r,s]of e){const e=r/360*t,n=(90-s)/180*i;o.push(`${e.toFixed(2)},${n.toFixed(2)}`)}return o.join(" ")}const Be=44;function Fe(e,t,i=180,o=!1){const r=function(e,t,i=180){const o=e.getUTCHours()+e.getUTCMinutes()/60+e.getUTCSeconds()/3600,r=t/24,s=i-180,n=[];for(let e=0;e<=24;e++){const t=s+15*e;let i=t/15;for(;i>12;)i-=24;for(;i<=-12;)i+=24;const a=Math.round(((o+t/15)%24+24)%24)%24;n.push({offset:i,realLon:t,centerX:e*r,hour12:(a+11)%12+1,hour24:a,isNoon:12===a,isMidnight:0===a})}return n}(e,t,i),s=t/24,n=[];for(let e=1;e<24;e++)n.push(e*s);return j`
    <g class="tz-band">
      <rect class="tz-bg"
            x="0" y="${-44}"
            width="${t}" height="${Be}"/>

      ${r.map(e=>j`
        <text class="tz-hour${e.isNoon?" noon":""}${e.isMidnight?" mid":""}"
              x="${e.centerX}" y="${-21}"
              text-anchor="middle" dominant-baseline="central">${o?e.hour24:e.hour12}</text>`)}

      ${n.map(e=>j`
        <line class="tz-tick"
              x1="${e}" y1="${0}"
              x2="${e}" y2="${12}"/>`)}
    </g>
  `}function Ve(e){return e?{hourCycle:e}:{}}const qe=new Map;function je(e,t){const i=`${e??""}|${JSON.stringify(t)}`;let o=qe.get(i);return o||(qe.size>=1e3&&qe.clear(),o=new Intl.DateTimeFormat(e,t),qe.set(i,o)),o}const Ge={"Europe/Kyiv":"Europe/Kiev","Pacific/Kanton":"Pacific/Enderbury","America/Nuuk":"America/Godthab","Asia/Yangon":"Asia/Rangoon"};function Ke(e){try{return new Intl.DateTimeFormat("en-US",{timeZone:e}),!0}catch{return!1}}function Qe(e,t=Ke){if(t(e))return e;const i=Ge[e];return i&&t(i)?i:null}const Je=new Map;function We(e){let t=Je.get(e);return void 0===t&&(t=Qe(e),t!==e&&console.warn(`geo-clock-card: time zone "${e}" is unknown to this browser`+(t?` — using "${t}"`:"")),Je.set(e,t)),t}let Ze=null,Ye=null;function Xe(e,t,i,o=180){if(e.length<3)return"";const r=o-180,s=[];let n=null,a=1/0,l=-1/0;for(const[o,h]of e){let e=((o-r)%360+360)%360;if(null!==n){for(;e-n>180;)e-=360;for(;e-n<-180;)e+=360}n=e;const c=e/360*t,d=(90-h)/180*i;s.push([c,d]),c<a&&(a=c),c>l&&(l=c)}const h=s,c=e=>{let t="";for(let i=0;i<h.length;i++){const[o,r]=h[i];t+=`${0===i?"M":"L"}${(o+e).toFixed(1)},${r.toFixed(1)}`}return t+"Z"};let d=c(0);return l>t&&(d+=c(-t)),a<0&&(d+=c(t)),d}function et(e){let t=0;for(let i=0,o=e.length-1;i<e.length;o=i++)t+=(e[o][0]-e[i][0])*(e[o][1]+e[i][1]);return t}function tt(e,t,i){let o=!1;for(let r=0,s=e.length-1;r<e.length;s=r++){const n=e[r][0],a=e[r][1],l=e[s][0],h=e[s][1];a>i!=h>i&&t<(l-n)*(i-a)/(h-a||Number.EPSILON)+n&&(o=!o)}return o}function it(e){const t=e.split("/");return t.length<2?e:t[t.length-1].replace(/_/g," ")}const ot=new Map;function rt(e,t,i,o){const r=function(e,t,i){const o=`${e}|${Array.isArray(t)?t.join(","):t??""}|${i??""}`;let r=ot.get(o);return r||(r={time:new Intl.DateTimeFormat(t,{timeZone:e,hour:"numeric",minute:"2-digit",second:"2-digit",...Ve(i)}),date:new Intl.DateTimeFormat(t,{timeZone:e,weekday:"short",month:"short",day:"numeric"}),zoneName:new Intl.DateTimeFormat(t,{timeZone:e,hour:"numeric",timeZoneName:"long"}),offset:new Intl.DateTimeFormat("en-US",{timeZone:e,timeZoneName:"longOffset"})},ot.set(o,r)),r}(t,i,o),s=(e,t)=>e.find(e=>e.type===t)?.value??"",n=r.zoneName.formatToParts(e),a=r.offset.formatToParts(e);return{time:r.time.format(e),date:r.date.format(e),name:s(n,"timeZoneName"),offset:s(a,"timeZoneName").replace(/^GMT/,"UTC")}}let st=null,nt=null;function at(e,t){if(t&&/^UTC[+−\-]\d/.test(t))return t;const i=e>=0?"+":"-",o=Math.abs(e);return`UTC${i}${String(Math.trunc(o)).padStart(2,"0")}:${String(Math.round(60*(o-Math.trunc(o)))).padStart(2,"0")}`}function lt(e){const t=e.trim();return t.length<=80?t:t.slice(0,77)+"…"}const ht=new Map;const ct=/^GMT(?:([+-])(\d{1,2}):(\d{2}))?$/;function dt(e,t){const i=function(e){let t=ht.get(e);return t||(t=new Intl.DateTimeFormat("en-US",{timeZone:e,timeZoneName:"longOffset"}),ht.set(e,t)),t}(t).formatToParts(e),o=i.find(e=>"timeZoneName"===e.type)?.value??"",r=ct.exec(o);if(!r)return 0;if(!r[1])return 0;const s=60*Number(r[2])+Number(r[3]);return"-"===r[1]?-s:s}function pt(e,t){return((60*e.getUTCHours()+e.getUTCMinutes()+dt(e,t))%1440+1440)%1440}function ut(e,t,i){const o=60*t,r=60*i;return o<=r?e>=o&&e<r:e>=o||e<r}const mt={asleep:0,awake:1,work:2};function ft(e,t,i){let o="work";const r=t.map(t=>{const r=pt(e,t),s=function(e,t){return ut(e,t.workStart,t.workEnd)?"work":ut(e,t.awakeStart,t.awakeEnd)?"awake":"asleep"}(r,i);return mt[s]<mt[o]&&(o=s),{tzid:t,localMinutes:r,tier:s}});return{tier:o,participants:r}}function gt(e,t,i,o,r){const s=[];for(let n=0;n<i;n++)s.push(ft(new Date(e.getTime()+n*t*6e4),o,r));return s}function vt(e,t,i,o){const r=o?.minMinutes??0,s=o?.max??3,n=e.some(e=>"work"===e.tier)?"work":e.some(e=>"awake"===e.tier)?"awake":null;if(!n)return[];const a=[];let l=null;return e.forEach((e,t)=>{e.tier===n?l?l.len++:a.push(l={from:t,len:1}):l=null}),a.filter(e=>e.len*i>=r).sort((e,t)=>t.len-e.len||e.from-t.from).slice(0,s).map(e=>({start:new Date(t.getTime()+e.from*i*6e4),end:new Date(t.getTime()+(e.from+e.len)*i*6e4),tier:n}))}var yt;const bt=2048,wt=1024,kt=q`<svg class="sun-glyph" viewBox="1 1 22 22" aria-hidden="true">
  <path d="${"M3.55 19.09L4.96 20.5L6.76 18.71L5.34 17.29M12 6C8.69 6 6 8.69 6 12S8.69 18 12 18 18 15.31 18 12C18 8.68 15.31 6 12 6M20 13H23V11H20M17.24 18.71L19.04 20.5L20.45 19.09L18.66 17.29M20.45 5L19.04 3.6L17.24 5.39L18.66 6.81M13 1H11V4H13M6.76 5.39L4.96 3.6L3.55 5L5.34 6.81L6.76 5.39M1 13H4V11H1M13 20H11V23H13"}" />
</svg>`;let $t=class extends he{constructor(){super(...arguments),this.displayNow=new Date,this.mapNow=new Date,this.previewNow=null,this.previewCenterLon=null,this.tzPolygons=null,this.tzIanaPolygons=null,this.tzPolygonsCenterLon=null,this.tzData=null,this.tzIanaData=null,this.ianaTzCache=new Map,this.tzIanaLoadingUrl=null,this.watchedEntities=[],this.hoveredIana=null,this.hoveredOffset=null,this.hoveredMarker=null,this.hoverPos=null,this.terminatorCache=null,this.hoverPosPending=null,this.hoverPosRaf=0,this.isCardVisible=!0,this.intersecting=!0,this.warnedFallback="",this.onIanaEnter=(e,t)=>{this.clearDismissTimer(),this.hoveredIana=t,this.updateHoverPos(e),"touch"===e.pointerType&&this.armTouchAutoDismiss()},this.onIanaLeave=e=>{"touch"!==e.pointerType?(this.hoveredIana=null,this.hoveredOffset||this.hoveredMarker||(this.hoverPos=null)):this.scheduleTouchDismiss(()=>{this.hoveredIana=null,this.hoveredOffset||this.hoveredMarker||(this.hoverPos=null)})},this.onOffsetEnter=(e,t)=>{this.clearDismissTimer(),this.hoveredOffset=t,this.updateHoverPos(e),"touch"===e.pointerType&&this.armTouchAutoDismiss()},this.onOffsetLeave=e=>{"touch"!==e.pointerType?(this.hoveredOffset=null,this.hoveredIana||this.hoveredMarker||(this.hoverPos=null)):this.scheduleTouchDismiss(()=>{this.hoveredOffset=null,this.hoveredIana||this.hoveredMarker||(this.hoverPos=null)})},this.onZoneMove=e=>{this.updateHoverPos(e)},this.onMarkerEnter=(e,t)=>{this.clearDismissTimer(),this.hoveredMarker=t,this.updateHoverPos(e),"touch"===e.pointerType&&this.armTouchAutoDismiss()},this.onMarkerLeave=e=>{"touch"!==e.pointerType?(this.hoveredMarker=null,this.hoveredIana||this.hoveredOffset||(this.hoverPos=null)):this.scheduleTouchDismiss(()=>{this.hoveredMarker=null,this.hoveredIana||this.hoveredOffset||(this.hoverPos=null)})}}static{yt=this}static{this.styles=n`
    :host {
      display: block;
      /* Size container so marker-label CSS can respond to the
         CARD's rendered width (not the viewport — in HA a wide
         screen can hold a narrow column). inline-size containment
         leaves height free to follow the map's aspect ratio. Named,
         because .map-box is a nearer (size) container. */
      container-type: inline-size;
      container-name: geo-card;
      background: var(--ha-card-background, var(--card-background-color, #111));
      border-radius: var(--ha-card-border-radius, 12px);
      overflow: hidden;
      /* Not the theme's text color: all text sits on the dark map or a
         dark popup, so a light theme's dark text was unreadable. */
      color: #fff;
      --geo-tz-bg: rgba(8, 14, 28, 0.85);
      --geo-tz-hour: #d8e2f0;
      --geo-tz-noon: #ffd866;
      --geo-tz-mid: #6ab0ff;
      --geo-tz-tick: rgba(255, 255, 255, 0.35);
      --geo-tz-line: rgba(255, 255, 255, 0.18);
      --geo-tz-line-width: 1;
      --geo-home-marker: var(--accent-color, #ff7a3d);
      --geo-marker-color: #3da9fc;
      --geo-day-brightness: 1.15;
      --geo-night-contrast: 1;
      --geo-twilight-color: #463701;
      --geo-twilight-opacity: 0.26;
    }
    .day-image {
      filter: brightness(var(--geo-day-brightness));
    }
    .night-image {
      filter: contrast(var(--geo-night-contrast));
    }
    /* Warm sunrise/sunset glow stroked along the terminator great
       circle. Blurred + screen-blended so it brightens the day side
       without dimming the night side. */
    .twilight-glow {
      fill: none;
      stroke: var(--geo-twilight-color);
      stroke-linecap: round;
      stroke-linejoin: round;
      opacity: var(--geo-twilight-opacity);
      mix-blend-mode: screen;
      pointer-events: none;
    }
    .frame {
      position: relative;
      width: 100%;
    }
    svg {
      display: block;
      width: 100%;
      height: 100%;
    }
    .readout {
      position: absolute;
      bottom: 10px;
      left: 14px;
      font-family: var(--paper-font-headline_-_font-family, system-ui, sans-serif);
      text-shadow: 0 1px 3px rgba(0, 0, 0, 0.9);
      line-height: 1.15;
    }
    .local-time {
      font-size: clamp(1rem, 2.4vw, 1.7rem);
      font-weight: 500;
      color: var(--geo-clock-color, #fff);
    }
    .utc-time {
      font-size: clamp(0.75rem, 1.4vw, 1rem);
      color: #ffd866;
      opacity: 0.92;
    }
    .date {
      position: absolute;
      bottom: 10px;
      right: 14px;
      font-family: var(--paper-font-headline_-_font-family, system-ui, sans-serif);
      text-shadow: 0 1px 3px rgba(0, 0, 0, 0.9);
      font-size: clamp(0.85rem, 1.6vw, 1.15rem);
      color: var(--geo-clock-color, #fff);
    }
    /* Opt-in panel behind the readout and the date: no one text color
       reads on both sunlit ice and night. Offsets minus the padding
       keep the text where it is without the panel. */
    .readout.backdrop,
    .date.backdrop {
      background: var(--geo-clock-backdrop, rgba(8, 14, 28, 0.6));
      padding: 4px 10px;
      border-radius: 8px;
      bottom: 6px;
    }
    .readout.backdrop {
      left: 4px;
    }
    .date.backdrop {
      right: 4px;
    }

    /* Hour band */
    .tz-bg {
      fill: var(--geo-tz-bg);
    }
    .tz-hour {
      fill: var(--geo-tz-hour);
      font-family: var(--paper-font-headline_-_font-family, system-ui, sans-serif);
      font-weight: 500;
      font-size: 26px;
    }
    .tz-hour.noon {
      fill: var(--geo-tz-noon);
      font-weight: 700;
    }
    .tz-hour.mid {
      fill: var(--geo-tz-mid);
      font-weight: 600;
    }
    .tz-tick {
      stroke: var(--geo-tz-tick);
      stroke-width: 1;
    }

    /* Time-zone boundary overlay — visible offset boundaries with a
       transparent fill so the polygon interior is hit-testable.
       Renders BELOW the IANA layer; IANA captures hover where it
       has coverage (land), and we fall back to this layer's hover
       in the gaps (open ocean, polar strips). */
    .tz-region {
      fill: rgba(255, 255, 255, 0);
      stroke: var(--geo-tz-line);
      stroke-width: var(--geo-tz-line-width);
      stroke-linejoin: round;
      stroke-linecap: round;
      pointer-events: visiblePainted;
      cursor: default;
      transition: fill 120ms ease;
    }
    .tz-region:hover {
      fill: rgba(255, 255, 255, 0.05);
    }
    /* Bands shown as pure chrome (showTimezoneRegions on, hover/popup
       off): no hit-testing, no hover tint. This compound selector
       outranks the bare .tz-region pointer-events rule above, which a
       presentation attribute alone would NOT (CSS beats attributes). */
    .tz-region.is-inert {
      pointer-events: none;
    }
    .tz-region.is-inert:hover {
      fill: rgba(255, 255, 255, 0);
    }
    /* Invisible IANA hit-test layer — tagged with each region's IANA
       tzid so the popup can ask Intl.DateTimeFormat for DST-aware
       local time. Faint tint on hover gives visual feedback that
       the user is over an interactive region. */
    .tz-iana-region {
      fill: rgba(255, 255, 255, 0);
      stroke: rgba(255, 255, 255, 0);
      stroke-width: 0;
      pointer-events: visiblePainted;
      cursor: default;
      transition: fill 120ms ease, stroke 120ms ease, stroke-width 120ms ease;
    }
    .tz-iana-region:hover,
    .tz-iana-region.is-active {
      fill: rgba(255, 255, 255, 0.08);
      stroke: rgba(255, 255, 255, 0.65);
      stroke-width: 1.5;
    }
    /* Home marker — overlay sibling of the SVG, same shape/CSS as
       a regular marker but coloured via the home-specific theme
       variable so users can restyle without touching card config.
       The selector specificity (.home-marker .marker-halo /
       .marker-dot) beats the bare .marker-halo / .marker-dot rules
       above, so the home marker uses --geo-home-marker rather than
       --geo-marker-color. The dot is non-interactive (no popup);
       the label is rendered inline when showHomeMarkerLabel is true. */
    .home-marker .marker-halo,
    .home-marker .marker-dot {
      background: var(--geo-home-marker);
    }
    .home-marker .marker-dot {
      pointer-events: none;
      cursor: default;
    }
    /* A marker with a tap action takes the tap on its whole 36 px halo:
       the 14 px dot is small for a finger. The ring is the dot's own
       pseudo-element, so hover and the popup work as before. */
    .marker.has-action .marker-dot {
      pointer-events: auto;
      cursor: pointer;
    }
    .marker.has-action .marker-dot::before {
      content: '';
      position: absolute;
      width: 36px;
      height: 36px;
      left: 50%;
      top: 50%;
      transform: translate(-50%, -50%);
      border-radius: 50%;
    }
    .marker.has-action .marker-dot:focus-visible {
      outline: 2px solid #fff;
      outline-offset: 2px;
    }
    /* Overlays placed in map percent: Sun, Moon and markers. The box
       fills the frame. The layer is the svg's map box, which is larger
       than the frame where a page overrides the frame's aspect ratio
       and the svg slices (wallpaper.html fills the screen), so the
       overlays stay on their map points. Without container units the
       layer is the frame, which is the map box in a normal card. The
       box takes the markers' z-index, so the stacking is unchanged. */
    .map-box {
      position: absolute;
      inset: 0;
      pointer-events: none;
      z-index: 3;
    }
    .map-layer {
      position: absolute;
      inset: 0;
    }
    @supports (width: 1cqw) {
      .map-box {
        container-type: size;
      }
      .map-layer {
        --geo-map-w: max(100cqw, 100cqh * var(--geo-frame-ar));
        inset: auto;
        width: var(--geo-map-w);
        aspect-ratio: var(--geo-frame-ar);
        left: calc(50cqw - var(--geo-map-w) / 2);
        top: calc(50cqh - var(--geo-map-w) / var(--geo-frame-ar) / 2);
      }
    }
    /* Sun and Moon glyphs. Under the location markers, and never take
       the pointer, so the zone popup still works through them. The
       layer clips a glyph at the map edge (its copy at the other edge
       shows the rest). Each svg needs its size from a class: the bare
       svg rule above stretches an svg to fill its parent, which is
       0 x 0 here. */
    .sky-layer {
      position: absolute;
      inset: 0;
      overflow: hidden;
      z-index: 2;
    }
    .sky-marker {
      position: absolute;
      width: 0;
      height: 0;
    }
    .sky-marker svg {
      position: absolute;
      overflow: visible;
    }
    .sun-glyph {
      width: 24px;
      height: 24px;
      left: -12px;
      top: -12px;
    }
    .sun-glyph path {
      fill: #ffd24d;
      stroke: rgba(0, 0, 0, 0.7);
      stroke-width: 1;
      paint-order: stroke;
    }
    .moon-glyph {
      width: 24px;
      height: 24px;
      left: -12px;
      top: -12px;
    }
    /* User-configured location markers. Rendered as HTML overlay
       (not SVG) so their dot, halo, and label keep a constant CSS
       pixel size regardless of the card's rendered width — SVG
       <text> and circle radii live in viewBox units and shrink
       linearly with the card, which made labels illegible at any
       size below full-screen. The marker container itself is
       positioned in percent (so it tracks the map's drift) but
       its children are sized in px. */
    .marker {
      position: absolute;
      width: 0;
      height: 0;
      pointer-events: none;
      z-index: 3;
    }
    .marker-halo {
      position: absolute;
      width: 36px;
      height: 36px;
      left: -18px;
      top: -18px;
      border-radius: 50%;
      opacity: 0.22;
      pointer-events: none;
      /* Default fill — themes override via --geo-marker-color, and
         per-marker overrides via inline style still win because the
         element-level style attribute beats a host-scope variable. */
      background: var(--geo-marker-color);
    }
    .marker-dot {
      position: absolute;
      width: 14px;
      height: 14px;
      left: -7px;
      top: -7px;
      border-radius: 50%;
      border: 1.2px solid rgba(0, 0, 0, 0.7);
      box-sizing: border-box;
      pointer-events: auto;
      cursor: default;
      transition: transform 120ms ease;
      background: var(--geo-marker-color);
    }
    .marker.is-active .marker-dot {
      transform: scale(1.3);
    }
    .marker-text {
      position: absolute;
      top: 9px;
      left: 0;
      transform: translateX(-50%);
      text-align: center;
      white-space: nowrap;
      pointer-events: none;
      font-family: var(--paper-font-headline_-_font-family, system-ui, sans-serif);
      /* Multi-direction shadow gives a readable outline against
         either bright daylight or dark city-lights imagery without
         the cost of a true SVG paint-order stroke. */
      text-shadow:
        0 1px 2px rgba(0, 0, 0, 0.95),
        0 0 3px rgba(0, 0, 0, 0.85),
        0 0 6px rgba(0, 0, 0, 0.6);
      color: #fff;
    }
    .marker-label {
      font-size: 13px;
      font-weight: 600;
      line-height: 1.15;
    }
    .marker-time {
      font-size: 12px;
      font-weight: 500;
      font-variant-numeric: tabular-nums;
      letter-spacing: 0.02em;
      line-height: 1.15;
      margin-top: 1px;
    }
    /* Compact marker text: tiny time-only — no name, no weekday —
       so a dense marker set stops shingling; full info stays one
       tap away in the popup. Both time forms are always in the
       DOM (.time-full with the weekday, .time-compact without)
       and CSS picks one. Compact engages two ways:
       - .compacted: markerLabelMode 'compact', at every size;
       - .auto: markerLabelMode 'auto' (default), via a container
         query against the CARD's width (:host is the size
         container — the viewport would be the wrong thing to ask
         in an HA dashboard column). Pure CSS, so it tracks
         resizes with no observer; browsers without container
         queries just keep full labels. */
    .marker-time.time-compact {
      display: none;
      font-size: 8px;
      margin-top: 0;
    }
    .marker-text.compacted .marker-label,
    .marker-text.compacted .time-full {
      display: none;
    }
    .marker-text.compacted {
      top: 7px;
    }
    .marker-text.compacted .time-compact {
      display: block;
    }
    @container geo-card (max-width: 519px) {
      .marker-text.auto .marker-label,
      .marker-text.auto .time-full {
        display: none;
      }
      .marker-text.auto {
        top: 7px;
      }
      .marker-text.auto .time-compact {
        display: block;
      }
    }
    /* Custom popup. Positioned via inline transform from JS so it
       follows the cursor; ignores its own pointer events so it never
       steals hover from the underlying region. */
    .tz-popup {
      position: absolute;
      left: 0;
      top: 0;
      pointer-events: none;
      background: rgba(8, 14, 28, 0.92);
      color: #fff;
      border-radius: 8px;
      padding: 8px 12px;
      font-family: var(--paper-font-headline_-_font-family, system-ui, sans-serif);
      box-shadow: 0 4px 18px rgba(0, 0, 0, 0.55);
      max-width: 280px;
      z-index: 5;
    }
    .tz-popup-time {
      font-size: 1.15rem;
      font-weight: 600;
      font-variant-numeric: tabular-nums;
      letter-spacing: 0.02em;
    }
    .tz-popup-date {
      font-size: 0.78rem;
      opacity: 0.78;
      margin-top: 1px;
    }
    .tz-popup-name {
      font-size: 0.9rem;
      color: #ffd866;
      font-weight: 600;
      margin-top: 2px;
    }
    .tz-popup-city {
      font-size: 0.82rem;
      opacity: 0.92;
      margin-top: 1px;
    }
    .tz-popup-offset {
      font-size: 0.72rem;
      opacity: 0.62;
      margin-top: 4px;
      font-variant-numeric: tabular-nums;
    }
    .tz-popup-places {
      font-size: 0.72rem;
      opacity: 0.62;
      margin-top: 3px;
      line-height: 1.3;
    }
  `}setConfig(e){if(!e)throw new Error("geo-clock-card: missing config");const t=function(e,t){if("string"==typeof e&&0!==e.length)try{const i=new URL(e,t),o="undefined"!=typeof location?location.protocol:"https:";return"https:"===i.protocol||"http:"===i.protocol||i.protocol===o?i.href:void 0}catch{return}}(e.imageryBase,import.meta.url)??new URL(".",import.meta.url).href,i=function(e){if(null==e)return;const t=e instanceof Date?e:new Date(e);return Number.isFinite(t.getTime())?t:void 0}(e.now);this.config={twilightDegrees:be(we(e.twilightDegrees,8),1,18),updateInterval:be(we(e.updateInterval,1),1,600),showClock:e.showClock??!0,clockColor:Ae(e.clockColor),clockBackdrop:!0===e.clockBackdrop,showUTC:e.showUTC??!0,showTimezoneBand:e.showTimezoneBand??!0,showTimezoneBoundaries:e.showTimezoneBoundaries??!0,showTimezoneRegions:e.showTimezoneRegions??e.showTimezoneBoundaries??!0,showTimezonePopup:e.showTimezonePopup??!0,timezoneLineColor:Ae(e.timezoneLineColor)??"rgba(255, 255, 255, 0.18)",dayBrightness:be(we(e.dayBrightness,1.15),0,5),nightContrast:be(we(e.nightContrast,1),0,5),twilightColor:Ae(e.twilightColor)??"#463701",twilightOpacity:be(we(e.twilightOpacity,.26),0,1),imageryBase:t.endsWith("/")?t:t+"/",center:e.center??"sun",centerLongitude:Number.isFinite(e.centerLongitude)?be(e.centerLongitude,-180,180):void 0,centerEntity:e.centerEntity,showHomeMarker:e.showHomeMarker??!1,showHomeMarkerLabel:e.showHomeMarkerLabel??!1,homeTapAction:xe(e.home_tap_action),showSunMarker:e.showSunMarker??!1,showMoonMarker:e.showMoonMarker??!1,markers:xt(e.markers),markerLabelMode:"hover"===e.markerLabelMode||"always"===e.markerLabelMode||"compact"===e.markerLabelMode?e.markerLabelMode:"auto",markerColor:Ae(e.markerColor),markerDayColor:Ae(e.markerDayColor),markerNightColor:Ae(e.markerNightColor),markerShowDay:e.markerShowDay??!0,mainTimeSource:zt(e.mainTimeSource),mainTimeEntity:e.mainTimeEntity,locale:ke(e.locale||void 0),timeFormat:$e(e.timeFormat),frozenNow:i};const o=this.config;this.watchedEntities=[...o.markers.map(e=>e.entity),..."entity"===o.center&&o.centerEntity?[o.centerEntity]:[],..."entity"===o.mainTimeSource&&o.mainTimeEntity?[o.mainTimeEntity]:[]];const r=i??new Date;this.displayNow=r,this.mapNow=r,this.ianaTzCache.clear(),this.tzPolygons=null,this.tzIanaPolygons=null,this.tzPolygonsCenterLon=null,this.restartTimer(),this.maybeLoadTimezones(),this.maybeLoadIanaTimezones()}shouldUpdate(e){return 1!==e.size||!e.has("hass")||function(e,t,i){if(!e||!t)return e!==t;const o=e.config,r=t.config;return o!==r&&(o?.latitude!==r?.latitude||o?.longitude!==r?.longitude||o?.time_zone!==r?.time_zone||o?.location_name!==r?.location_name)||e.locale?.time_format!==t.locale?.time_format||i.some(i=>e.states?.[i]!==t.states?.[i])}(e.get("hass"),this.hass,this.watchedEntities)}willUpdate(e){if(e.has("hass")&&null===this.tzIanaData&&this.maybeLoadIanaTimezones(),e.has("previewNow")&&!this.config?.frozenNow)if(this.previewNow)null===this.previewCenterLon&&(this.previewCenterLon=this.resolveCenterLon(this.mapNow),this.stopTimer());else if(e.get("previewNow")){this.previewCenterLon=null;const e=new Date;this.displayNow=e,this.mapNow=e,this.restartTimer()}}connectedCallback(){if(super.connectedCallback(),!this.config?.frozenNow){const e=new Date;this.displayNow=e,this.mapNow=e}this.attachVisibilityObservers(),this.restartTimer(),this.maybeLoadTimezones(),this.maybeLoadIanaTimezones()}disconnectedCallback(){super.disconnectedCallback(),this.stopTimer(),this.clearDismissTimer(),this.clearIdleTimer(),this.detachVisibilityObservers(),this.hoverPosRaf&&(cancelAnimationFrame(this.hoverPosRaf),this.hoverPosRaf=0)}attachVisibilityObservers(){"undefined"==typeof IntersectionObserver||this.intersectionObserver||(this.intersectionObserver=new IntersectionObserver(e=>{const t=e[e.length-1];this.intersecting=!t||t.isIntersecting,this.recomputeVisibility()},{threshold:0}),this.intersectionObserver.observe(this)),"undefined"==typeof document||this.onTabVisibility||(this.onTabVisibility=()=>this.recomputeVisibility(),document.addEventListener("visibilitychange",this.onTabVisibility))}detachVisibilityObservers(){this.intersectionObserver?.disconnect(),this.intersectionObserver=void 0,this.onTabVisibility&&"undefined"!=typeof document&&document.removeEventListener("visibilitychange",this.onTabVisibility),this.onTabVisibility=void 0}recomputeVisibility(){const e="undefined"==typeof document||"hidden"!==document.visibilityState,t=this.intersecting&&e;if(t!==this.isCardVisible){if(this.isCardVisible=t,t){const e=new Date;this.displayNow=e,this.mapNow=e}this.restartTimer()}}restartTimer(){if(this.stopTimer(),!this.config||!this.isConnected)return;if(this.config.frozenNow)return;if(this.previewNow)return;const e=this.isCardVisible?1e3*this.config.updateInterval:18e5;this.timer=setInterval(()=>this.tick(),e)}tick(){const e=new Date;this.displayNow=e,Math.abs(e.getTime()-this.mapNow.getTime())>=10546.875&&(this.mapNow=e)}stopTimer(){void 0!==this.timer&&(clearInterval(this.timer),this.timer=void 0)}maybeLoadTimezones(){if(!this.config?.showTimezoneRegions||null!==this.tzData)return;(function(e){if(st&&nt===e)return st;nt=e;const t=fetch(e).then(e=>{if(!e.ok)throw new Error(`tz fetch failed: ${e.status}`);return e.json()}).catch(e=>{throw st===t&&(st=null,nt=null),e});return st=t,t})(this.config.imageryBase+"timezones.json").then(e=>{this.tzData=e,this.requestUpdate()}).catch(e=>{console.warn("geo-clock-card: timezone overlay failed to load:",e)})}maybeLoadIanaTimezones(){if(!this.config||null!==this.tzIanaData)return;const e=this.config.markers.length>0,t="entity"===this.config.mainTimeSource,i=void 0!==this.hass&&("home"===this.config.mainTimeSource||this.config.showHomeMarker&&this.config.showHomeMarkerLabel)&&"string"!=typeof this.hass.config?.time_zone;if(!(this.config.showTimezoneBoundaries||e||t||i))return;const o=this.config.imageryBase+"timezones-iana.json";this.tzIanaLoadingUrl!==o&&(this.tzIanaLoadingUrl=o,function(e){if(Ze&&Ye===e)return Ze;Ye=e;const t=fetch(e).then(e=>{if(!e.ok)throw new Error(`iana tz fetch failed: ${e.status}`);return e.json()}).catch(e=>{throw Ze===t&&(Ze=null,Ye=null),e});return Ze=t,t}(o).then(e=>{this.tzIanaLoadingUrl=null,this.tzIanaData=e,this.ianaTzCache.clear(),this.requestUpdate(),this.dispatchEvent(new CustomEvent("geoclock-tz-ready",{bubbles:!0,composed:!0}))}).catch(e=>{this.tzIanaLoadingUrl=null,console.warn("geo-clock-card: IANA timezone overlay failed to load:",e)}))}static{this.FALLBACK_CENTER_LON=0}resolveCenterLon(e){if(!this.config)return _e(e).lon;switch(this.config.center){case"home":{const e=this.hass?.config?.longitude;return"number"==typeof e?e:(this.warnFallback("home","hass.config.longitude is not set; falling back to Greenwich (0°)"),yt.FALLBACK_CENTER_LON)}case"longitude":return"number"==typeof this.config.centerLongitude?this.config.centerLongitude:(this.warnFallback("longitude","centerLongitude not set; falling back to Greenwich (0°)"),yt.FALLBACK_CENTER_LON);case"entity":{const e=this.config.centerEntity,t=e?this.hass?.states?.[e]:void 0,i=t?.attributes?.longitude;return"number"==typeof i?i:(this.warnFallback("entity",e?`entity '${e}' has no numeric longitude attribute; falling back to Greenwich (0°)`:"centerEntity not set; falling back to Greenwich (0°)"),yt.FALLBACK_CENTER_LON)}default:return _e(e).lon}}warnFallback(e,t){const i=`${e}|${t}`;this.warnedFallback!==i&&(this.warnedFallback=i,console.warn(`geo-clock-card: center mode '${e}' — ${t}`))}resolveHomeLatLon(){const e=this.hass?.config?.latitude,t=this.hass?.config?.longitude;return"number"!=typeof e||"number"!=typeof t?null:{lat:e,lon:t}}lookupIanaTz(e,t){if(!this.tzIanaData)return null;const i=`${e.toFixed(2)},${t.toFixed(2)}`;let o=this.ianaTzCache.get(i);if(void 0===o){const r=function(e,t,i){if("number"!=typeof t||"number"!=typeof i||!Number.isFinite(t)||!Number.isFinite(i))return null;const o=((i+180)%360+360)%360-180;for(const i of e.features){const e="Polygon"===i.geometry.type?[i.geometry.coordinates]:i.geometry.coordinates;for(const r of e)if(0!==r.length&&tt(r[0],o,t)&&!r.slice(1).some(e=>tt(e,o,t)))return i.properties.tzid}return null}(this.tzIanaData,e,t);o=r&&We(r),this.ianaTzCache.size>=512&&this.ianaTzCache.clear(),this.ianaTzCache.set(i,o)}return o}get hourCycle(){return this.config?function(e,t){const i="auto"===e?t:e;return"12"===i?"h12":"24"===i?"h23":void 0}(this.config.timeFormat,this.hass?.locale?.time_format):void 0}resolveMainTimezone(){if(this.config)switch(this.config.mainTimeSource){case"device":return;case"home":{const e=this.hass?.config?.time_zone;if("string"==typeof e&&e)return We(e)??void 0;const t=this.resolveHomeLatLon();return t&&this.tzIanaData?this.lookupIanaTz(t.lat,t.lon)??void 0:void 0}case"entity":{const e=this.config.mainTimeEntity,t=e?this.hass?.states?.[e]:void 0,i=t?.attributes?.latitude,o=t?.attributes?.longitude;return"number"==typeof i&&"number"==typeof o&&this.tzIanaData?this.lookupIanaTz(i,o)??void 0:void 0}}}get resolvedMarkers(){return this.resolveMarkers()}get tzReady(){return null!==this.tzIanaData}resolveMarkers(){if(!this.config||0===this.config.markers.length)return[];const e=[];for(const t of this.config.markers){const i=this.hass?.states?.[t.entity];if(!i)continue;const o=i.attributes?.latitude,r=i.attributes?.longitude;if("number"!=typeof o||"number"!=typeof r)continue;const s="string"==typeof i.attributes?.friendly_name?i.attributes.friendly_name:t.entity,n="string"==typeof t.label&&t.label.trim()||s,a=this.lookupIanaTz(o,r);e.push({entity:t.entity,label:n,color:Ae(t.color)??this.config.markerColor,dayColor:Ae(t.dayColor)??this.config.markerDayColor,nightColor:Ae(t.nightColor)??this.config.markerNightColor,lat:o,lon:r,tzid:a,tapAction:t.tap_action})}return e}terminatorGeometry(e,t){const i=e.getTime(),o=this.terminatorCache;if(o&&o.mapNowMs===i&&o.centerLon===t)return o;const r=_e(e),s=function(e,t={}){const i=t.stepDeg??1,o=(t.centerLon??180)-180;let r=e.lat;Math.abs(r)<Ue&&(r=r>=0?Ue:-1e-4);const s=Math.tan(r*Ie),n=[];for(let t=0;t<=360;t+=i){const i=(o+t-e.lon)*Ie,r=Math.atan(-Math.cos(i)/s)*Oe;n.push([t,r])}return n}(r,{centerLon:t}),n=r.lat>=0?-90:90,a=s.slice(0,-1),l=[...a.map(([e,t])=>[e-360,t]),...a,...s.map(([e,t])=>[e+360,t])],h={mapNowMs:i,centerLon:t,points:Re([...a.slice(a.length-45).map(([e,t])=>[e-360,t]),...a.map(([e,t])=>[e,t]),...s.slice(0,46).map(([e,t])=>[e+360,t]),[405,n],[-45,n]],bt,wt),curvePoints:Re(l,bt,wt)};return this.terminatorCache=h,h}render(){if(!this.config)return q``;const e=this.config.frozenNow??this.previewNow,t=e??this.mapNow,i=e??this.displayNow,o=null!==this.previewNow&&void 0===this.config.frozenNow&&"sun"===this.config.center&&null!==this.previewCenterLon?this.previewCenterLon:this.resolveCenterLon(t),r=_e(t),{points:s,curvePoints:n}=this.terminatorGeometry(t,o),a=2*this.config.twilightDegrees*wt/180,l=Math.max(.5,a/8),h=Math.max(4,.55*a),c=Math.max(1,a/5),d=this.config.imageryBase+function(e){const t=e.getUTCDate();let i,o=e.getUTCMonth()+1;return t<8?i="start":t<23?i="mid":(i="start",o=12===o?1:o+1),`blue-marble-${String(o).padStart(2,"0")}-${i}-2048.jpg`}(t),p=this.config.imageryBase+"black-marble-2048.jpg",u=(-o/360*bt%bt+bt)%bt;let m=0;if(this.config.showTimezoneRegions||this.config.showTimezoneBoundaries){const e=this.tzPolygonsCenterLon,t=null===e||Math.abs(e-o)>.5,i=t?o:e??o;this.tzData&&(t||null===this.tzPolygons)&&(this.tzPolygons=function(e,t,i,o=180){const r=[];for(const s of e.features){const e="Polygon"===s.geometry.type?[s.geometry.coordinates]:s.geometry.coordinates;let n="";for(const r of e)0!==r.length&&(n+=Xe(r[0],t,i,o));n&&r.push({offset:s.properties.zone,offsetLabel:at(s.properties.zone,s.properties.time_zone),name:s.properties.name??null,places:lt(s.properties.places??""),d:n})}return r}(this.tzData,bt,wt,i)),this.tzIanaData&&(t||null===this.tzIanaPolygons)&&(this.tzIanaPolygons=function(e){const t=e=>{let t=1/0,i=1/0,o=-1/0,r=-1/0;const s=/[ML]([\d.\-]+),([\d.\-]+)/g;let n;for(;n=s.exec(e);){const e=parseFloat(n[1]),s=parseFloat(n[2]);e<t&&(t=e),e>o&&(o=e),s<i&&(i=s),s>r&&(r=s)}return isFinite(t)?(o-t)*(r-i):0};return[...e].sort((e,i)=>t(i.d)-t(e.d))}(function(e,t,i,o=180){const r=[];for(const s of e.features){const e="Polygon"===s.geometry.type?[s.geometry.coordinates]:s.geometry.coordinates;let n="";for(const r of e){if(0===r.length)continue;const e=r[0];n+=Xe(e,t,i,o);const s=Math.sign(et(e));for(let e=1;e<r.length;e++){const a=r[e];n+=Xe(Math.sign(et(a))===s?[...a].reverse():a,t,i,o)}}n&&r.push({tzid:s.properties.tzid,cityLabel:it(s.properties.tzid),d:n})}return r}(this.tzIanaData,bt,wt,i))),this.tzPolygonsCenterLon=i,m=(i-o)/360*bt}const f=this.resolveMainTimezone(),g=this.hourCycle,v=function(e,t,i,o){return je(i,{hour:"numeric",minute:"2-digit",second:"2-digit",timeZoneName:"short",...Ve(o),...t?{timeZone:t}:{}}).format(e)}(i,f,this.config.locale,g),y=function(e){const t=String(e.getUTCHours()).padStart(2,"0"),i=String(e.getUTCMinutes()).padStart(2,"0"),o=String(e.getUTCSeconds()).padStart(2,"0");return`${t}:${i}:${o} UTC`}(i),b=function(e,t,i){return je(i,{weekday:"short",month:"short",day:"numeric",year:"numeric",...t?{timeZone:t}:{}}).format(e)}(i,f,this.config.locale),w=this.resolveMarkers(),k=this.config.showSunMarker||this.config.showMoonMarker,$=this.config.showTimezoneBand,A=$?-44:0,x=$?1068:wt,z=`aspect-ratio: 2048 / ${x}; --geo-frame-ar: ${(bt/x).toFixed(6)}; --geo-day-brightness: ${this.config.dayBrightness}; --geo-night-contrast: ${this.config.nightContrast}; --geo-twilight-color: ${this.config.twilightColor}; --geo-twilight-opacity: ${this.config.twilightOpacity}; --geo-tz-line: ${this.config.timezoneLineColor};`+(this.config.clockColor?` --geo-clock-color: ${this.config.clockColor};`:"");return q`
      <div class="frame" style="${z}">
        <svg
          viewBox="0 ${A} ${bt} ${x}"
          preserveAspectRatio="xMidYMid slice"
          aria-label="World map with current day/night terminator"
        >
          <defs>
            <!-- objectBoundingBox percentages, NOT userSpaceOnUse:
                 WebKit rasterizes mask content per masked element,
                 and an explicit user-space filter region spanning
                 the full 3×MAP_W tile range made the mask resolve
                 to black for the second night-image tile — a hard
                 day/night edge at the image seam. Percentages of
                 the polygon's bbox (which always spans the full
                 tiled width and nearly full map height) sidestep
                 that and still leave 3σ headroom: 5% of 6144 px
                 horizontally and ~10% of ≥757 px vertically both
                 comfortably exceed 3σ at the max twilightDegrees
                 of 18 (σ ≈ 51 px). -->
            <filter
              id="feather"
              x="-5%"
              y="-10%"
              width="110%"
              height="120%"
              filterUnits="objectBoundingBox"
            >
              <feGaussianBlur stdDeviation="${l}" />
            </filter>
            <!-- Mask region is exactly ONE viewport (x 0..MAP_W):
                 WebKit silently drops mask content beyond roughly
                 a viewport's width, so the previous 3x-wide
                 region truncated the night layer with a hard
                 vertical edge at the image-tile boundary. The
                 polygon overhangs the region by OVERHANG_DEG (45°)
                 on each side (see tiledPolyVertices) so the feather
                 blur never reaches its closing edges, and the
                 region's own hard clip at x=0/MAP_W is invisible
                 because adjacent <use> instances of the night
                 unit abut exactly there with periodic content. -->
            <mask
              id="night-mask"
              maskUnits="userSpaceOnUse"
              x="0"
              y="0"
              width="${bt}"
              height="${wt}"
            >
              <rect
                x="0" y="0"
                width="${bt}" height="${wt}"
                fill="black" />
              <!-- Three copies of the feathered night polygon at
                   ±MAP_W. WebKit clips each FILTERED mask element
                   to ~one viewport's width from the element's own
                   left edge (measured empirically: the night
                   layer always truncated at polygonLeft + MAP_W).
                   Tiling the polygon as separate copies means
                   each copy's clipped right tail is covered by
                   the next copy — and because every copy blurs
                   the SAME periodic geometry, the hand-off pixels
                   compute identical values, so no seam. -->
              <polygon id="night-poly" points="${s}" fill="white" filter="url(#feather)" />
              <use href="#night-poly" x="${-2048}" />
              <use href="#night-poly" x="${bt}" />
            </mask>
            <!-- Same objectBoundingBox rationale as #feather above.
                 The vertical margin is the one that was clipping:
                 the polyline's bbox height at solstice is ~757 px
                 and the glow needs 3σ + strokeWidth/2 ≈ 180 px at
                 twilightDegrees 18, so ±25% (~190 px) clears it.
                 Horizontally the bbox spans the full 6144 px tiled
                 width, so even 3% is over 180 px. -->
            <filter
              id="twilight-blur"
              x="-5%"
              y="-25%"
              width="110%"
              height="150%"
              filterUnits="objectBoundingBox"
            >
              <feGaussianBlur stdDeviation="${c}" />
            </filter>
          </defs>

          <image class="day-image" href="${d}"
                 x="${u-bt}" y="0"
                 width="${bt}" height="${wt}"
                 preserveAspectRatio="none"/>
          <image class="day-image" href="${d}"
                 x="${u}" y="0"
                 width="${bt}" height="${wt}"
                 preserveAspectRatio="none"/>
          <!-- The night unit: both wrap tiles of the night image
               under one mask whose region is a single viewport.
               Letterbox bars are covered by <use> copies of the
               whole unit — each instance carries its mask region
               along with it, so every copy is self-consistently
               masked and the seams at x=0/MAP_W are invisible
               (periodic content meets exactly). This sidesteps
               the WebKit wide-mask truncation described at the
               mask definition above. -->
          <g id="night-unit" mask="url(#night-mask)">
            <image class="night-image" href="${p}"
                   x="${u-bt}" y="0"
                   width="${bt}" height="${wt}"
                   preserveAspectRatio="none"/>
            <image class="night-image" href="${p}"
                   x="${u}" y="0"
                   width="${bt}" height="${wt}"
                   preserveAspectRatio="none"/>
          </g>
          <use href="#night-unit" x="${-2048}" pointer-events="none"/>
          <use href="#night-unit" x="${bt}" pointer-events="none"/>

          <!-- Single tiled twilight-glow polyline. Points are
               pre-tiled at x = curve, curve-MAP_W, curve+MAP_W
               (see tiledCurve above) so the dusk rim is one
               continuous stroke across the wrap range — no
               per-segment round-caps creating jags at the
               seams, and the Gaussian-blur filter has a single
               bounding box to work against. -->
          <polyline class="twilight-glow"
                    points="${n}"
                    stroke-width="${h}"
                    filter="url(#twilight-blur)"/>

          <!-- Wrap-tile copies are <use> references to the central
               layer, not duplicated subtrees: one node per copy
               instead of ~419, no duplicated path data in the DOM,
               and the instances track the referenced subtree live
               (a hover highlight on the central copy mirrors into
               the wrap copies, which is correct — it IS the same
               zone). The outer translate absorbs sub-threshold
               centerLon drift (see tzDriftPx above). -->
          ${this.tzPolygons&&this.config.showTimezoneRegions?j`
                <g transform="translate(${m} 0)">
                  ${ye([this.tzPolygons,this.config.showTimezoneBoundaries],()=>j`
                  <g id="tz-offset-layer">
                    ${this.tzPolygons.map(e=>this.config?.showTimezoneBoundaries?j`<path class="tz-region" d="${e.d}"
                                       @pointerenter=${t=>this.onOffsetEnter(t,e)}
                                       @pointermove=${this.onZoneMove}
                                       @pointerleave=${this.onOffsetLeave}/>`:j`<path class="tz-region is-inert" d="${e.d}"/>`)}
                  </g>
                  <use href="#tz-offset-layer" x="${-2048}" pointer-events="none"/>
                  <use href="#tz-offset-layer" x="${bt}" pointer-events="none"/>`)}
                </g>
              `:""}
          ${this.tzIanaPolygons&&this.config.showTimezoneBoundaries?j`
                <g transform="translate(${m} 0)">
                  ${ye([this.tzIanaPolygons,this.hoveredIana?.tzid],()=>j`
                  <g id="tz-iana-layer">
                    ${this.tzIanaPolygons.map(e=>j`<path class="tz-iana-region${this.hoveredIana?.tzid===e.tzid?" is-active":""}" d="${e.d}"
                                       @pointerenter=${t=>this.onIanaEnter(t,e)}
                                       @pointermove=${this.onZoneMove}
                                       @pointerleave=${this.onIanaLeave}/>`)}
                  </g>
                  <use href="#tz-iana-layer" x="${-2048}" pointer-events="none"/>
                  <use href="#tz-iana-layer" x="${bt}" pointer-events="none"/>`)}
                </g>
              `:""}

          ${$?j`
                <g id="hour-band">${Fe(t,bt,o,"h23"===g)}</g>
                <use href="#hour-band" x="${-2048}" pointer-events="none"/>
                <use href="#hour-band" x="${bt}" pointer-events="none"/>
              `:""}
        </svg>
        ${k||this.config.showHomeMarker||w.length>0?q`<div class="map-box"><div class="map-layer">
              ${k?q`<div class="sky-layer">
                    ${this.renderSkyMarkers(t,o,A,x,r)}
                  </div>`:""}
              ${this.config.showHomeMarker?this.renderHomeMarkerOverlay(i,o,A,x):""}
              ${w.length>0?this.renderMarkerOverlay(w,i,o,A,x,r):""}
            </div></div>`:""}
        ${this.config.showClock?q`<div
                class=${this.config.clockBackdrop?"readout backdrop":"readout"}
              >
                <div class="local-time">${v}</div>
                ${this.config.showUTC?q`<div class="utc-time">${y}</div>`:""}
              </div>
              <div class=${this.config.clockBackdrop?"date backdrop":"date"}>${b}</div>`:""}
        ${this.renderPopup(i)}
      </div>
    `}getCardSize(){return 4}static async getConfigElement(){return await Promise.resolve().then(function(){return Tt}),document.createElement("geo-clock-card-editor")}static getStubConfig(){return{type:"custom:geo-clock-card",center:"sun"}}static{this.TOUCH_DISMISS_MS=2500}static{this.HOVER_IDLE_MS=3e4}clearDismissTimer(){void 0!==this.dismissTimer&&(clearTimeout(this.dismissTimer),this.dismissTimer=void 0)}clearIdleTimer(){void 0!==this.idleTimer&&(clearTimeout(this.idleTimer),this.idleTimer=void 0)}armIdleDismiss(){this.clearIdleTimer(),this.idleTimer=setTimeout(()=>{this.idleTimer=void 0,this.hoveredIana=null,this.hoveredOffset=null,this.hoveredMarker=null,this.hoverPos=null},yt.HOVER_IDLE_MS)}scheduleTouchDismiss(e){this.clearDismissTimer(),this.dismissTimer=setTimeout(()=>{this.dismissTimer=void 0,e()},yt.TOUCH_DISMISS_MS)}updateHoverPos(e){"touch"!==e.pointerType&&this.armIdleDismiss();const t=e.currentTarget.closest(".frame");if(!t)return;const i=t.getBoundingClientRect();this.hoverPosPending={x:e.clientX-i.left,y:e.clientY-i.top},this.hoverPosRaf||(this.hoverPosRaf=requestAnimationFrame(()=>{this.hoverPosRaf=0,this.hoverPosPending&&(this.hoverPos=this.hoverPosPending)}))}renderHomeMarkerOverlay(e,t,i,o){const r=this.resolveHomeLatLon();if(!r)return"";if(!this.config)return"";const{x:s,y:n}=He(r.lat,r.lon,bt,wt,t),a=s/bt*100,l=(n-i)/o*100,h=this.config.showHomeMarkerLabel,c=this.config.homeTapAction,d=this.resolveHomeTimezone(),p=this.config.markerLabelMode,u="compact"===p?"marker-text compacted":"auto"===p?"marker-text auto":"marker-text",m=this.hass?.config?.location_name&&"string"==typeof this.hass.config.location_name?this.hass.config.location_name:"Home",f=this.hourCycle,g=d?At(e,d,this.config.markerShowDay,this.config.locale,f):"",v=d?At(e,d,!1,this.config.locale,f):"";return q`
      <div
        class="marker home-marker${c?" has-action":""}"
        style="left: ${a}%; top: ${l}%;"
      >
        <div class="marker-halo"></div>
        <div
          class="marker-dot"
          role=${c?"button":K}
          tabindex=${c?"0":K}
          aria-label=${c?m:K}
          @click=${e=>this.runTapAction(e,"zone.home",c)}
          @keydown=${e=>this.runTapAction(e,"zone.home",c)}
        ></div>
        ${h?q`
              <div class=${u}>
                <div class="marker-label">${m}</div>
                ${g?q`<div class="marker-time time-full">${g}</div>`:""}
                ${v?q`<div class="marker-time time-compact">${v}</div>`:""}
              </div>
            `:""}
      </div>
    `}renderSkyMarkers(e,t,i,o,r){const s=[],n=(e,r,n)=>{const{x:a,y:l}=He(e.lat,e.lon,bt,wt,t),h=(l-i)/o*100;(a<204.8?[a,a+bt]:a>1843.2?[a,a-bt]:[a]).forEach((e,t)=>{s.push(q`<div
          class="sky-marker ${r}"
          style="left: ${e/bt*100}%; top: ${h}%;"
        >${n(t)}</div>`)})};if(this.config?.showMoonMarker){const t=function(e){const t=(e.getTime()-De)/864e5,i=t/36525,o=218.32+481267.881*i+6.29*Le(135+477198.87*i)-1.27*Le(259.3-413335.36*i)+.66*Le(235.7+890534.22*i)+.21*Le(269.9+954397.74*i)-.19*Le(357.5+35999.05*i)-.11*Le(186.5+966404.03*i),r=5.13*Le(93.3+483202.02*i)+.28*Le(228.2+960400.89*i)-.28*Le(318.3+6003.15*i)-.17*Le(217.6-407332.21*i),s=(23.439291-.0130042*i)*Ee,n=o*Ee,a=r*Ee,l=Math.atan2(Math.sin(n)*Math.cos(s)-Math.tan(a)*Math.sin(s),Math.cos(n))*Pe;return{lat:Math.asin(Math.sin(a)*Math.cos(s)+Math.cos(a)*Math.sin(s)*Math.sin(n))*Pe,lon:(h=l-(280.46061837+360.98564736629*t),((h+180)%360+360)%360-180)};var h}(e),i=function(e,t){return`M0,${-e} A${e},${e} 0 0 1 0,${e} A${+(Math.abs(1-2*t)*e).toFixed(3)},${e} 0 0 ${t<.5?0:1} 0,${-e} Z`}(12,function(e){return e<.03?0:e>.97?1:Math.min(.8,Math.max(.2,e))}(function(e,t){const i=Le(e.lat)*Le(t.lat)+Math.cos(e.lat*Ee)*Math.cos(t.lat*Ee)*Math.cos((t.lon-e.lon)*Ee);return(1-Math.max(-1,Math.min(1,i)))/2}(t,r))),o=function(e,t){const i=e.lat*Ee,o=t.lat*Ee,r=(t.lon-e.lon)*Ee,s=Math.cos(o)*Math.sin(r),n=Math.cos(i)*Math.sin(o)-Math.sin(i)*Math.cos(o)*Math.cos(r);return Math.atan2(-n,s/Math.cos(i))*Pe}(t,r).toFixed(1);n(t,"moon",e=>function(e,t,i){return q`<svg class="moon-glyph" viewBox="-12 -12 24 24" aria-hidden="true">
    <defs>
      <clipPath id="${e}-disc"><circle r="12" /></clipPath>
      <filter id="${e}-soft" x="-20%" y="-20%" width="140%" height="140%">
        <feGaussianBlur stdDeviation="0.45" />
      </filter>
      <mask id="${e}-shade" maskUnits="userSpaceOnUse" x="-13" y="-13" width="26" height="26">
        <rect x="-13" y="-13" width="26" height="26" fill="white" />
        <path d="${t}" transform="rotate(${i})" fill="black" filter="url(#${e}-soft)" />
      </mask>
    </defs>
    <image href="${"data:image/jpeg;base64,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"}" x="-12" y="-12" width="24" height="24" clip-path="url(#${e}-disc)" />
    <circle r="12" fill="rgba(4, 6, 16, 0.7)" mask="url(#${e}-shade)" />
    <circle r="11.7" fill="none" stroke="rgba(255, 255, 255, 0.6)" stroke-width="0.8" />
  </svg>`}(`geo-moon-${e}`,i,o))}return this.config?.showSunMarker&&n(r,"sun",()=>kt),s}resolveHomeTimezone(){const e=this.hass?.config?.time_zone;if("string"==typeof e&&e)return We(e)??void 0;const t=this.resolveHomeLatLon();return t&&this.tzIanaData?this.lookupIanaTz(t.lat,t.lon)??void 0:void 0}renderMarkerOverlay(e,t,i,o,r,s){if(!this.config)return"";const n=this.config.markerLabelMode,a="compact"===n?"marker-text compacted":"auto"===n?"marker-text auto":"marker-text",l=this.hourCycle;return e.map(e=>{const{x:h,y:c}=He(e.lat,e.lon,bt,wt,i),d=h/bt*100,p=(c-o)/r*100,u=e.tzid?At(t,e.tzid,this.config.markerShowDay,this.config.locale,l):"",m=e.tzid?At(t,e.tzid,!1,this.config.locale,l):"",f=this.hoveredMarker?.entity===e.entity,g=function(e,t,i){if(e||t)return i?e??t:t??e}(e.dayColor,e.nightColor,Ne(e.lat,e.lon,s))??e.color,v=g?`background: ${g};`:"";return q`
        <div
          class="marker${f?" is-active":""}${e.tapAction?" has-action":""}"
          style="left: ${d}%; top: ${p}%;"
        >
          <div class="marker-halo" style=${v}></div>
          <div
            class="marker-dot"
            style=${v}
            role=${e.tapAction?"button":K}
            tabindex=${e.tapAction?"0":K}
            aria-label=${e.tapAction?e.label:K}
            @pointerenter=${t=>this.onMarkerEnter(t,e)}
            @pointermove=${this.onZoneMove}
            @pointerleave=${this.onMarkerLeave}
            @click=${t=>this.runTapAction(t,e.entity,e.tapAction)}
            @keydown=${t=>this.runTapAction(t,e.entity,e.tapAction)}
          ></div>
          ${"hover"!==n?q`
                <div class=${a}>
                  <div class="marker-label">${e.label}</div>
                  ${u?q`<div class="marker-time time-full">${u}</div>`:""}
                  ${m?q`<div class="marker-time time-compact">${m}</div>`:""}
                </div>
              `:""}
        </div>
      `})}runTapAction(e,t,i){if(i){if(e instanceof KeyboardEvent){if("Enter"!==e.key&&" "!==e.key)return;e.preventDefault()}e.stopPropagation(),this.clearDismissTimer(),this.clearIdleTimer(),this.hoveredIana=null,this.hoveredOffset=null,this.hoveredMarker=null,this.hoverPos=null,this.dispatchEvent(new CustomEvent("hass-action",{bubbles:!0,composed:!0,detail:ze(t,i)}))}}armTouchAutoDismiss(){this.scheduleTouchDismiss(()=>{this.hoveredIana=null,this.hoveredOffset=null,this.hoveredMarker=null,this.hoverPos=null})}renderPopup(e){if(!this.hoverPos)return q``;if(!1===this.config?.showTimezonePopup)return q``;const t=this.shadowRoot?.querySelector(".frame"),i=t?.clientWidth??1280,o=t?.clientHeight??720,r=this.hoverPos.x>.55*i,s=this.hoverPos.y>.5*o,n=r?-260:14,a=s?-14:14,l=s?" translateY(-100%)":"",h=`transform: translate(${this.hoverPos.x+n}px, ${this.hoverPos.y+a}px)${l};`;if(this.hoveredMarker){const t=this.hoveredMarker;if(t.tzid){const i=rt(e,t.tzid,this.config?.locale,this.hourCycle);return q`
          <div class="tz-popup" style=${h}>
            <div class="tz-popup-time">${i.time}</div>
            <div class="tz-popup-date">${i.date}</div>
            <div class="tz-popup-name">${t.label}</div>
            <div class="tz-popup-offset">${i.offset} · ${t.tzid}</div>
          </div>
        `}return q`
        <div class="tz-popup" style=${h}>
          <div class="tz-popup-name">${t.label}</div>
          <div class="tz-popup-offset">${t.entity}</div>
        </div>
      `}if(this.hoveredIana){const t=this.hoveredIana,i=We(t.tzid);if(!i)return q`
          <div class="tz-popup" style=${h}>
            <div class="tz-popup-city">${t.cityLabel}</div>
            <div class="tz-popup-offset">${t.tzid}</div>
          </div>
        `;const o=rt(e,i,this.config?.locale,this.hourCycle);return q`
        <div class="tz-popup" style=${h}>
          <div class="tz-popup-time">${o.time}</div>
          <div class="tz-popup-date">${o.date}</div>
          <div class="tz-popup-name">${o.name}</div>
          <div class="tz-popup-city">${t.cityLabel}</div>
          <div class="tz-popup-offset">${o.offset} · ${t.tzid}</div>
        </div>
      `}if(this.hoveredOffset){const t=this.hoveredOffset,i=function(e,t,i,o){const r=new Date(e.getTime()+36e5*t),s=je(i,{timeZone:"UTC",hour:"numeric",minute:"2-digit",second:"2-digit",...Ve(o)}).format(r),n=je(i,{timeZone:"UTC",weekday:"short",month:"short",day:"numeric"}).format(r);return{time:s,date:n}}(e,t.offset,this.config?.locale,this.hourCycle);return q`
        <div class="tz-popup" style=${h}>
          <div class="tz-popup-time">${i.time}</div>
          <div class="tz-popup-date">${i.date}</div>
          ${t.name?q`<div class="tz-popup-name">${t.name}</div>`:""}
          <div class="tz-popup-offset">${t.offsetLabel}</div>
          ${t.places?q`<div class="tz-popup-places">${t.places}</div>`:""}
        </div>
      `}return q``}};function At(e,t,i,o,r){const s=je(o,{hour:"numeric",minute:"2-digit",...Ve(r),...t?{timeZone:t}:{}}).format(e);if(!i)return s;return`${s} ${je(o,{weekday:"short",...t?{timeZone:t}:{}}).format(e)}`}function xt(e){if(!Array.isArray(e))return[];const t=[];for(const i of e){if(!i||"string"!=typeof i.entity)continue;const e=i.entity.trim();e&&t.push({entity:e,label:"string"==typeof i.label&&""!==i.label.trim()?i.label:void 0,color:"string"==typeof i.color?i.color:void 0,dayColor:"string"==typeof i.dayColor?i.dayColor:void 0,nightColor:"string"==typeof i.nightColor?i.nightColor:void 0,tap_action:xe(i.tap_action)})}return t}function zt(e){return"device"===e||"entity"===e?e:"home"}var Mt;e([me({attribute:!1})],$t.prototype,"hass",void 0),e([fe()],$t.prototype,"displayNow",void 0),e([fe()],$t.prototype,"mapNow",void 0),e([me({attribute:!1})],$t.prototype,"previewNow",void 0),e([fe()],$t.prototype,"hoveredIana",void 0),e([fe()],$t.prototype,"hoveredOffset",void 0),e([fe()],$t.prototype,"hoveredMarker",void 0),e([fe()],$t.prototype,"hoverPos",void 0),$t=yt=e([de("geo-clock-card")],$t),window.customCards=window.customCards||[],window.customCards.push({type:"geo-clock-card",name:"Geo Clock Card",description:"World map with a live day/night terminator (NASA Blue/Black Marble).",preview:!0});let Ct=class extends he{static{Mt=this}setConfig(e){this._config=e,this.loadCardHelpers()}async loadCardHelpers(){if(!this._helpers)try{const e=window.loadCardHelpers;if("function"!=typeof e)return void(this._helpers={});this._helpers=await e()}catch(e){console.warn("geo-clock-card editor: loadCardHelpers failed",e),this._helpers={}}}static{this.styles=n`
    :host {
      display: block;
    }
    .section {
      padding: 12px 0;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }
    .section + .section {
      border-top: 1px solid var(--divider-color, rgba(0, 0, 0, 0.12));
    }
    .section-title {
      font-weight: 600;
      font-size: 0.95rem;
      color: var(--primary-text-color, #000);
      margin-bottom: 4px;
    }
    .help {
      font-size: 0.8rem;
      color: var(--secondary-text-color, #666);
      margin-top: -6px;
    }
    .color-row {
      display: flex;
      align-items: center;
      gap: 12px;
    }
    .color-row label {
      flex: 1;
      font-size: 0.95rem;
      color: var(--primary-text-color);
    }
    .color-row input[type='color'] {
      width: 56px;
      height: 32px;
      padding: 0;
      border: 1px solid var(--divider-color, rgba(0, 0, 0, 0.2));
      border-radius: 4px;
      cursor: pointer;
      background: transparent;
    }
    /* Native select styled to match HA's input look. We use this for
       the center-mode dropdown because ha-select's selected event
       has been fragile across HA frontend versions. */
    .native-select {
      display: flex;
      flex-direction: column;
      gap: 4px;
    }
    .native-select label {
      font-size: 0.85rem;
      color: var(--secondary-text-color, #666);
    }
    .native-select select {
      width: 100%;
      padding: 12px 8px;
      font-size: 1rem;
      color: var(--primary-text-color, #000);
      background: var(--card-background-color, #fff);
      border: 1px solid var(--divider-color, rgba(0, 0, 0, 0.2));
      border-radius: 4px;
      box-sizing: border-box;
    }
    /* Marker rows: each gets entity picker + label + color + remove. */
    .marker-row {
      border: 1px solid var(--divider-color, rgba(0, 0, 0, 0.12));
      border-radius: 6px;
      padding: 8px;
      display: flex;
      flex-direction: column;
      gap: 8px;
      position: relative;
    }
    .marker-row .row-head {
      display: flex;
      align-items: center;
      gap: 8px;
    }
    .marker-row .row-head .row-title {
      flex: 1;
      font-weight: 600;
      font-size: 0.9rem;
    }
    .marker-row button.remove {
      background: transparent;
      border: 1px solid var(--divider-color, rgba(0, 0, 0, 0.2));
      color: var(--primary-text-color, #000);
      border-radius: 4px;
      padding: 4px 10px;
      cursor: pointer;
    }
    .add-marker {
      align-self: flex-start;
      padding: 6px 14px;
      border: 1px solid var(--primary-color, #03a9f4);
      background: transparent;
      color: var(--primary-color, #03a9f4);
      border-radius: 4px;
      cursor: pointer;
      font-size: 0.9rem;
    }
    .breaking-note {
      font-size: 0.8rem;
      color: var(--warning-color, #f4a700);
      margin-top: -4px;
    }
    ha-selector {
      display: block;
      width: 100%;
    }
  `}fire(e,t){this.firePatch({[e]:t})}firePatch(e){if(!this._config)return;const t={...this._config};for(const[i,o]of Object.entries(e))void 0===o||""===o||null===o?delete t[i]:t[i]=o;this.dispatchEvent(new CustomEvent("config-changed",{detail:{config:t},bubbles:!0,composed:!0}))}renderSwitch(e,t,i,{onChange:o=t=>this.fire(e,t),helper:r}={}){return q`
      <ha-selector
        .hass=${this.hass}
        .selector=${{boolean:{}}}
        .label=${t}
        .value=${i}
        .helper=${r}
        .required=${!1}
        @value-changed=${e=>o(!0===e.detail?.value)}
      ></ha-selector>
    `}renderNumber(e,t,i,o,r){return q`
      <ha-selector
        .hass=${this.hass}
        .selector=${{number:{...r,mode:"box"}}}
        .label=${t}
        .value=${i}
        .placeholder=${o}
        .required=${!1}
        @value-changed=${t=>{const i=t.detail?.value;this.fire(e,"number"==typeof i&&Number.isFinite(i)?i:void 0)}}
      ></ha-selector>
    `}renderText(e,t,i){return q`
      <ha-selector
        .hass=${this.hass}
        .selector=${{text:{}}}
        .label=${e}
        .value=${t}
        .required=${!1}
        @value-changed=${e=>i(String(e.detail?.value??""))}
      ></ha-selector>
    `}hexToRgb(e){const t=/^#?([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$/i.exec(e);return t?{r:parseInt(t[1],16),g:parseInt(t[2],16),b:parseInt(t[3],16)}:null}applyAlpha(e,t){if(!t)return e;if(/^#[0-9a-f]{8}$/i.test(t)){return e+t.slice(7,9)}if(/^#[0-9a-f]{4}$/i.test(t)){const i=t.slice(4,5);return e+i+i}const i=/^\s*rgba\s*\(\s*\d+\s*,\s*\d+\s*,\s*\d+\s*,\s*([0-9.]+)\s*\)\s*$/i.exec(t);if(i){const t=i[1],o=this.hexToRgb(e);if(o)return`rgba(${o.r}, ${o.g}, ${o.b}, ${t})`}const o=/^\s*rgba\s*\(\s*\d+\s+\d+\s+\d+\s*\/\s*([0-9.]+)\s*\)\s*$/i.exec(t);if(o){const t=o[1],i=this.hexToRgb(e);if(i)return`rgba(${i.r} ${i.g} ${i.b} / ${t})`}return e}colorField(e,t){return i=>{const o=i.target.value,r=this._config?.[e]??t,s=this.applyAlpha(o,r);this.fire(e,s)}}setLocale(e){const t=e.trim();if(t){try{new Intl.DateTimeFormat(t)}catch{return}this.fire("locale",t)}else this.fire("locale",void 0)}patchMarkerColor(e,t,i){return o=>{const r=o.target.value;this.patchMarker(e,{[t]:this.applyAlpha(r,i)})}}static{this.CENTER_MODES=["sun","home","longitude","entity"]}static{this.MAIN_TIME_SOURCES=["home","device","entity"]}static{this.TAP_ACTIONS=["more-info","navigate","url","perform-action","assist","none"]}renderAction(e,t,i,o){return q`
      <ha-selector
        .hass=${this.hass}
        .selector=${{ui_action:{actions:Mt.TAP_ACTIONS,default_action:"none"}}}
        .label=${e}
        .value=${t}
        .context=${i?{entity_id:i}:void 0}
        .required=${!1}
        @value-changed=${e=>o(e.detail?.value??void 0)}
      ></ha-selector>
    `}updateMarkers(e){0===e.length?this.fire("markers",void 0):this.fire("markers",e)}addMarker(){const e=[...this._config?.markers??[]];e.push({entity:""}),this.updateMarkers(e)}removeMarker(e){const t=[...this._config?.markers??[]];t.splice(e,1),this.updateMarkers(t)}renderEntitySelector(e){return q`
      <ha-selector
        .hass=${this.hass}
        .selector=${{entity:{filter:[{domain:"zone"},{domain:"person"},{domain:"device_tracker"}]}}}
        .value=${e.value}
        .label=${e.label}
        @value-changed=${t=>e.onChange(t.detail?.value??"")}
      ></ha-selector>
    `}patchMarker(e,t){const i=[...this._config?.markers??[]];if(!i[e])return;const o={...i[e],...t};void 0!==t.label&&""===(t.label??"")&&delete o.label,void 0!==t.color&&""===(t.color??"")&&delete o.color,"tap_action"in t&&!t.tap_action&&delete o.tap_action,i[e]=o,this.updateMarkers(i)}render(){if(!this._config)return q``;if(!this._helpers)return q``;const e=this._config,t=e.center??"sun";return q`
      <div class="section">
        <div class="section-title">Map centering</div>
        <div class="native-select">
          <label for="geo-center-mode">Center on</label>
          <select
            id="geo-center-mode"
            .value=${t}
            @change=${e=>{const t=e.target.value;Mt.CENTER_MODES.includes(t)&&this.fire("center",t)}}
          >
            <option value="sun" ?selected=${"sun"===t}>
              Sun (subsolar point — drifts with daylight)
            </option>
            <option value="home" ?selected=${"home"===t}>
              Home (Home Assistant location)
            </option>
            <option value="longitude" ?selected=${"longitude"===t}>
              Specific longitude
            </option>
            <option value="entity" ?selected=${"entity"===t}>
              Follow an entity
            </option>
          </select>
        </div>

        ${"longitude"===t?this.renderNumber("centerLongitude","Longitude (-180 to 180)",e.centerLongitude,void 0,{min:-180,max:180,step:.1}):""}
        ${"entity"===t?q`
              ${this.renderEntitySelector({label:"Entity to follow",value:e.centerEntity??"",onChange:e=>this.fire("centerEntity",e)})}
              <div class="help">
                Filtered to zone / person / device_tracker entities.
                Entities without numeric <code>longitude</code> /
                <code>latitude</code> attributes fall back to
                Greenwich (0°) at runtime — deliberately distinct
                from sun centering so a broken entity is visible.
              </div>
            `:""}

        ${this.renderSwitch("showHomeMarker","Show home marker on map",e.showHomeMarker??!1)}
        ${e.showHomeMarker?q`
              ${this.renderSwitch("showHomeMarkerLabel","Show home name and current time under the marker",e.showHomeMarkerLabel??!1)}
              ${this.renderAction("Home marker tap action",e.home_tap_action,"zone.home",e=>this.fire("home_tap_action",e))}
            `:""}
      </div>

      <div class="section">
        <div class="section-title">Main clock</div>
        <div class="native-select">
          <label for="geo-main-time-source">Time source</label>
          <select
            id="geo-main-time-source"
            .value=${e.mainTimeSource??"home"}
            @change=${e=>{const t=e.target.value;Mt.MAIN_TIME_SOURCES.includes(t)&&this.fire("mainTimeSource",t)}}
          >
            <option
              value="home"
              ?selected=${"home"===(e.mainTimeSource??"home")}
            >
              Home (Home Assistant time zone) — default
            </option>
            <option value="device" ?selected=${"device"===e.mainTimeSource}>
              Device (this browser's time zone)
            </option>
            <option value="entity" ?selected=${"entity"===e.mainTimeSource}>
              Follow an entity
            </option>
          </select>
        </div>
        <div class="breaking-note">
          Default changed in v0.2.0 — pre-0.2.0 cards behaved like “Device”.
          Switch back if the wall-clock readout should keep matching the
          viewing device rather than your HA location.
        </div>
        ${"entity"===e.mainTimeSource?this.renderEntitySelector({label:"Time-source entity",value:e.mainTimeEntity??"",onChange:e=>this.fire("mainTimeEntity",e)}):""}
      </div>

      <div class="section">
        <div class="section-title">Display</div>
        ${this.renderSwitch("showClock","Show clock readout (local time + date)",e.showClock??!0)}
        ${e.showClock??!0?q`
              <div class="color-row">
                <label for="clock-color">Clock text color</label>
                <input
                  id="clock-color"
                  type="color"
                  .value=${this.colorAsHex(e.clockColor,"#ffffff")}
                  @change=${this.colorField("clockColor")}
                />
              </div>
              ${this.renderSwitch("clockBackdrop","Dark panel behind the clock and date (readable on bright ice)",e.clockBackdrop??!1)}
            `:""}
        ${this.renderSwitch("showUTC","Show UTC time",e.showUTC??!0)}
        ${this.renderSwitch("showTimezoneBand","Show hour-of-day band",e.showTimezoneBand??!0)}
        ${this.renderSwitch("showTimezoneBoundaries","Show time-zone hover layer (IANA zones)",e.showTimezoneBoundaries??!0)}
        ${this.renderSwitch("showTimezoneRegions","Show 15° offset bands",e.showTimezoneRegions??e.showTimezoneBoundaries??!0)}
        ${this.renderSwitch("showTimezonePopup","Show hover popup (live time at the pointed-to zone)",e.showTimezonePopup??!0,{onChange:t=>this.firePatch(function(e,t){const i={showTimezonePopup:t};return t&&!(e.showTimezoneBoundaries??!0)&&(i.showTimezoneBoundaries=!0,null==e.showTimezoneRegions&&(i.showTimezoneRegions=!1)),i}(e,t)),helper:(e.showTimezonePopup??!0)&&!(e.showTimezoneBoundaries??!0)?"Zone popups need the hover layer above. Marker popups work without it.":void 0})}
        ${this.renderSwitch("showSunMarker","Show the Sun where it is overhead",e.showSunMarker??!1)}
        ${this.renderSwitch("showMoonMarker","Show the Moon where it is overhead, with its phase",e.showMoonMarker??!1)}
        <div class="native-select">
          <label for="geo-time-format">Time format</label>
          <select
            id="geo-time-format"
            .value=${String(e.timeFormat??"auto")}
            @change=${e=>{const t=e.target.value;this.fire("timeFormat","12"===t||"24"===t?t:void 0)}}
          >
            <option
              value="auto"
              ?selected=${"auto"===String(e.timeFormat??"auto")}
            >
              Auto — your profile's time format, else the locale
            </option>
            <option value="12" ?selected=${"12"===String(e.timeFormat)}>
              12-hour (AM/PM)
            </option>
            <option value="24" ?selected=${"24"===String(e.timeFormat)}>
              24-hour (hour band 0–23)
            </option>
          </select>
        </div>
        <div class="help">
          Auto uses the time format in your Home Assistant profile when it
          is set to 12 or 24 hours. Otherwise the locale below decides.
        </div>
        ${this.renderText("Locale (BCP-47, e.g. fr-FR)",e.locale??"",e=>this.setLocale(e))}
        <div class="help">
          Governs clock, marker times, and popup zone names. Empty =
          follow the viewer's browser language. Invalid tags are ignored.
        </div>
      </div>

      <div class="section">
        <div class="section-title">Update rate</div>
        ${this.renderNumber("updateInterval","Clock tick (seconds, 1–600)",e.updateInterval,1,{min:1,max:600,step:1})}
        <div class="help">
          The map itself auto-throttles separately — it only re-renders
          when the subsolar point has shifted enough to be visible at 4K.
        </div>
      </div>

      <ha-expansion-panel
        outlined
        header="Location markers"
        secondary="Pin extra entities on the map with their current local time"
      >
        <div class="section panel-body">
          <div class="native-select">
            <label for="geo-marker-label-mode">Label visibility</label>
            <select
              id="geo-marker-label-mode"
              .value=${e.markerLabelMode??"auto"}
              @change=${e=>{const t=e.target.value;this.fire("markerLabelMode","hover"===t||"always"===t||"compact"===t?t:"auto")}}
            >
              <option
                value="auto"
                ?selected=${"auto"===(e.markerLabelMode??"auto")}
              >
                Auto — full labels, compact when the card is narrow
              </option>
              <option
                value="always"
                ?selected=${"always"===e.markerLabelMode}
              >
                Always visible — name + time under each marker
              </option>
              <option
                value="compact"
                ?selected=${"compact"===e.markerLabelMode}
              >
                Compact — small time only; tap for full info
              </option>
              <option value="hover" ?selected=${"hover"===e.markerLabelMode}>
                Hover / tap only — popup like the time-zone overlay
              </option>
            </select>
          </div>
          ${this.renderSwitch("markerShowDay","Show weekday after the time (e.g. 12:22 PM Friday)",e.markerShowDay??!0)}
          <div class="color-row">
            <label for="marker-color">Default marker color</label>
            <input
              id="marker-color"
              type="color"
              .value=${this.colorAsHex(e.markerColor,"#3da9fc")}
              @change=${this.colorField("markerColor")}
            />
          </div>
          <!-- Day/night marker colors: setting either turns on
               day/night mode for ALL markers (each dot recolors as
               the terminator crosses it). Leave both blank for the
               single default-color behavior above. -->
          <div class="color-row">
            <label for="marker-day-color">Day color (optional)</label>
            <input
              id="marker-day-color"
              type="color"
              .value=${this.colorAsHex(e.markerDayColor,"#ff9933")}
              @change=${this.colorField("markerDayColor")}
            />
          </div>
          <div class="color-row">
            <label for="marker-night-color">Night color (optional)</label>
            <input
              id="marker-night-color"
              type="color"
              .value=${this.colorAsHex(e.markerNightColor,"#3da9fc")}
              @change=${this.colorField("markerNightColor")}
            />
          </div>

          ${(e.markers??[]).map((t,i)=>q`
              <div class="marker-row">
                <div class="row-head">
                  <span class="row-title">Marker ${i+1}</span>
                  <button
                    class="remove"
                    type="button"
                    @click=${()=>this.removeMarker(i)}
                  >
                    Remove
                  </button>
                </div>
                ${this.renderEntitySelector({label:"Entity",value:t.entity??"",onChange:e=>this.patchMarker(i,{entity:e})})}
                ${this.renderText("Label (optional — defaults to entity friendly_name)",t.label??"",e=>this.patchMarker(i,{label:e}))}
                ${this.renderAction("Tap action",t.tap_action,t.entity||void 0,e=>this.patchMarker(i,{tap_action:e}))}
                <div class="color-row">
                  <label for="marker-color-${i}">Marker color (optional)</label>
                  <input
                    id="marker-color-${i}"
                    type="color"
                    .value=${this.colorAsHex(t.color,this.colorAsHex(e.markerColor,"#3da9fc"))}
                    @change=${this.patchMarkerColor(i,"color",t.color)}
                  />
                </div>
                <div class="color-row">
                  <label for="marker-day-${i}">Day color (optional)</label>
                  <input
                    id="marker-day-${i}"
                    type="color"
                    .value=${this.colorAsHex(t.dayColor,this.colorAsHex(e.markerDayColor,"#ff9933"))}
                    @change=${this.patchMarkerColor(i,"dayColor",t.dayColor)}
                  />
                </div>
                <div class="color-row">
                  <label for="marker-night-${i}">Night color (optional)</label>
                  <input
                    id="marker-night-${i}"
                    type="color"
                    .value=${this.colorAsHex(t.nightColor,this.colorAsHex(e.markerNightColor,"#3da9fc"))}
                    @change=${this.patchMarkerColor(i,"nightColor",t.nightColor)}
                  />
                </div>
              </div>
            `)}
          <button
            class="add-marker"
            type="button"
            @click=${()=>this.addMarker()}
          >
            + Add marker
          </button>
        </div>
      </ha-expansion-panel>

      <ha-expansion-panel
        outlined
        header="Advanced visual settings"
        secondary="Day brightness, night contrast, twilight glow, line color"
      >
        <div class="section panel-body">
          ${this.renderNumber("dayBrightness","Day brightness (0–5)",e.dayBrightness,1.15,{min:0,max:5,step:.05})}
          ${this.renderNumber("nightContrast","Night contrast (0–5)",e.nightContrast,1,{min:0,max:5,step:.05})}
          ${this.renderNumber("twilightDegrees","Twilight band (1–18 sun-elevation degrees)",e.twilightDegrees,8,{min:1,max:18,step:1})}
          <div class="color-row">
            <label for="twilight-color">Twilight color</label>
            <input
              id="twilight-color"
              type="color"
              .value=${this.colorAsHex(e.twilightColor,"#463701")}
              @change=${this.colorField("twilightColor")}
            />
          </div>
          ${this.renderNumber("twilightOpacity","Twilight opacity (0–1)",e.twilightOpacity,.26,{min:0,max:1,step:.02})}
          <div class="color-row">
            <label for="tz-line-color">Time-zone line color</label>
            <input
              id="tz-line-color"
              type="color"
              .value=${this.tzLineColorAsHex(e.timezoneLineColor)}
              @change=${this.colorField("timezoneLineColor","rgba(255, 255, 255, 0.18)")}
            />
          </div>
          <div class="help">
            For finer alpha control of the line color, set <code>timezoneLineColor</code>
            directly in YAML using an <code>rgba(…)</code> value.
          </div>
        </div>
      </ha-expansion-panel>
    `}tzLineColorAsHex(e){return this.colorAsHex(e,"#ffffff")}colorAsHex(e,t){return e&&/^#[0-9a-f]{6,8}$/i.test(e)?e.slice(0,7):t}};e([me({attribute:!1})],Ct.prototype,"hass",void 0),e([fe()],Ct.prototype,"_config",void 0),e([fe()],Ct.prototype,"_helpers",void 0),Ct=Mt=e([de("geo-clock-card-editor")],Ct);var Tt=Object.freeze({__proto__:null,get GeoClockCardEditor(){return Ct}});export{$t as GeoClockCard,vt as bestWindows,pt as localMinutesOfDay,ft as scoreInstant,gt as scoreRange,dt as zoneOffsetMinutes};
//# sourceMappingURL=geo-clock-card.js.map
