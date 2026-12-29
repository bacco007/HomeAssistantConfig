/**
* @license
* Copyright 2019 Google LLC
* SPDX-License-Identifier: BSD-3-Clause
*/
const e=globalThis,t=e.ShadowRoot&&(e.ShadyCSS===void 0||e.ShadyCSS.nativeShadow)&&`adoptedStyleSheets`in Document.prototype&&`replace`in CSSStyleSheet.prototype,n=Symbol(),r=/* @__PURE__ */ new WeakMap;var i=class{constructor(e,t,r){if(this._$cssResult$=!0,r!==n)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=e,this.t=t}get styleSheet(){let e=this.o,n=this.t;if(t&&e===void 0){let t=n!==void 0&&n.length===1;t&&(e=r.get(n)),e===void 0&&((this.o=e=new CSSStyleSheet).replaceSync(this.cssText),t&&r.set(n,e))}return e}toString(){return this.cssText}};const a=e=>new i(typeof e==`string`?e:e+``,void 0,n),o=(e,...t)=>new i(e.length===1?e[0]:t.reduce((t,n,r)=>t+(e=>{if(!0===e._$cssResult$)return e.cssText;if(typeof e==`number`)return e;throw Error(`Value passed to 'css' function must be a 'css' function result: `+e+`. Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.`)})(n)+e[r+1],e[0]),e,n),s=(n,r)=>{if(t)n.adoptedStyleSheets=r.map(e=>e instanceof CSSStyleSheet?e:e.styleSheet);else for(let t of r){let r=document.createElement(`style`),i=e.litNonce;i!==void 0&&r.setAttribute(`nonce`,i),r.textContent=t.cssText,n.appendChild(r)}},c=t?e=>e:e=>e instanceof CSSStyleSheet?(e=>{let t=``;for(let n of e.cssRules)t+=n.cssText;return a(t)})(e):e;var l,u;
/**
* @license
* Copyright 2017 Google LLC
* SPDX-License-Identifier: BSD-3-Clause
*/const{is:d,defineProperty:f,getOwnPropertyDescriptor:p,getOwnPropertyNames:m,getOwnPropertySymbols:h,getPrototypeOf:g}=Object,_=globalThis,v=_.trustedTypes,ee=v?v.emptyScript:``,y=_.reactiveElementPolyfillSupport,b=(e,t)=>e,x={toAttribute(e,t){switch(t){case Boolean:e=e?ee:null;break;case Object:case Array:e=e==null?e:JSON.stringify(e)}return e},fromAttribute(e,t){let n=e;switch(t){case Boolean:n=e!==null;break;case Number:n=e===null?null:Number(e);break;case Object:case Array:try{n=JSON.parse(e)}catch{n=null}}return n}},te=(e,t)=>!d(e,t),S={attribute:!0,type:String,converter:x,reflect:!1,useDefault:!1,hasChanged:te};(l=Symbol).metadata!=null||(l.metadata=Symbol(`metadata`)),_.litPropertyMetadata!=null||(_.litPropertyMetadata=/* @__PURE__ */ new WeakMap);var C=class extends HTMLElement{static addInitializer(e){var t;this._$Ei(),((t=this.l)==null?this.l=[]:t).push(e)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(e,t=S){if(t.state&&(t.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(e)&&((t=Object.create(t)).wrapped=!0),this.elementProperties.set(e,t),!t.noAccessor){let n=Symbol(),r=this.getPropertyDescriptor(e,n,t);r!==void 0&&f(this.prototype,e,r)}}static getPropertyDescriptor(e,t,n){var r;let{get:i,set:a}=(r=p(this.prototype,e))==null?{get(){return this[t]},set(e){this[t]=e}}:r;return{get:i,set(t){let r=i==null?void 0:i.call(this);a==null||a.call(this,t),this.requestUpdate(e,r,n)},configurable:!0,enumerable:!0}}static getPropertyOptions(e){var t;return(t=this.elementProperties.get(e))==null?S:t}static _$Ei(){if(this.hasOwnProperty(b(`elementProperties`)))return;let e=g(this);e.finalize(),e.l!==void 0&&(this.l=[...e.l]),this.elementProperties=new Map(e.elementProperties)}static finalize(){if(this.hasOwnProperty(b(`finalized`)))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(b(`properties`))){let e=this.properties,t=[...m(e),...h(e)];for(let n of t)this.createProperty(n,e[n])}let e=this[Symbol.metadata];if(e!==null){let t=litPropertyMetadata.get(e);if(t!==void 0)for(let[e,n]of t)this.elementProperties.set(e,n)}this._$Eh=/* @__PURE__ */ new Map;for(let[e,t]of this.elementProperties){let n=this._$Eu(e,t);n!==void 0&&this._$Eh.set(n,e)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(e){let t=[];if(Array.isArray(e)){let n=new Set(e.flat(1/0).reverse());for(let e of n)t.unshift(c(e))}else e!==void 0&&t.push(c(e));return t}static _$Eu(e,t){let n=t.attribute;return!1===n?void 0:typeof n==`string`?n:typeof e==`string`?e.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){var e;this._$ES=new Promise(e=>this.enableUpdating=e),this._$AL=/* @__PURE__ */ new Map,this._$E_(),this.requestUpdate(),(e=this.constructor.l)==null||e.forEach(e=>e(this))}addController(e){var t,n;((t=this._$EO)==null?this._$EO=/* @__PURE__ */ new Set:t).add(e),this.renderRoot!==void 0&&this.isConnected&&((n=e.hostConnected)==null||n.call(e))}removeController(e){var t;(t=this._$EO)==null||t.delete(e)}_$E_(){let e=/* @__PURE__ */ new Map,t=this.constructor.elementProperties;for(let n of t.keys())this.hasOwnProperty(n)&&(e.set(n,this[n]),delete this[n]);e.size>0&&(this._$Ep=e)}createRenderRoot(){var e;let t=(e=this.shadowRoot)==null?this.attachShadow(this.constructor.shadowRootOptions):e;return s(t,this.constructor.elementStyles),t}connectedCallback(){var e;this.renderRoot!=null||(this.renderRoot=this.createRenderRoot()),this.enableUpdating(!0),(e=this._$EO)==null||e.forEach(e=>{var t;return(t=e.hostConnected)==null?void 0:t.call(e)})}enableUpdating(e){}disconnectedCallback(){var e;(e=this._$EO)==null||e.forEach(e=>{var t;return(t=e.hostDisconnected)==null?void 0:t.call(e)})}attributeChangedCallback(e,t,n){this._$AK(e,n)}_$ET(e,t){let n=this.constructor.elementProperties.get(e),r=this.constructor._$Eu(e,n);if(r!==void 0&&!0===n.reflect){var i;let a=(((i=n.converter)==null?void 0:i.toAttribute)===void 0?x:n.converter).toAttribute(t,n.type);this._$Em=e,a==null?this.removeAttribute(r):this.setAttribute(r,a),this._$Em=null}}_$AK(e,t){let n=this.constructor,r=n._$Eh.get(e);if(r!==void 0&&this._$Em!==r){var i,a,o;let e=n.getPropertyOptions(r),s=typeof e.converter==`function`?{fromAttribute:e.converter}:((i=e.converter)==null?void 0:i.fromAttribute)===void 0?x:e.converter;this._$Em=r;let c=s.fromAttribute(t,e.type);this[r]=(a=c==null?(o=this._$Ej)==null?void 0:o.get(r):c)==null?c:a,this._$Em=null}}requestUpdate(e,t,n,r=!1,i){if(e!==void 0){var a,o;let s=this.constructor;if(!1===r&&(i=this[e]),n!=null||(n=s.getPropertyOptions(e)),!(((a=n.hasChanged)==null?te:a)(i,t)||n.useDefault&&n.reflect&&i===((o=this._$Ej)==null?void 0:o.get(e))&&!this.hasAttribute(s._$Eu(e,n))))return;this.C(e,t,n)}!1===this.isUpdatePending&&(this._$ES=this._$EP())}C(e,t,{useDefault:n,reflect:r,wrapped:i},a){var o,s,c;n&&!((o=this._$Ej)==null?this._$Ej=/* @__PURE__ */ new Map:o).has(e)&&(this._$Ej.set(e,(s=a==null?t:a)==null?this[e]:s),!0!==i||a!==void 0)||(this._$AL.has(e)||(this.hasUpdated||n||(t=void 0),this._$AL.set(e,t)),!0===r&&this._$Em!==e&&((c=this._$Eq)==null?this._$Eq=/* @__PURE__ */ new Set:c).add(e))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(e){Promise.reject(e)}let e=this.scheduleUpdate();return e!=null&&await e,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot!=null||(this.renderRoot=this.createRenderRoot()),this._$Ep){for(let[e,t]of this._$Ep)this[e]=t;this._$Ep=void 0}let e=this.constructor.elementProperties;if(e.size>0)for(let[t,n]of e){let{wrapped:e}=n,r=this[t];!0!==e||this._$AL.has(t)||r===void 0||this.C(t,void 0,n,r)}}let e=!1,t=this._$AL;try{var n;e=this.shouldUpdate(t),e?(this.willUpdate(t),(n=this._$EO)==null||n.forEach(e=>{var t;return(t=e.hostUpdate)==null?void 0:t.call(e)}),this.update(t)):this._$EM()}catch(t){throw e=!1,this._$EM(),t}e&&this._$AE(t)}willUpdate(e){}_$AE(e){var t;(t=this._$EO)==null||t.forEach(e=>{var t;return(t=e.hostUpdated)==null?void 0:t.call(e)}),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(e)),this.updated(e)}_$EM(){this._$AL=/* @__PURE__ */ new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(e){return!0}update(e){this._$Eq&&(this._$Eq=this._$Eq.forEach(e=>this._$ET(e,this[e]))),this._$EM()}updated(e){}firstUpdated(e){}};C.elementStyles=[],C.shadowRootOptions={mode:`open`},C[b(`elementProperties`)]=/* @__PURE__ */ new Map,C[b(`finalized`)]=/* @__PURE__ */ new Map,y==null||y({ReactiveElement:C}),((u=_.reactiveElementVersions)==null?_.reactiveElementVersions=[]:u).push(`2.1.2`);var ne;
/**
* @license
* Copyright 2017 Google LLC
* SPDX-License-Identifier: BSD-3-Clause
*/
const re=globalThis,ie=e=>e,w=re.trustedTypes,T=w?w.createPolicy(`lit-html`,{createHTML:e=>e}):void 0,ae=`$lit$`,oe=`lit$${Math.random().toFixed(9).slice(2)}$`,se=`?`+oe,ce=`<${se}>`,E=document,le=()=>E.createComment(``),ue=e=>e===null||typeof e!=`object`&&typeof e!=`function`,de=Array.isArray,fe=e=>de(e)||typeof(e==null?void 0:e[Symbol.iterator])==`function`,pe=`[ 	
\f\r]`,me=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,he=/-->/g,ge=/>/g,_e=RegExp(`>|${pe}(?:([^\\s"'>=/]+)(${pe}*=${pe}*(?:[^ \t\n\f\r"'\`<>=]|("|')|))|$)`,`g`),D=/'/g,ve=/"/g,ye=/^(?:script|style|textarea|title)$/i,be=e=>(t,...n)=>({_$litType$:e,strings:t,values:n}),O=be(1),xe=be(2),Se=Symbol.for(`lit-noChange`),k=Symbol.for(`lit-nothing`),Ce=/* @__PURE__ */ new WeakMap,we=E.createTreeWalker(E,129);function A(e,t){if(!de(e)||!e.hasOwnProperty(`raw`))throw Error(`invalid template strings array`);return T===void 0?t:T.createHTML(t)}const Te=(e,t)=>{let n=e.length-1,r=[],i,a=t===2?`<svg>`:t===3?`<math>`:``,o=me;for(let t=0;t<n;t++){var s;let n=e[t],c,l,u=-1,d=0;for(;d<n.length&&(o.lastIndex=d,l=o.exec(n),l!==null);)d=o.lastIndex,o===me?l[1]===`!--`?o=he:l[1]===void 0?l[2]===void 0?l[3]!==void 0&&(o=_e):(ye.test(l[2])&&(i=RegExp(`</`+l[2],`g`)),o=_e):o=ge:o===_e?l[0]===`>`?(o=(s=i)==null?me:s,u=-1):l[1]===void 0?u=-2:(u=o.lastIndex-l[2].length,c=l[1],o=l[3]===void 0?_e:l[3]===`"`?ve:D):o===ve||o===D?o=_e:o===he||o===ge?o=me:(o=_e,i=void 0);let f=o===_e&&e[t+1].startsWith(`/>`)?` `:``;a+=o===me?n+ce:u>=0?(r.push(c),n.slice(0,u)+ae+n.slice(u)+oe+f):n+oe+(u===-2?t:f)}return[A(e,a+(e[n]||`<?>`)+(t===2?`</svg>`:t===3?`</math>`:``)),r]};var j=class e{constructor({strings:t,_$litType$:n},r){let i;this.parts=[];let a=0,o=0,s=t.length-1,c=this.parts,[l,u]=Te(t,n);if(this.el=e.createElement(l,r),we.currentNode=this.el.content,n===2||n===3){let e=this.el.content.firstChild;e.replaceWith(...e.childNodes)}for(;(i=we.nextNode())!==null&&c.length<s;){if(i.nodeType===1){if(i.hasAttributes())for(let e of i.getAttributeNames())if(e.endsWith(ae)){let t=u[o++],n=i.getAttribute(e).split(oe),r=/([.?@])?(.*)/.exec(t);c.push({type:1,index:a,name:r[2],strings:n,ctor:r[1]===`.`?Ae:r[1]===`?`?je:r[1]===`@`?Me:ke}),i.removeAttribute(e)}else e.startsWith(oe)&&(c.push({type:6,index:a}),i.removeAttribute(e));if(ye.test(i.tagName)){let e=i.textContent.split(oe),t=e.length-1;if(t>0){i.textContent=w?w.emptyScript:``;for(let n=0;n<t;n++)i.append(e[n],le()),we.nextNode(),c.push({type:2,index:++a});i.append(e[t],le())}}}else if(i.nodeType===8){if(i.data===se)c.push({type:2,index:a});else{let e=-1;for(;(e=i.data.indexOf(oe,e+1))!==-1;)c.push({type:7,index:a}),e+=oe.length-1}}a++}}static createElement(e,t){let n=E.createElement(`template`);return n.innerHTML=e,n}};function Ee(e,t,n=e,r){var i,a,o;if(t===Se)return t;let s=r===void 0?n._$Cl:(i=n._$Co)==null?void 0:i[r],c=ue(t)?void 0:t._$litDirective$;return(s==null?void 0:s.constructor)!==c&&(s==null||(a=s._$AO)==null||a.call(s,!1),c===void 0?s=void 0:(s=new c(e),s._$AT(e,n,r)),r===void 0?n._$Cl=s:((o=n._$Co)==null?n._$Co=[]:o)[r]=s),s!==void 0&&(t=Ee(e,s._$AS(e,t.values),s,r)),t}var De=class{constructor(e,t){this._$AV=[],this._$AN=void 0,this._$AD=e,this._$AM=t}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(e){var t;let{el:{content:n},parts:r}=this._$AD,i=((t=e==null?void 0:e.creationScope)==null?E:t).importNode(n,!0);we.currentNode=i;let a=we.nextNode(),o=0,s=0,c=r[0];for(;c!==void 0;){if(o===c.index){let t;c.type===2?t=new Oe(a,a.nextSibling,this,e):c.type===1?t=new c.ctor(a,c.name,c.strings,this,e):c.type===6&&(t=new Ne(a,this,e)),this._$AV.push(t),c=r[++s]}o!==(c==null?void 0:c.index)&&(a=we.nextNode(),o++)}return we.currentNode=E,i}p(e){let t=0;for(let n of this._$AV)n!==void 0&&(n.strings===void 0?n._$AI(e[t]):(n._$AI(e,n,t),t+=n.strings.length-2)),t++}},Oe=class e{get _$AU(){var e,t;return(e=(t=this._$AM)==null?void 0:t._$AU)==null?this._$Cv:e}constructor(e,t,n,r){var i;this.type=2,this._$AH=k,this._$AN=void 0,this._$AA=e,this._$AB=t,this._$AM=n,this.options=r,this._$Cv=(i=r==null?void 0:r.isConnected)==null||i}get parentNode(){let e=this._$AA.parentNode,t=this._$AM;return t!==void 0&&(e==null?void 0:e.nodeType)===11&&(e=t.parentNode),e}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(e,t=this){e=Ee(this,e,t),ue(e)?e===k||e==null||e===``?(this._$AH!==k&&this._$AR(),this._$AH=k):e!==this._$AH&&e!==Se&&this._(e):e._$litType$===void 0?e.nodeType===void 0?fe(e)?this.k(e):this._(e):this.T(e):this.$(e)}O(e){return this._$AA.parentNode.insertBefore(e,this._$AB)}T(e){this._$AH!==e&&(this._$AR(),this._$AH=this.O(e))}_(e){this._$AH!==k&&ue(this._$AH)?this._$AA.nextSibling.data=e:this.T(E.createTextNode(e)),this._$AH=e}$(e){var t;let{values:n,_$litType$:r}=e,i=typeof r==`number`?this._$AC(e):(r.el===void 0&&(r.el=j.createElement(A(r.h,r.h[0]),this.options)),r);if(((t=this._$AH)==null?void 0:t._$AD)===i)this._$AH.p(n);else{let e=new De(i,this),t=e.u(this.options);e.p(n),this.T(t),this._$AH=e}}_$AC(e){let t=Ce.get(e.strings);return t===void 0&&Ce.set(e.strings,t=new j(e)),t}k(t){de(this._$AH)||(this._$AH=[],this._$AR());let n=this._$AH,r,i=0;for(let a of t)i===n.length?n.push(r=new e(this.O(le()),this.O(le()),this,this.options)):r=n[i],r._$AI(a),i++;i<n.length&&(this._$AR(r&&r._$AB.nextSibling,i),n.length=i)}_$AR(e=this._$AA.nextSibling,t){var n;for((n=this._$AP)==null||n.call(this,!1,!0,t);e!==this._$AB;){let t=ie(e).nextSibling;ie(e).remove(),e=t}}setConnected(e){var t;this._$AM===void 0&&(this._$Cv=e,(t=this._$AP)==null||t.call(this,e))}},ke=class{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(e,t,n,r,i){this.type=1,this._$AH=k,this._$AN=void 0,this.element=e,this.name=t,this._$AM=r,this.options=i,n.length>2||n[0]!==``||n[1]!==``?(this._$AH=Array(n.length-1).fill(/* @__PURE__ */ new String),this.strings=n):this._$AH=k}_$AI(e,t=this,n,r){let i=this.strings,a=!1;if(i===void 0)e=Ee(this,e,t,0),a=!ue(e)||e!==this._$AH&&e!==Se,a&&(this._$AH=e);else{var o;let r=e,s,c;for(e=i[0],s=0;s<i.length-1;s++)c=Ee(this,r[n+s],t,s),c===Se&&(c=this._$AH[s]),a||(a=!ue(c)||c!==this._$AH[s]),c===k?e=k:e!==k&&(e+=((o=c)==null?``:o)+i[s+1]),this._$AH[s]=c}a&&!r&&this.j(e)}j(e){e===k?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,e==null?``:e)}},Ae=class extends ke{constructor(){super(...arguments),this.type=3}j(e){this.element[this.name]=e===k?void 0:e}},je=class extends ke{constructor(){super(...arguments),this.type=4}j(e){this.element.toggleAttribute(this.name,!!e&&e!==k)}},Me=class extends ke{constructor(e,t,n,r,i){super(e,t,n,r,i),this.type=5}_$AI(e,t=this){var n;if((e=(n=Ee(this,e,t,0))==null?k:n)===Se)return;let r=this._$AH,i=e===k&&r!==k||e.capture!==r.capture||e.once!==r.once||e.passive!==r.passive,a=e!==k&&(r===k||i);i&&this.element.removeEventListener(this.name,this,r),a&&this.element.addEventListener(this.name,this,e),this._$AH=e}handleEvent(e){var t,n;typeof this._$AH==`function`?this._$AH.call((t=(n=this.options)==null?void 0:n.host)==null?this.element:t,e):this._$AH.handleEvent(e)}},Ne=class{constructor(e,t,n){this.element=e,this.type=6,this._$AN=void 0,this._$AM=t,this.options=n}get _$AU(){return this._$AM._$AU}_$AI(e){Ee(this,e)}};const Pe=re.litHtmlPolyfillSupport;Pe==null||Pe(j,Oe),((ne=re.litHtmlVersions)==null?re.litHtmlVersions=[]:ne).push(`3.3.2`);const Fe=(e,t,n)=>{var r;let i=(r=n==null?void 0:n.renderBefore)==null?t:r,a=i._$litPart$;if(a===void 0){var o;let e=(o=n==null?void 0:n.renderBefore)==null?null:o;i._$litPart$=a=new Oe(t.insertBefore(le(),e),e,void 0,n==null?{}:n)}return a._$AI(e),a};var Ie,Le;
/**
* @license
* Copyright 2017 Google LLC
* SPDX-License-Identifier: BSD-3-Clause
*/const Re=globalThis;var ze=class extends C{constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){var e;let t=super.createRenderRoot();return(e=this.renderOptions).renderBefore!=null||(e.renderBefore=t.firstChild),t}update(e){let t=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(e),this._$Do=Fe(t,this.renderRoot,this.renderOptions)}connectedCallback(){var e;super.connectedCallback(),(e=this._$Do)==null||e.setConnected(!0)}disconnectedCallback(){var e;super.disconnectedCallback(),(e=this._$Do)==null||e.setConnected(!1)}render(){return Se}};ze._$litElement$=!0,ze.finalized=!0,(Ie=Re.litElementHydrateSupport)==null||Ie.call(Re,{LitElement:ze});const Be=Re.litElementPolyfillSupport;Be==null||Be({LitElement:ze}),((Le=Re.litElementVersions)==null?Re.litElementVersions=[]:Le).push(`4.2.2`);
/**
* @license
* Copyright 2017 Google LLC
* SPDX-License-Identifier: BSD-3-Clause
*/
const Ve=e=>(t,n)=>{n===void 0?customElements.define(e,t):n.addInitializer(()=>{customElements.define(e,t)})},He={attribute:!0,type:String,converter:x,reflect:!1,hasChanged:te},Ue=(e=He,t,n)=>{
/**
* @license
* Copyright 2017 Google LLC
* SPDX-License-Identifier: BSD-3-Clause
*/
let{kind:r,metadata:i}=n,a=globalThis.litPropertyMetadata.get(i);if(a===void 0&&globalThis.litPropertyMetadata.set(i,a=/* @__PURE__ */ new Map),r===`setter`&&((e=Object.create(e)).wrapped=!0),a.set(n.name,e),r===`accessor`){let{name:r}=n;return{set(n){let i=t.get.call(this);t.set.call(this,n),this.requestUpdate(r,i,e,!0,n)},init(t){return t!==void 0&&this.C(r,void 0,e,t),t}}}if(r===`setter`){let{name:r}=n;return function(n){let i=this[r];t.call(this,n),this.requestUpdate(r,i,e,!0,n)}}throw Error(`Unsupported decorator location: `+r)};function We(e){return(t,n)=>typeof n==`object`?Ue(e,t,n):((e,t,n)=>{let r=t.hasOwnProperty(n);return t.constructor.createProperty(n,e),r?Object.getOwnPropertyDescriptor(t,n):void 0})(e,t,n)}
/**
* @license
* Copyright 2017 Google LLC
* SPDX-License-Identifier: BSD-3-Clause
*/function M(e){return We({...e,state:!0,attribute:!1})}
/**
* @license
* Copyright 2017 Google LLC
* SPDX-License-Identifier: BSD-3-Clause
*/
const Ge={ATTRIBUTE:1,CHILD:2,PROPERTY:3,BOOLEAN_ATTRIBUTE:4,EVENT:5,ELEMENT:6},Ke=e=>(...t)=>({_$litDirective$:e,values:t});var qe=class{constructor(e){}get _$AU(){return this._$AM._$AU}_$AT(e,t,n){this._$Ct=e,this._$AM=t,this._$Ci=n}_$AS(e,t){return this.update(e,t)}update(e,t){return this.render(...t)}},Je=class extends qe{constructor(e){
/**
* @license
* Copyright 2017 Google LLC
* SPDX-License-Identifier: BSD-3-Clause
*/
if(super(e),this.it=k,e.type!==Ge.CHILD)throw Error(this.constructor.directiveName+`() can only be used in child bindings`)}render(e){if(e===k||e==null)return this._t=void 0,this.it=e;if(e===Se)return e;if(typeof e!=`string`)throw Error(this.constructor.directiveName+`() called with a non-string value`);if(e===this.it)return this._t;this.it=e;let t=[e];return t.raw=t,this._t={_$litType$:this.constructor.resultType,strings:t,values:[]}}};Je.directiveName=`unsafeHTML`,Je.resultType=1;const Ye=Ke(Je),Xe={"6h":6,"12h":12,"24h":24,"72h":72},Ze={preparation:`striped`,active:`shimmer`,ongoing:`pulse`},Qe={preparation:`dashed`,active:`solid`,ongoing:`solid`};
/*! @license DOMPurify 3.5.0 | (c) Cure53 and other contributors | Released under the Apache license 2.0 and Mozilla Public License 2.0 | github.com/cure53/DOMPurify/blob/3.5.0/LICENSE */
function $e(e,t){this.v=e,this.k=t}function et(e,t){(t==null||t>e.length)&&(t=e.length);for(var n=0,r=Array(t);n<t;n++)r[n]=e[n];return r}function tt(e){if(Array.isArray(e))return e}function nt(e,t){var n=e==null?null:typeof Symbol<`u`&&e[Symbol.iterator]||e[`@@iterator`];if(n!=null){var r,i,a,o,s=[],c=!0,l=!1;try{if(a=(n=n.call(e)).next,t===0){if(Object(n)!==n)return;c=!1}else for(;!(c=(r=a.call(n)).done)&&(s.push(r.value),s.length!==t);c=!0);}catch(e){l=!0,i=e}finally{try{if(!c&&n.return!=null&&(o=n.return(),Object(o)!==o))return}finally{if(l)throw i}}return s}}function rt(){throw TypeError(`Invalid attempt to destructure non-iterable instance.
In order to be iterable, non-array objects must have a [Symbol.iterator]() method.`)}
/*! regenerator-runtime -- Copyright (c) 2014-present, Facebook, Inc. -- license (MIT): https://github.com/babel/babel/blob/main/packages/babel-helpers/LICENSE */
function it(e,t){return tt(e)||nt(e,t)||at(e,t)||rt()}function at(e,t){if(e){if(typeof e==`string`)return et(e,t);var n={}.toString.call(e).slice(8,-1);return n===`Object`&&e.constructor&&(n=e.constructor.name),n===`Map`||n===`Set`?Array.from(e):n===`Arguments`||/^(?:Ui|I)nt(?:8|16|32)(?:Clamped)?Array$/.test(n)?et(e,t):void 0}}function N(e){var t,n;function r(t,n){try{var a=e[t](n),o=a.value,s=o instanceof $e;Promise.resolve(s?o.v:o).then(function(n){if(s){var c=t===`return`&&o.k?t:`next`;if(!o.k||n.done)return r(c,n);n=e[c](n).value}i(!!a.done,n)},function(e){r(`throw`,e)})}catch(e){i(2,e)}}function i(e,i){e===2?t.reject(i):t.resolve({value:i,done:e}),(t=t.next)?r(t.key,t.arg):n=null}this._invoke=function(e,i){return new Promise(function(a,o){var s={key:e,arg:i,resolve:a,reject:o,next:null};n?n=n.next=s:(t=n=s,r(e,i))})},typeof e.return!=`function`&&(this.return=void 0)}N.prototype[typeof Symbol==`function`&&Symbol.asyncIterator||`@@asyncIterator`]=function(){return this},N.prototype.next=function(e){return this._invoke(`next`,e)},N.prototype.throw=function(e){return this._invoke(`throw`,e)},N.prototype.return=function(e){return this._invoke(`return`,e)};const ot=Object.entries,st=Object.keys,ct=Object.setPrototypeOf,lt=Object.isFrozen,ut=Object.getPrototypeOf,dt=Object.getOwnPropertyDescriptor;let P=Object.freeze,F=Object.seal,ft=Object.create,pt=typeof Reflect<`u`&&Reflect,mt=pt.apply,ht=pt.construct;P||(P=function(e){return e}),F||(F=function(e){return e}),mt||(mt=function(e,t){var n=[...arguments].slice(2);return e.apply(t,n)}),ht||(ht=function(e){return new e(...[...arguments].slice(1))});const I=B(Array.prototype.forEach),gt=B(Array.prototype.lastIndexOf),_t=B(Array.prototype.pop),vt=B(Array.prototype.push),yt=B(Array.prototype.slice),bt=B(Array.prototype.splice),xt=Array.isArray,St=Vt(Set),Ct=B(Set.prototype.add),wt=B(Set.prototype.has),Tt=B(Set.prototype.delete),Et=Vt(Map),Dt=B(Map.prototype.get),Ot=B(Map.prototype.set),kt=B(String.prototype.toLowerCase),At=B(String.prototype.toString),jt=B(String.prototype.match),Mt=B(String.prototype.replace),Nt=B(String.prototype.indexOf),Pt=B(String.prototype.trim),Ft=B(Number.prototype.toString),It=B(Boolean.prototype.toString),Lt=typeof BigInt>`u`?null:B(BigInt.prototype.toString),Rt=typeof Symbol>`u`?null:B(Symbol.prototype.toString),L=B(Object.prototype.hasOwnProperty),R=B(Object.prototype.toString),zt=RegExp.prototype.test,z=function(e,t){return e instanceof RegExp&&(e.lastIndex=0),mt(zt,e,[t])},Bt=Vt(TypeError);function B(e){return function(t){var n=[...arguments].slice(1);return mt(e,t,n)}}function Vt(e){return function(){return ht(e,[...arguments])}}function V(e,t){let n=arguments.length>2&&arguments[2]!==void 0?arguments[2]:kt;if(ct&&ct(e,null),!xt(t))return e;let r=t.length;for(;r--;){let i=t[r];if(typeof i==`string`){let e=n(i);e!==i&&(lt(t)||(t[r]=e),i=e)}e[i]=!0}return e}function Ht(e){for(let t=0;t<e.length;t++)L(e,t)||(e[t]=null);return e}function Ut(e){let t=ft(null);for(let r of ot(e)){var n=it(r,2);let i=n[0],a=n[1];L(e,i)&&(t[i]=xt(a)?Ht(a):a&&typeof a==`object`&&a.constructor===Object?Ut(a):a)}return t}function Wt(e){let t=ft(null),n=st(e),r=n.length;for(;r--;)t[n[r]]=e[n[r]];return t}function Gt(e){switch(typeof e){case`string`:return e;case`number`:return Ft(e);case`boolean`:return It(e);case`bigint`:return Lt?Lt(e):`0`;case`symbol`:return Rt?Rt(e):`Symbol()`;case`undefined`:return R(e);case`function`:case`object`:{if(e===null)return R(e);let t=e,n=H(t,`toString`);if(typeof n==`function`){let e=n(t);return typeof e==`string`?e:R(e)}return R(e)}default:return R(e)}}function H(e,t){for(;e!==null;){let n=dt(e,t);if(n){if(n.get)return B(n.get);if(typeof n.value==`function`)return B(n.value)}e=ut(e)}function n(){return null}return n}function Kt(e,t){for(;e!==null;){let n=dt(e,t);if(n)return n.get?B(n.get):null;e=ut(e)}return null}function qt(e){if(!e)return!1;try{return z(e,``),!0}catch{return!1}}const Jt=P(/* @__PURE__ */ `a.abbr.acronym.address.area.article.aside.audio.b.bdi.bdo.big.blink.blockquote.body.br.button.canvas.caption.center.cite.code.col.colgroup.content.data.datalist.dd.decorator.del.details.dfn.dialog.dir.div.dl.dt.element.em.fieldset.figcaption.figure.font.footer.form.h1.h2.h3.h4.h5.h6.head.header.hgroup.hr.html.i.img.input.ins.kbd.label.legend.li.main.map.mark.marquee.menu.menuitem.meter.nav.nobr.ol.optgroup.option.output.p.picture.pre.progress.q.rp.rt.ruby.s.samp.search.section.select.shadow.slot.small.source.spacer.span.strike.strong.style.sub.summary.sup.table.tbody.td.template.textarea.tfoot.th.thead.time.tr.track.tt.u.ul.var.video.wbr`.split(`.`)),Yt=P(/* @__PURE__ */ `svg.a.altglyph.altglyphdef.altglyphitem.animatecolor.animatemotion.animatetransform.circle.clippath.defs.desc.ellipse.filter.font.g.glyph.glyphref.hkern.image.line.lineargradient.marker.mask.metadata.mpath.path.pattern.polygon.polyline.radialgradient.rect.stop.style.switch.symbol.text.textpath.title.tref.tspan.view.vkern`.split(`.`)),Xt=P([`feBlend`,`feColorMatrix`,`feComponentTransfer`,`feComposite`,`feConvolveMatrix`,`feDiffuseLighting`,`feDisplacementMap`,`feDistantLight`,`feDropShadow`,`feFlood`,`feFuncA`,`feFuncB`,`feFuncG`,`feFuncR`,`feGaussianBlur`,`feImage`,`feMerge`,`feMergeNode`,`feMorphology`,`feOffset`,`fePointLight`,`feSpecularLighting`,`feSpotLight`,`feTile`,`feTurbulence`]),Zt=P([`animate`,`color-profile`,`cursor`,`discard`,`font-face`,`font-face-format`,`font-face-name`,`font-face-src`,`font-face-uri`,`foreignobject`,`hatch`,`hatchpath`,`mesh`,`meshgradient`,`meshpatch`,`meshrow`,`missing-glyph`,`script`,`set`,`solidcolor`,`unknown`,`use`]),Qt=P(/* @__PURE__ */ `math.menclose.merror.mfenced.mfrac.mglyph.mi.mlabeledtr.mmultiscripts.mn.mo.mover.mpadded.mphantom.mroot.mrow.ms.mspace.msqrt.mstyle.msub.msup.msubsup.mtable.mtd.mtext.mtr.munder.munderover.mprescripts`.split(`.`)),$t=P([`maction`,`maligngroup`,`malignmark`,`mlongdiv`,`mscarries`,`mscarry`,`msgroup`,`mstack`,`msline`,`msrow`,`semantics`,`annotation`,`annotation-xml`,`mprescripts`,`none`]),en=P([`#text`]),tn=P(/* @__PURE__ */ `accept.action.align.alt.autocapitalize.autocomplete.autopictureinpicture.autoplay.background.bgcolor.border.capture.cellpadding.cellspacing.checked.cite.class.clear.color.cols.colspan.command.commandfor.controls.controlslist.coords.crossorigin.datetime.decoding.default.dir.disabled.disablepictureinpicture.disableremoteplayback.download.draggable.enctype.enterkeyhint.exportparts.face.for.headers.height.hidden.high.href.hreflang.id.inert.inputmode.integrity.ismap.kind.label.lang.list.loading.loop.low.max.maxlength.media.method.min.minlength.multiple.muted.name.nonce.noshade.novalidate.nowrap.open.optimum.part.pattern.placeholder.playsinline.popover.popovertarget.popovertargetaction.poster.preload.pubdate.radiogroup.readonly.rel.required.rev.reversed.role.rows.rowspan.spellcheck.scope.selected.shape.size.sizes.slot.span.srclang.start.src.srcset.step.style.summary.tabindex.title.translate.type.usemap.valign.value.width.wrap.xmlns`.split(`.`)),nn=P(/* @__PURE__ */ `accent-height.accumulate.additive.alignment-baseline.amplitude.ascent.attributename.attributetype.azimuth.basefrequency.baseline-shift.begin.bias.by.class.clip.clippathunits.clip-path.clip-rule.color.color-interpolation.color-interpolation-filters.color-profile.color-rendering.cx.cy.d.dx.dy.diffuseconstant.direction.display.divisor.dominant-baseline.dur.edgemode.elevation.end.exponent.fill.fill-opacity.fill-rule.filter.filterunits.flood-color.flood-opacity.font-family.font-size.font-size-adjust.font-stretch.font-style.font-variant.font-weight.fx.fy.g1.g2.glyph-name.glyphref.gradientunits.gradienttransform.height.href.id.image-rendering.in.in2.intercept.k.k1.k2.k3.k4.kerning.keypoints.keysplines.keytimes.lang.lengthadjust.letter-spacing.kernelmatrix.kernelunitlength.lighting-color.local.marker-end.marker-mid.marker-start.markerheight.markerunits.markerwidth.maskcontentunits.maskunits.max.mask.mask-type.media.method.mode.min.name.numoctaves.offset.operator.opacity.order.orient.orientation.origin.overflow.paint-order.path.pathlength.patterncontentunits.patterntransform.patternunits.pointer-events.points.preservealpha.preserveaspectratio.primitiveunits.r.rx.ry.radius.refx.refy.repeatcount.repeatdur.restart.result.rotate.scale.seed.shape-rendering.slope.specularconstant.specularexponent.spreadmethod.startoffset.stddeviation.stitchtiles.stop-color.stop-opacity.stroke-dasharray.stroke-dashoffset.stroke-linecap.stroke-linejoin.stroke-miterlimit.stroke-opacity.stroke.stroke-width.style.surfacescale.systemlanguage.tabindex.tablevalues.targetx.targety.transform.transform-origin.text-anchor.text-decoration.text-orientation.text-rendering.textlength.type.u1.u2.unicode.values.vector-effect.viewbox.visibility.version.vert-adv-y.vert-origin-x.vert-origin-y.width.word-spacing.wrap.writing-mode.xchannelselector.ychannelselector.x.x1.x2.xmlns.y.y1.y2.z.zoomandpan`.split(`.`)),rn=P(/* @__PURE__ */ `accent.accentunder.align.bevelled.close.columnalign.columnlines.columnspacing.columnspan.denomalign.depth.dir.display.displaystyle.encoding.fence.frame.height.href.id.largeop.length.linethickness.lquote.lspace.mathbackground.mathcolor.mathsize.mathvariant.maxsize.minsize.movablelimits.notation.numalign.open.rowalign.rowlines.rowspacing.rowspan.rspace.rquote.scriptlevel.scriptminsize.scriptsizemultiplier.selection.separator.separators.stretchy.subscriptshift.supscriptshift.symmetric.voffset.width.xmlns`.split(`.`)),an=P([`xlink:href`,`xml:id`,`xlink:title`,`xml:space`,`xmlns:xlink`]),on=F(/{{[\w\W]*|^[\w\W]*}}/g),sn=F(/<%[\w\W]*|^[\w\W]*%>/g),cn=F(/\${[\w\W]*/g),ln=F(/{{|}}|\${|<%|%>/),un=F(/[^\t\n\f\r ]/),dn=F(/\u0000/g),fn=F(/^data-[\-\w.\u00B7-\uFFFF]+$/),pn=F(/^aria-[\-\w]+$/),mn=F(/^(?:(?:(?:f|ht)tps?|mailto|tel|callto|sms|cid|xmpp|matrix):|[^a-z]|[a-z+.\-]+(?:[^a-z+.\-:]|$))/i),hn=F(/^(?:\w+script|data):/i),gn=F(/[\u0000-\u0020\u00A0\u1680\u180E\u2000-\u2029\u205F\u3000]/g),_n=F(/^html$/i),vn=F(/^[a-z][.\w]*(-[.\w]+)+$/i),yn=F(/<[/\w!]/g),bn=F(/<[/\w]/g),xn=F(/<[/\w]|^-?>|--!?>|<!-$/g),Sn=F(/<\/no(script|embed|frames)/i),Cn=F(/\/>/i),wn=F(/((--!?|])>)|<\/(style|script|title|xmp|textarea|noscript|iframe|noembed|noframes)/i),Tn=F(/^[\r\n\t ]+/),U={element:1,text:3,processingInstruction:7,comment:8,document:9,documentFragment:11},En=P(V({},[`style`,`script`,`xmp`,`iframe`,`noembed`,`noframes`,`plaintext`,`noscript`])),Dn=P(V({},[`textarea`,`title`])),On=P(V({},[`area`,`base`,`basefont`,`bgsound`,`br`,`col`,`embed`,`frame`,`hr`,`img`,`input`,`keygen`,`link`,`meta`,`param`,`source`,`track`,`wbr`])),kn=function(){return typeof window>`u`?null:window},An=function(e,t){if(typeof e!=`object`||typeof e.createPolicy!=`function`)return null;let n=null,r=`data-tt-policy-suffix`;t&&t.hasAttribute(r)&&(n=t.getAttribute(r));let i=`dompurify`+(n?`#`+n:``);try{return e.createPolicy(i,{createHTML(e){return e},createScriptURL(e){return e}})}catch{return console.warn(`TrustedTypes policy `+i+` could not be created.`),null}},jn=function(){return{afterSanitizeAttributes:[],afterSanitizeElements:[],afterSanitizeShadowDOM:[],beforeSanitizeAttributes:[],beforeSanitizeElements:[],beforeSanitizeShadowDOM:[],uponSanitizeAttribute:[],uponSanitizeElement:[],uponSanitizeShadowNode:[]}},Mn=function(e,t,n,r){return L(e,t)&&xt(e[t])?V(r.base?Wt(r.base):{},e[t],r.transform):n},Nn=function(e,t,n){let r=L(e,t)?e[t]:void 0;return r&&typeof r==`object`?Ut(r):n};function Pn(){let e=arguments.length>0&&arguments[0]!==void 0?arguments[0]:kn(),t=e=>Pn(e);if(t.version=`3.5.0`,t.removed=[],!e||!e.document||e.document.nodeType!==U.document||!e.Element)return t.isSupported=!1,t;let n=e.document,r=n,i=r.currentScript,a=e.HTMLTemplateElement,o=e.Node,s=e.Element,c=e.NodeFilter,l=e.DOMParser,u=e.trustedTypes,d=s.prototype,f=H(d,`cloneNode`),p=H(d,`remove`),m=H(d,`removeChild`),h=H(d,`removeAttributeNode`),g=H(d,`nextSibling`),_=H(d,`childNodes`),v=H(d,`parentNode`),ee=H(d,`shadowRoot`),y=H(d,`attributes`),b=o&&o.prototype?H(o.prototype,`nodeType`):null,x=o&&o.prototype?H(o.prototype,`nodeName`):null,te=o&&o.prototype?H(o.prototype,`ownerDocument`):null,S=function(e){return b?b(e):e.nodeType},C=function(e){return x?x(e):e.nodeName},ne=Kt(d,`namespaceURI`),re=function(e){return ne?ne(e):e.namespaceURI},ie=function(e){return S(e)===U.element?y(e):null};if(typeof a==`function`){let e=n.createElement(`template`);e.content&&e.content.ownerDocument&&(n=e.content.ownerDocument)}let w,T=``,ae,oe=!1,se=0,ce=function(){if(se>0)throw Bt(`A configured TRUSTED_TYPES_POLICY callback (createHTML or createScriptURL) must not call DOMPurify.sanitize, as that causes infinite recursion. Do not pass a policy whose callbacks wrap DOMPurify as TRUSTED_TYPES_POLICY; see the "DOMPurify and Trusted Types" section of the README.`)},E=function(e){ce(),se++;try{return w.createHTML(e)}finally{se--}},le=function(e){return w&&We?E(e):e},ue=function(e){ce(),se++;try{return w.createScriptURL(e)}finally{se--}},de=function(){return oe||(ae=An(u,i),oe=!0),ae},fe=n,pe=fe.implementation,me=fe.createNodeIterator,he=fe.createDocumentFragment,ge=fe.getElementsByTagName,_e=r.importNode,D=jn();t.isSupported=typeof ot==`function`&&typeof v==`function`&&pe&&pe.createHTMLDocument!==void 0;let ve=on,ye=sn,be=cn,O=fn,xe=pn,Se=hn,k=gn,Ce=vn,we=mn,A=null,Te=V({},[...Jt,...Yt,...Xt,...Qt,...en]),j=null,Ee=V({},[...tn,...nn,...rn,...an]),De=null,Oe=null,ke=null,Ae=Object.seal(ft(null,{tagCheck:{writable:!0,configurable:!1,enumerable:!0,value:null},attributeCheck:{writable:!0,configurable:!1,enumerable:!0,value:null}})),je=!0,Me=!0,Ne=!1,Pe=!0,Fe=!1,Ie=!0,Le=!1,Re=!1,ze=null,Be=null,Ve=!1,He=!1,Ue=!1,We=!1,M=!0,Ge=!1,Ke=`user-content-`,qe=!0,Je=!1,Ye=null,Xe=null,Ze=!1,Qe=null,$e=V({},/* @__PURE__ */ `annotation-xml.audio.colgroup.desc.foreignobject.head.iframe.math.mi.mn.mo.ms.mtext.noembed.noframes.noscript.plaintext.script.selectedcontent.style.svg.template.thead.title.video.xmp`.split(`.`)),et=null,tt=V({},[`audio`,`video`,`img`,`source`,`image`,`track`]),nt=null,rt=V({},[`alt`,`class`,`for`,`id`,`label`,`name`,`pattern`,`placeholder`,`role`,`summary`,`title`,`value`,`style`,`xmlns`]),it=`http://www.w3.org/1998/Math/MathML`,at=`http://www.w3.org/2000/svg`,N=`http://www.w3.org/1999/xhtml`,st=N,ct=!1,lt=null,ut=V({},[it,at,N],At),dt=P(V({},[`mi`,`mo`,`mn`,`ms`,`mtext`])),pt=null,mt=P(V({},[`annotation-xml`])),ht=null,Ft=P(ft(null)),It=V({},[`title`,`style`,`font`,`a`,`script`]),Lt=null,Rt=[`application/xhtml+xml`,`text/html`],R=null,zt=null,B=null,Vt=n.createElement(`form`),Ht=function(e){return e instanceof RegExp||e instanceof Function},Fn=function(){let e=arguments.length>0&&arguments[0]!==void 0?arguments[0]:{};e&&typeof e==`object`||(e={}),e=Ut(e),Lt=Rt.indexOf(e.PARSER_MEDIA_TYPE)===-1?`text/html`:e.PARSER_MEDIA_TYPE,R=Lt===`application/xhtml+xml`?At:kt,A=Mn(e,`ALLOWED_TAGS`,Te,{transform:R}),j=Mn(e,`ALLOWED_ATTR`,Ee,{transform:R}),lt=Mn(e,`ALLOWED_NAMESPACES`,ut,{transform:At}),nt=Mn(e,`ADD_URI_SAFE_ATTR`,rt,{transform:R,base:rt}),et=Mn(e,`ADD_DATA_URI_TAGS`,tt,{transform:R,base:tt}),Qe=Mn(e,`FORBID_CONTENTS`,$e,{transform:R}),Oe=Mn(e,`FORBID_TAGS`,ft(null),{transform:R}),ke=Mn(e,`FORBID_ATTR`,ft(null),{transform:R}),Ze=L(e,`USE_PROFILES`)?e.USE_PROFILES&&typeof e.USE_PROFILES==`object`?Ut(e.USE_PROFILES):e.USE_PROFILES:!1,je=e.ALLOW_ARIA_ATTR!==!1,Me=e.ALLOW_DATA_ATTR!==!1,Ne=e.ALLOW_UNKNOWN_PROTOCOLS||!1,Pe=e.ALLOW_SELF_CLOSE_IN_ATTR!==!1,Fe=e.SAFE_FOR_TEMPLATES||!1,Ie=e.SAFE_FOR_XML!==!1,Le=e.WHOLE_DOCUMENT||!1,He=e.RETURN_DOM||!1,Ue=e.RETURN_DOM_FRAGMENT||!1,We=e.RETURN_TRUSTED_TYPE||!1,Ve=e.FORCE_BODY||!1,M=e.SANITIZE_DOM!==!1,Ge=e.SANITIZE_NAMED_PROPS||!1,qe=e.KEEP_CONTENT!==!1,Je=e.IN_PLACE||!1,we=qt(e.ALLOWED_URI_REGEXP)?e.ALLOWED_URI_REGEXP:mn,st=typeof e.NAMESPACE==`string`?e.NAMESPACE:N,pt=Nn(e,`MATHML_TEXT_INTEGRATION_POINTS`,dt),ht=Nn(e,`HTML_INTEGRATION_POINTS`,mt);let t=Nn(e,`CUSTOM_ELEMENT_HANDLING`,Ft);if(De=ft(null),L(t,`tagNameCheck`)&&Ht(t.tagNameCheck)&&(De.tagNameCheck=t.tagNameCheck),L(t,`attributeNameCheck`)&&Ht(t.attributeNameCheck)&&(De.attributeNameCheck=t.attributeNameCheck),L(t,`allowCustomizedBuiltInElements`)&&typeof t.allowCustomizedBuiltInElements==`boolean`&&(De.allowCustomizedBuiltInElements=t.allowCustomizedBuiltInElements),F(De),Fe&&(Me=!1),Ue&&(He=!0),Ze&&((L(e,`ALLOWED_TAGS`)||L(e,`ALLOWED_ATTR`))&&typeof console<`u`&&typeof console.warn==`function`&&console.warn(`DOMPurify: USE_PROFILES overrides ALLOWED_TAGS and ALLOWED_ATTR. Do not use these options together.`),A=V({},en),j=ft(null),Ze.html===!0&&(V(A,Jt),V(j,tn)),Ze.svg===!0&&(V(A,Yt),V(j,nn),V(j,an)),Ze.svgFilters===!0&&(V(A,Xt),V(j,nn),V(j,an)),Ze.mathMl===!0&&(V(A,Qt),V(j,rn),V(j,an))),Ae.tagCheck=null,Ae.attributeCheck=null,L(e,`ADD_TAGS`)&&(typeof e.ADD_TAGS==`function`?Ae.tagCheck=e.ADD_TAGS:xt(e.ADD_TAGS)&&(A===Te&&(A=Wt(A)),V(A,e.ADD_TAGS,R))),L(e,`ADD_ATTR`)&&(typeof e.ADD_ATTR==`function`?Ae.attributeCheck=e.ADD_ATTR:xt(e.ADD_ATTR)&&(j===Ee&&(j=Wt(j)),V(j,e.ADD_ATTR,R))),L(e,`ADD_FORBID_CONTENTS`)&&xt(e.ADD_FORBID_CONTENTS)&&(Qe===$e&&(Qe=Wt(Qe)),V(Qe,e.ADD_FORBID_CONTENTS,R)),qe&&(A[`#text`]=!0),Le&&V(A,[`html`,`head`,`body`]),A.table&&(A.tbody=!0,delete Oe.tbody),e.TRUSTED_TYPES_POLICY){if(typeof e.TRUSTED_TYPES_POLICY.createHTML!=`function`)throw Bt(`TRUSTED_TYPES_POLICY configuration option must provide a "createHTML" hook.`);if(typeof e.TRUSTED_TYPES_POLICY.createScriptURL!=`function`)throw Bt(`TRUSTED_TYPES_POLICY configuration option must provide a "createScriptURL" hook.`);let t=w;w=e.TRUSTED_TYPES_POLICY;try{T=E(``)}catch(e){throw w=t,e}}else e.TRUSTED_TYPES_POLICY===null?(w=void 0,T=``):(w===void 0&&(w=de()),w&&typeof T==`string`&&(T=E(``)));zt=P(e)},In=V({},[...Yt,...Xt,...Zt]),Ln=V({},[...Qt,...$t]),Rn=function(e,t,n){return t===N?e===`svg`:t===it?e===`svg`&&(n===`annotation-xml`||pt[n]):!!In[e]},W=function(e,t,n){return t===N?e===`math`:t===at?e===`math`&&ht[n]:!!Ln[e]},zn=function(e,t,n){return t===at&&!ht[n]||t===it&&!pt[n]?!1:!Ln[e]&&(It[e]||!In[e])},Bn=function(e){let t=re(e),n=kt(C(e)),r=v(e),i=st,a=`template`;return r&&S(r)===U.element&&(i=re(r),a=kt(C(r))),lt[t]?t===at?Rn(n,i,a):t===it?W(n,i,a):t===N?zn(n,i,a):Lt===`application/xhtml+xml`:!1},Vn=function(e){vt(t.removed,{element:e}),tr(e);try{v(e).removeChild(e)}catch{if(p(e),!v(e))throw Bt(`a node selected for removal could not be detached from its tree and cannot be safely returned; refusing to sanitize in place`)}},Hn=function(e,t,n){try{h(e,t)}catch{try{e.removeAttribute(n)}catch{}}},Un=function(e){qn(e);let t=_(e);t&&I(yt(t),t=>{try{m(e,t)}catch{}}),S(e)===U.element&&Gn(e,!1)},Wn=function(e,n,r){if(!r)try{r=n.getAttributeNode(e)}catch{r=null}if(vt(t.removed,{attribute:r||null,from:n}),r)Hn(n,r,e);else try{n.removeAttribute(e)}catch{}if(e===`is`){if(He||Ue)try{Vn(n)}catch{}else try{n.setAttribute(e,``)}catch{}}},Gn=function(e,t){let n=y(e);if(n)for(let r=n.length-1;r>=0;--r){let i=n[r],a=i&&i.name;typeof a==`string`&&!(t&&j[R(a)])&&Hn(e,i,a)}},Kn=function(e,t){let n=arguments.length>2&&arguments[2]!==void 0&&arguments[2],r=[e];for(;r.length>0;){let e=r.pop();if(t(e)===!1)continue;if(n&&S(e)===U.element){let t=ee(e);pr(t)&&r.push(t)}let i=_(e);if(i)for(let e=i.length-1;e>=0;--e)r.push(i[e])}},qn=function(e){Kn(e,e=>{S(e)===U.element&&Gn(e,!0)})},Jn=function(e){let t=[];return Kn(e,e=>{t.push(e)},!0),t},Yn=function(e,t){let n=St();I(Jn(e),e=>{S(e)===U.element&&Ct(n,e)}),I(t,e=>{S(e)===U.element&&!wt(n,e)&&Gn(e,!0)})},Xn=function(e,n){let r=!1;return I(t.removed,t=>{t.element&&(r=r||t.element===e,qn(t.element))}),Yn(e,n),r},Zn=function(e,t){Un(e),Xn(e,t)},Qn=function(e,t){let n=Ye,r=null,i=()=>(r||(r=St(),I(t,e=>{Ct(r,e)})),r);for(let t=0;;t++){let r=Jn(e),a=[e],o=!1;if(I(r,e=>{S(e)===U.documentFragment?vt(a,e):!o&&!wt(n,e)&&(o=wt(i(),e))}),!o)return;if(t>=8)throw Bt(`the tree kept changing during in-place sanitization; refusing to return it`);I(a,(t,n)=>{$n(t,n>0,e,i())})}},$n=function(e,t,n,r){let i=ar(e),a;for(;a=i.nextNode();)wt(r,a)&&!wt(Ye,a)&&(t&&hr(D.uponSanitizeShadowNode,a,null),kr(a,n))},er=function(e){if(!Ye)return;Ct(Ye,e);let t=Dt(Xe,e);if(t!==void 0){if(t>=8)throw Bt(`the tree kept changing during in-place sanitization; refusing to return it`);Ot(Xe,e,t+1)}},tr=function(e){Ye&&(Tt(Ye,e),Dt(Xe,e)===void 0&&Ot(Xe,e,0))},nr=function(e,t){return Ie?e===`patchsrc`||e===`for`&&t!==`label`&&t!==`output`:!1},rr=function(e){Ie&&Kn(e,e=>{let t=S(e);if(t===U.processingInstruction||t===U.comment&&z(bn,e.data)){try{p(e)}catch{}return!1}if(t===U.element){let t=e,n=R(C(e));try{t.hasAttribute&&t.hasAttribute(`patchsrc`)&&t.removeAttribute(`patchsrc`),t.hasAttribute&&t.hasAttribute(`for`)&&nr(`for`,n)&&t.removeAttribute(`for`)}catch{}}return!0})},ir=function(e){let t=null,r=null;if(Ve)e=`<remove></remove>`+e;else{let t=jt(e,Tn);r=t&&t[0]}Lt===`application/xhtml+xml`&&st===N&&(e=`<html xmlns="http://www.w3.org/1999/xhtml"><head></head><body>`+e+`</body></html>`);let i=w?E(e):e;if(st===N)try{t=new l().parseFromString(i,Lt)}catch{}if(!t||!t.documentElement){t=pe.createDocument(st,`template`,null);try{t.documentElement.innerHTML=ct?T:i}catch{}}let a=t.body||t.documentElement;return e&&r&&a.insertBefore(n.createTextNode(r),a.childNodes[0]||null),st===N?ge.call(t,Le?`html`:`body`)[0]:Le?t.documentElement:a},ar=function(e){let t=arguments.length>1&&arguments[1]!==void 0&&arguments[1],n=te?te(e):e.ownerDocument;return me.call(n||e,e,(t?0:c.SHOW_ELEMENT)|c.SHOW_COMMENT|c.SHOW_TEXT|c.SHOW_PROCESSING_INSTRUCTION|c.SHOW_CDATA_SECTION,null)},or=function(e){return e=Mt(e,ve,` `),e=Mt(e,ye,` `),e=Mt(e,be,` `),e},sr=function(e){var t;ur(e);let n=(t=e.querySelectorAll)==null?void 0:t.call(e,`template`);n&&I(n,e=>{pr(e.content)&&sr(e.content)})},cr=V({},[`caption`,`colgroup`,`col`,`thead`,`tbody`,`tfoot`,`tr`,`td`,`th`,`style`,`script`,`template`]),lr=function(e){var t;if(Lt===`application/xhtml+xml`)return;let n=(t=e.querySelectorAll)==null?void 0:t.call(e,`table,tbody,thead,tfoot,tr,colgroup`);n&&n.length!==0&&I(n,t=>{I(yt(_(t)),n=>{let r=S(n);if(!(r===U.text?z(un,n.data):r===U.element&&!cr[kt(C(n))]))return;let i=t;for(;i&&kt(C(i))!==`table`;)i=i===e?null:v(i);let a=i&&i!==e?v(i):null;if(a)try{a.insertBefore(n,i)}catch{}})})},ur=function(e){lr(e),e.normalize();let t=ar(e,!0),n=null,r=t.nextNode();for(;r;){let e=r.data;if(z(dn,e)&&(e=Mt(e,dn,``),r.data=e),z(ln,e)&&(e=or(e),r.data=e),e&&S(r)===U.text){if(n){let t=n.data,r=t[t.length-1]+e[0];z(ln,r)&&(n.data=or(t+e[0]))}n=r}r=t.nextNode()}},dr=function(e){let t=x?x(e):null;return typeof t!=`string`||R(t)!==`form`?!1:typeof e.nodeName!=`string`||typeof e.textContent!=`string`||typeof e.removeChild!=`function`||e.attributes!==y(e)||typeof e.removeAttribute!=`function`||typeof e.removeAttributeNode!=`function`||typeof e.getAttributeNode!=`function`||typeof e.setAttribute!=`function`||typeof e.namespaceURI!=`string`||typeof e.insertBefore!=`function`||typeof e.hasChildNodes!=`function`||e.nodeType!==b(e)||e.childNodes!==_(e)},fr=function(e){if(!b||typeof e!=`object`||!e)return null;try{let t=b(e);return typeof t==`number`?t:null}catch{return null}},pr=function(e){return fr(e)===U.documentFragment},mr=function(e){return fr(e)!==null};function hr(e,n,r){e.length!==0&&I(e,e=>{e.call(t,n,r,zt)})}let gr=function(e,t){let n=!!On[t],r=!!En[t];return!n&&!r&&!Dn[t]||re(e)!==N?!1:n?e.hasChildNodes():mr(e.firstElementChild)?!0:r&&typeof e.textContent==`string`&&z(yn,e.textContent)},_r=function(e,t,n){return!!(Ie&&n===U.element&&e.hasChildNodes()&&!mr(e.firstElementChild)&&z(yn,e.textContent)&&z(yn,e.innerHTML)||Ie&&n===U.element&&gr(e,t)||n===U.processingInstruction||Ie&&n===U.comment&&z(xn,e.data))},vr=function(e,t){return e instanceof RegExp?z(e,t):e instanceof Function&&!!e(t,...[...arguments].slice(2))},G=function(e,t,n){if(!Oe[t]&&wr(t)&&vr(De.tagNameCheck,t))return!1;if(qe&&!Qe[t]&&!Qe[kt(t)]){let t=v(e),r=_(e);if(r&&t){let i=r.length;for(let a=i-1;a>=0;--a){let i=e===n?f(r[a],!0):r[a];t.insertBefore(i,g(e))}}}return Vn(e),!0},yr=function(e,t,n,r){return e.length===0?t:t===n||t===r?Wt(t):t},br=function(e,t){return e===t||v(e)!==null?!1:(Je&&qn(e),tr(e),!0)},xr=function(e,n){if(er(e),hr(D.beforeSanitizeElements,e,null),br(e,n))return!0;if(dr(e))return Vn(e),!0;let r=R(C(e)),i=S(e);if(A=yr(D.uponSanitizeElement,A,Te,ze),hr(D.uponSanitizeElement,e,{tagName:r,allowedTags:A}),br(e,n))return!0;if(_r(e,r,i))return Vn(e),!0;if((Oe[r]||!(Ae.tagCheck instanceof Function&&Ae.tagCheck(r))&&!A[r])&&G(e,r,n))return!0;if(i===U.element&&!Bn(e)||(r===`noscript`||r===`noembed`||r===`noframes`)&&z(Sn,e.innerHTML))return Vn(e),!0;if(Fe&&i===U.text){let n=e.textContent,r=or(n);n!==r&&(vt(t.removed,{element:e.cloneNode()}),e.textContent=r)}return hr(D.afterSanitizeElements,e,null),br(e,n)},Sr=function(e,t,r){if(ke[t]||nr(t,e)||M&&(t===`id`||t===`name`)&&(r in n||r in Vt))return!1;let i=j[t]||Ae.attributeCheck instanceof Function&&Ae.attributeCheck(t,e);if(Me&&z(O,t)||je&&z(xe,t))return!0;if(!i)return wr(e)&&vr(De.tagNameCheck,e)&&vr(De.attributeNameCheck,t,e)||t===`is`&&De.allowCustomizedBuiltInElements&&vr(De.tagNameCheck,r);if(nt[t])return!0;let a=Mt(r,k,``);return z(we,a)||(t===`src`||t===`xlink:href`||t===`href`)&&e!==`script`&&Nt(r,`data:`)===0&&et[e]||Ne&&!z(Se,a)?!0:!r},Cr=V({},[`annotation-xml`,`color-profile`,`font-face`,`font-face-format`,`font-face-name`,`font-face-src`,`font-face-uri`,`missing-glyph`]),wr=function(e){return!Cr[kt(e)]&&z(Ce,e)},Tr=function(e,t,n,r){if(w&&typeof u==`object`&&typeof u.getAttributeType==`function`&&!n)switch(u.getAttributeType(e,t)){case`TrustedHTML`:return E(r);case`TrustedScriptURL`:return ue(r)}return r},Er=function(e,t,n,r){try{return n?e.setAttributeNS(n,t,r):e.setAttribute(t,r),!dr(e)||(Vn(e),!1)}catch{return Wn(t,e),!1}},Dr=function(e,t){return Ie&&z(wn,t)?!0:kt(e)===`attributename`&&Nt(t,`href`)!==-1},Or=function(e,n){if(hr(D.beforeSanitizeAttributes,e,null),br(e,n))return;let r=ie(e);if(!r||dr(e))return;j=yr(D.uponSanitizeAttribute,j,Ee,Be);let i={attrName:``,attrValue:``,keepAttr:!0,allowedAttributes:j,forceKeepAttr:void 0},a=r.length,o=R(C(e));for(;a--;){let n=r[a];if(!n)continue;let s=n.name,c=n.namespaceURI,l=n.value,u=R(s),d=l,f=s===`value`?d:Pt(d),p=!1;i.attrName=u,i.attrValue=f,i.keepAttr=!0,i.forceKeepAttr=void 0,hr(D.uponSanitizeAttribute,e,i),f=i.attrValue,Ge&&(u===`id`||u===`name`)&&Nt(f,Ke)!==0&&(Wn(s,e,n),f=Ke+f,p=!0),Dr(s,f)?Wn(s,e,n):i.forceKeepAttr||(i.keepAttr?!Pe&&z(Cn,f)?Wn(s,e,n):(Fe&&(f=or(f)),Sr(o,u,f)?(f=Tr(o,u,c,f),f!==d&&Er(e,s,c,f)&&p&&_t(t.removed)):Wn(s,e,n)):Wn(s,e,n))}hr(D.afterSanitizeAttributes,e,null),br(e,n)},kr=function(e,t){xr(e,t),Or(e,t),pr(e.content)&&K(e.content)},K=function(e){let t=null,n=ar(e);for(hr(D.beforeSanitizeShadowDOM,e,null);t=n.nextNode();)if(hr(D.uponSanitizeShadowNode,t,null),kr(t,e),S(t)===U.element){let e=ee(t);pr(e)&&(Ar(e),K(e))}Fe&&ur(e),hr(D.afterSanitizeShadowDOM,e,null)},Ar=function(e){let t=[{node:e,shadow:null}];for(;t.length>0;){let e=t.pop();if(e.shadow){K(e.shadow);continue}let n=e.node,r=S(n)===U.element,i=_(n);if(i)for(let e=i.length-1;e>=0;--e)t.push({node:i[e],shadow:null});if(r){let e=x?x(n):null;if(typeof e==`string`&&R(e)===`template`){let e=n.content;pr(e)&&t.push({node:e,shadow:null})}}if(r){let e=ee(n);pr(e)&&t.push({node:null,shadow:e},{node:e,shadow:null})}}},jr=function(e){let n=arguments.length>1&&arguments[1]!==void 0?arguments[1]:{},i=null,a=null,o=null,s=null;if(ct=!e,ct&&(e=`<!-->`),typeof e!=`string`&&!mr(e)&&(e=Gt(e),typeof e!=`string`))throw Bt(`dirty is not a string, aborting`);if(!t.isSupported)return e;Re?(A=ze,j=Be):Fn(n),B=zt,t.removed=[];let c=Je&&typeof e!=`string`&&mr(e),l=[],u=Ye,d=Xe;if(c){rr(e),l=Jn(e);let t=C(e);if(typeof t==`string`){let n=R(t);if(!A[n]||Oe[n])throw Zn(e,l),Bt(`root node is forbidden and cannot be sanitized in-place`)}if(dr(e))throw Zn(e,l),Bt(`root node is clobbered and cannot be sanitized in-place`);Ye=St(),Xe=Et()}else if(mr(e))i=ir(`<!---->`),a=i.ownerDocument.importNode(e,!0),a.nodeType===U.element&&a.nodeName===`BODY`||a.nodeName===`HTML`?i=a:i.appendChild(a),Ar(i);else{if(!He&&!Fe&&!Le&&e.indexOf(`<`)===-1)return le(e);if(i=ir(e),!i)return He?null:We?T:``}i&&Ve&&Vn(i.firstChild);let f=c?e:i;try{c&&Ar(e);let t=ar(f);for(;o=t.nextNode();)kr(o,f);c&&Qn(e,l)}catch(t){throw c&&Zn(e,l),t}finally{Ye=u,Xe=d}if(c){if(Xn(e,l))throw Bt(`a node selected for removal could not be safely returned; refusing to sanitize in place`);return Fe&&sr(e),e}if(He){if(Fe&&sr(i),Ue)for(s=he.call(i.ownerDocument);i.firstChild;)s.appendChild(i.firstChild);else s=i;return(j.shadowroot||j.shadowrootmode)&&(s=_e.call(r,s,!0)),s}Fe&&ur(i);let p=Le?i.outerHTML:i.innerHTML;return Le&&A[`!doctype`]&&i.ownerDocument&&i.ownerDocument.doctype&&i.ownerDocument.doctype.name&&z(_n,i.ownerDocument.doctype.name)&&(p=`<!DOCTYPE `+i.ownerDocument.doctype.name+`>
`+p),le(p)};return t.sanitize=function(e){let n=arguments.length>1&&arguments[1]!==void 0?arguments[1]:{},r=B,i=A,a=j,o=t.removed;B=null;try{return jr(e,n)}finally{B=r,r&&(Re||Fn(r),A=i,j=a,t.removed=o)}},t.setConfig=function(){let e=arguments.length>0&&arguments[0]!==void 0?arguments[0]:{};Fn(e),Re=!0,ze=A,Be=j},t.clearConfig=function(){zt=null,Re=!1,ze=null,Be=null,w=ae,T=``},t.isValidAttribute=function(e,t,n){zt||Fn({});let r=R(e),i=R(t);return typeof n==`string`&&(Dr(t,n)||!Pe&&z(Cn,n))?!1:Sr(r,i,n)},t.addHook=function(e,t){typeof t==`function`&&L(D,e)&&vt(D[e],t)},t.removeHook=function(e,t){if(L(D,e)){if(t!==void 0){let n=gt(D[e],t);return n===-1?void 0:bt(D[e],n,1)[0]}return _t(D[e])}},t.removeHooks=function(e){L(D,e)&&(D[e]=[])},t.removeAllHooks=function(){D=jn()},t}var Fn=Pn();const In={"card.no_alerts":`No active alerts.`,"card.sources_unavailable_named":`{name} unavailable`,"card.sources_unavailable_count":`{count} sources unavailable`,"card.sources_unavailable_one":`A source is unavailable`,"card.sources_stale_named":`{name} not updating`,"card.preview":`Sample Data`,"card.read_details":`Read Details`,"card.open_source":`Open {provider} Source`,"card.zones_count":`{count} zones`,"card.zone_count_singular":`{count} zone`,"card.dismiss":`Dismiss`,"card.dismissed_toast":`Dismissed: {event}`,"card.dismissed_toast_undo":`Undo`,"card.close":`Close`,"card.editor_missing":`The visual editor did not load. Copy {file} next to the card file, or edit this card as YAML.`,"detail.issued":`Issued`,"detail.onset":`Onset`,"detail.expires":`Expires`,"detail.area":`Area`,"detail.distance":`Distance`,"detail.area_more":`and {count} more areas`,"detail.area_fewer":`Show fewer`,"detail.geometry_with_location":`{area}, with your location marked`,"detail.source":`Source`,"detail.description":`Description`,"detail.instructions":`Instructions`,"progress.start":`Start`,"progress.now":`Now`,"progress.end":`End`,"progress.ongoing":`Ongoing`,"progress.expires_in_label":`Expires in`,"progress.starts_in_label":`Starts in`,"progress.tbd":`TBD`,"progress.na":`N/A`,"progress.expired_label":`Expired`,"progress.compact_active":`for {time}`,"progress.compact_prep":`in {time}`,"progress.compact_ongoing":`ongoing`,"progress.compact_expired":`expired {time} ago`,"timeline.clipped_start":`Started before this window`,"timeline.clipped_end":`Continues past this window`,"time.just_now":`just now`,"time.in_less_than_1m":`in <1m`,"time.minutes_ago":`{m}m ago`,"time.in_minutes":`in {m}m`,"time.hours_ago":`{dur} ago`,"time.in_hours":`in {dur}`,"time.days_ago":`{d}d ago`,"time.in_days":`in {d}d`,"badge.severity_extreme":`Extreme`,"badge.severity_severe":`Severe`,"badge.severity_moderate":`Moderate`,"badge.severity_minor":`Minor`,"badge.severity_unknown":`Unknown`,"badge.certainty_observed":`Observed`,"badge.certainty_likely":`Likely`,"badge.certainty_possible":`Possible`,"badge.certainty_unlikely":`Unlikely`,"badge.certainty_unknown":`Unknown`},Ln={en:In,fr:{"card.no_alerts":`Aucune alerte active.`,"card.sources_unavailable_named":`{name} indisponible`,"card.sources_unavailable_count":`{count} sources indisponibles`,"card.sources_unavailable_one":`Une source est indisponible`,"card.preview":`Donnees d'exemple`,"card.read_details":`Lire les details`,"card.open_source":`Ouvrir la source {provider}`,"card.zones_count":`{count} zones`,"card.zone_count_singular":`{count} zone`,"card.dismiss":`Ignorer`,"card.dismissed_toast":`Ignorée : {event}`,"card.dismissed_toast_undo":`Annuler`,"card.close":`Fermer`,"detail.issued":`Emis`,"detail.onset":`Debut`,"detail.expires":`Expire`,"detail.area":`Zone`,"detail.distance":`Distance`,"detail.area_more":`et {count} autres zones`,"detail.area_fewer":`Afficher moins`,"detail.geometry_with_location":`{area}, avec votre position indiquée`,"detail.source":`Source`,"detail.description":`Description`,"detail.instructions":`Instructions`,"progress.start":`Debut`,"progress.now":`Maint.`,"progress.end":`Fin`,"progress.ongoing":`En cours`,"progress.expires_in_label":`Expire dans`,"progress.starts_in_label":`Commence dans`,"progress.tbd":`Ind.`,"progress.na":`N/D`,"progress.expired_label":`Expiré`,"progress.compact_active":`pour {time}`,"progress.compact_prep":`dans {time}`,"progress.compact_ongoing":`en cours`,"progress.compact_expired":`expiré il y a {time}`,"timeline.clipped_start":`Commencée avant cette fenêtre`,"timeline.clipped_end":`Se poursuit au-delà de cette fenêtre`,"time.just_now":`a l'instant`,"time.in_less_than_1m":`dans <1m`,"time.minutes_ago":`il y a {m}m`,"time.in_minutes":`dans {m}m`,"time.hours_ago":`il y a {dur}`,"time.in_hours":`dans {dur}`,"time.days_ago":`il y a {d}j`,"time.in_days":`dans {d}j`,"badge.severity_extreme":`Extrême`,"badge.severity_severe":`Grave`,"badge.severity_moderate":`Modérée`,"badge.severity_minor":`Mineure`,"badge.severity_unknown":`Inconnue`,"badge.certainty_observed":`Observée`,"badge.certainty_likely":`Probable`,"badge.certainty_possible":`Possible`,"badge.certainty_unlikely":`Improbable`,"badge.certainty_unknown":`Inconnue`},es:{"card.no_alerts":`Sin alertas activas.`,"card.sources_unavailable_named":`{name} no disponible`,"card.sources_unavailable_count":`{count} fuentes no disponibles`,"card.sources_unavailable_one":`Una fuente no está disponible`,"card.preview":`Datos de ejemplo`,"card.read_details":`Leer detalles`,"card.open_source":`Abrir fuente {provider}`,"card.zones_count":`{count} zonas`,"card.zone_count_singular":`{count} zona`,"card.dismiss":`Descartar`,"card.dismissed_toast":`Descartada: {event}`,"card.dismissed_toast_undo":`Deshacer`,"card.close":`Cerrar`,"detail.issued":`Emitido`,"detail.onset":`Inicio`,"detail.expires":`Expira`,"detail.area":`Area`,"detail.distance":`Distancia`,"detail.area_more":`y {count} áreas más`,"detail.area_fewer":`Mostrar menos`,"detail.geometry_with_location":`{area}, con tu ubicación marcada`,"detail.source":`Fuente`,"detail.description":`Descripcion`,"detail.instructions":`Instrucciones`,"progress.start":`Inicio`,"progress.now":`Ahora`,"progress.end":`Fin`,"progress.ongoing":`En curso`,"progress.expires_in_label":`Expira en`,"progress.starts_in_label":`Comienza en`,"progress.tbd":`Pend.`,"progress.na":`N/D`,"progress.expired_label":`Expirada`,"progress.compact_active":`por {time}`,"progress.compact_prep":`en {time}`,"progress.compact_ongoing":`en curso`,"progress.compact_expired":`expiró hace {time}`,"timeline.clipped_start":`Comenzó antes de esta ventana`,"timeline.clipped_end":`Continúa después de esta ventana`,"time.just_now":`ahora mismo`,"time.in_less_than_1m":`en <1m`,"time.minutes_ago":`hace {m}m`,"time.in_minutes":`en {m}m`,"time.hours_ago":`hace {dur}`,"time.in_hours":`en {dur}`,"time.days_ago":`hace {d}d`,"time.in_days":`en {d}d`,"badge.severity_extreme":`Extrema`,"badge.severity_severe":`Grave`,"badge.severity_moderate":`Moderada`,"badge.severity_minor":`Menor`,"badge.severity_unknown":`Desconocida`,"badge.certainty_observed":`Observada`,"badge.certainty_likely":`Probable`,"badge.certainty_possible":`Posible`,"badge.certainty_unlikely":`Improbable`,"badge.certainty_unknown":`Desconocida`},it:{"card.no_alerts":`Nessuna allerta attiva.`,"card.sources_unavailable_named":`{name} non disponibile`,"card.sources_unavailable_count":`{count} fonti non disponibili`,"card.sources_unavailable_one":`Una fonte non è disponibile`,"card.preview":`Dati di esempio`,"card.read_details":`Leggi dettagli`,"card.open_source":`Apri fonte {provider}`,"card.zones_count":`{count} zone`,"card.zone_count_singular":`{count} zona`,"card.dismiss":`Ignora`,"card.dismissed_toast":`Ignorata: {event}`,"card.dismissed_toast_undo":`Annulla`,"card.close":`Chiudi`,"detail.issued":`Emessa`,"detail.onset":`Inizio`,"detail.expires":`Scadenza`,"detail.area":`Area`,"detail.distance":`Distanza`,"detail.area_more":`e altre {count} aree`,"detail.area_fewer":`Mostra meno`,"detail.geometry_with_location":`{area}, con la tua posizione indicata`,"detail.source":`Fonte`,"detail.description":`Descrizione`,"detail.instructions":`Istruzioni`,"progress.start":`Inizio`,"progress.now":`Ora`,"progress.end":`Fine`,"progress.ongoing":`In corso`,"progress.expires_in_label":`Scade tra`,"progress.starts_in_label":`Inizia tra`,"progress.tbd":`N.D.`,"progress.na":`N/D`,"progress.expired_label":`Scaduta`,"progress.compact_active":`per {time}`,"progress.compact_prep":`tra {time}`,"progress.compact_ongoing":`in corso`,"progress.compact_expired":`scaduta {time} fa`,"timeline.clipped_start":`Iniziata prima di questa finestra`,"timeline.clipped_end":`Prosegue oltre questa finestra`,"time.just_now":`proprio ora`,"time.in_less_than_1m":`in <1m`,"time.minutes_ago":`{m}m fa`,"time.in_minutes":`in {m}m`,"time.hours_ago":`{dur} fa`,"time.in_hours":`in {dur}`,"time.days_ago":`{d}g fa`,"time.in_days":`in {d}g`,"badge.severity_extreme":`Estrema`,"badge.severity_severe":`Grave`,"badge.severity_moderate":`Moderata`,"badge.severity_minor":`Lieve`,"badge.severity_unknown":`Sconosciuta`,"badge.certainty_observed":`Osservata`,"badge.certainty_likely":`Probabile`,"badge.certainty_possible":`Possibile`,"badge.certainty_unlikely":`Improbabile`,"badge.certainty_unknown":`Sconosciuta`},de:{"card.no_alerts":`Keine aktiven Warnungen.`,"card.sources_unavailable_named":`{name} nicht verfügbar`,"card.sources_unavailable_count":`{count} Quellen nicht verfügbar`,"card.sources_unavailable_one":`Eine Quelle ist nicht verfügbar`,"card.preview":`Beispieldaten`,"card.read_details":`Details lesen`,"card.open_source":`{provider}-Quelle öffnen`,"card.zones_count":`{count} Zonen`,"card.zone_count_singular":`{count} Zone`,"card.dismiss":`Ausblenden`,"card.dismissed_toast":`Ausgeblendet: {event}`,"card.dismissed_toast_undo":`Rückgängig`,"card.close":`Schließen`,"detail.issued":`Ausgegeben`,"detail.onset":`Beginn`,"detail.expires":`Ablauf`,"detail.area":`Gebiet`,"detail.distance":`Entfernung`,"detail.area_more":`und {count} weitere Gebiete`,"detail.area_fewer":`Weniger anzeigen`,"detail.geometry_with_location":`{area}, mit markiertem eigenen Standort`,"detail.source":`Quelle`,"detail.description":`Beschreibung`,"detail.instructions":`Hinweise`,"progress.start":`Start`,"progress.now":`Jetzt`,"progress.end":`Ende`,"progress.ongoing":`Laufend`,"progress.expires_in_label":`Endet in`,"progress.starts_in_label":`Beginnt in`,"progress.tbd":`Offen`,"progress.na":`K. A.`,"progress.expired_label":`Abgelaufen`,"progress.compact_active":`für {time}`,"progress.compact_prep":`in {time}`,"progress.compact_ongoing":`laufend`,"progress.compact_expired":`vor {time} abgelaufen`,"timeline.clipped_start":`Hat vor diesem Zeitfenster begonnen`,"timeline.clipped_end":`Geht über dieses Zeitfenster hinaus`,"time.just_now":`gerade eben`,"time.in_less_than_1m":`in <1 Min`,"time.minutes_ago":`vor {m} Min`,"time.in_minutes":`in {m} Min`,"time.hours_ago":`vor {dur}`,"time.in_hours":`in {dur}`,"time.days_ago":`vor {d} T`,"time.in_days":`in {d} T`,"badge.severity_extreme":`Extrem`,"badge.severity_severe":`Schwer`,"badge.severity_moderate":`Mäßig`,"badge.severity_minor":`Gering`,"badge.severity_unknown":`Unbekannt`,"badge.certainty_observed":`Beobachtet`,"badge.certainty_likely":`Wahrscheinlich`,"badge.certainty_possible":`Möglich`,"badge.certainty_unlikely":`Unwahrscheinlich`,"badge.certainty_unknown":`Unbekannt`},nl:{"card.no_alerts":`Geen actieve alerts.`,"card.sources_unavailable_named":`{name} niet beschikbaar`,"card.sources_unavailable_count":`{count} bronnen niet beschikbaar`,"card.sources_unavailable_one":`Een bron is niet beschikbaar`,"card.preview":`Voorbeeld Data`,"card.read_details":`Meer Details`,"card.open_source":`Open bron van {provider}`,"card.zones_count":`{count} zones`,"card.zone_count_singular":`{count} zone`,"card.dismiss":`Negeren`,"card.dismissed_toast":`Genegeerd: {event}`,"card.dismissed_toast_undo":`Maak ongedaan`,"card.close":`Sluiten`,"detail.issued":`Uitgegeven`,"detail.onset":`Begin`,"detail.expires":`Verloopt`,"detail.area":`Gebied`,"detail.distance":`Afstand`,"detail.area_more":`en {count} andere gebieden`,"detail.area_fewer":`Minder tonen`,"detail.geometry_with_location":`{area}, met je locatie gemarkeerd`,"detail.source":`Bron`,"detail.description":`Beschrijving`,"detail.instructions":`Instructies`,"progress.start":`Gestart`,"progress.now":`Nu`,"progress.end":`Einde`,"progress.ongoing":`Lopend`,"progress.expires_in_label":`Verloopt over`,"progress.starts_in_label":`Begint over`,"progress.tbd":`N.t.b.`,"progress.na":`N/A`,"progress.expired_label":`Verlopen`,"progress.compact_active":`Gedurende {time}`,"progress.compact_prep":`over {time}`,"progress.compact_ongoing":`lopend`,"progress.compact_expired":`{time} geleden verlopen`,"timeline.clipped_start":`Begonnen vóór dit venster`,"timeline.clipped_end":`Loopt door na dit venster`,"time.just_now":`zojuist`,"time.in_less_than_1m":`binnen 1m`,"time.minutes_ago":`{m}m geleden`,"time.in_minutes":`over {m}m`,"time.hours_ago":`{dur} geleden`,"time.in_hours":`over {dur}`,"time.days_ago":`{d}d geleden`,"time.in_days":`over {d}d`,"badge.severity_extreme":`Extreem`,"badge.severity_severe":`Ernstig`,"badge.severity_moderate":`Matig`,"badge.severity_minor":`Licht`,"badge.severity_unknown":`Onbekend`,"badge.certainty_observed":`Waargenomen`,"badge.certainty_likely":`Waarschijnlijk`,"badge.certainty_possible":`Mogelijk`,"badge.certainty_unlikely":`Onwaarschijnlijk`,"badge.certainty_unknown":`Onbekend`},pl:{"card.no_alerts":`Brak aktywnych alertów.`,"card.sources_unavailable_named":`{name} niedostępne`,"card.sources_unavailable_count":`Niedostępne źródła: {count}`,"card.sources_unavailable_one":`Źródło jest niedostępne`,"card.preview":`Przykładowe dane`,"card.read_details":`Pokaż szczegóły`,"card.open_source":`Otwórz źródło {provider}`,"card.zones_count":`Strefy: {count}`,"card.zone_count_singular":`{count} strefa`,"card.dismiss":`Odrzuć`,"card.dismissed_toast":`Odrzucono: {event}`,"card.dismissed_toast_undo":`Cofnij`,"card.close":`Zamknij`,"detail.issued":`Wydano`,"detail.onset":`Początek`,"detail.expires":`Wygasa`,"detail.area":`Obszar`,"detail.distance":`Odległość`,"detail.area_more":`i kolejne obszary: {count}`,"detail.area_fewer":`Pokaż mniej`,"detail.geometry_with_location":`{area}, z zaznaczoną Twoją lokalizacją`,"detail.source":`Źródło`,"detail.description":`Opis`,"detail.instructions":`Instrukcje`,"progress.start":`Start`,"progress.now":`Teraz`,"progress.end":`Koniec`,"progress.ongoing":`Trwa`,"progress.expires_in_label":`Wygasa za`,"progress.starts_in_label":`Zaczyna się za`,"progress.tbd":`Do ustalenia`,"progress.na":`N/D`,"progress.expired_label":`Wygasło`,"progress.compact_active":`przez {time}`,"progress.compact_prep":`za {time}`,"progress.compact_ongoing":`trwa`,"progress.compact_expired":`wygasło {time} temu`,"timeline.clipped_start":`Rozpoczęte przed tym oknem`,"timeline.clipped_end":`Trwa dalej poza tym oknem`,"time.just_now":`przed chwilą`,"time.in_less_than_1m":`za <1m`,"time.minutes_ago":`{m}m temu`,"time.in_minutes":`za {m}m`,"time.hours_ago":`{dur} temu`,"time.in_hours":`za {dur}`,"time.days_ago":`{d}d temu`,"time.in_days":`za {d}d`,"badge.severity_extreme":`Ekstremalne`,"badge.severity_severe":`Poważne`,"badge.severity_moderate":`Umiarkowane`,"badge.severity_minor":`Niewielkie`,"badge.severity_unknown":`Nieznane`,"badge.certainty_observed":`Zaobserwowane`,"badge.certainty_likely":`Prawdopodobne`,"badge.certainty_possible":`Możliwe`,"badge.certainty_unlikely":`Mało prawdopodobne`,"badge.certainty_unknown":`Nieznane`},sr:{"card.no_alerts":`Нема активних упозорења.`,"card.sources_unavailable_named":`{name} је недоступан`,"card.sources_unavailable_count":`{count} извора је недоступно`,"card.sources_unavailable_one":`Извор је недоступан`,"card.preview":`Пример података`,"card.read_details":`Прочитај детаље`,"card.open_source":`Отвори извор ({provider})`,"card.zones_count":`{count} зона`,"card.zone_count_singular":`{count} зона`,"card.dismiss":`Затвори`,"card.dismissed_toast":`Затворено: {event}`,"card.dismissed_toast_undo":`Опозови`,"card.close":`Затвори`,"detail.issued":`Издато`,"detail.onset":`Почетак`,"detail.expires":`Истиче`,"detail.area":`Област`,"detail.distance":`Удаљеност`,"detail.area_more":`и још области: {count}`,"detail.area_fewer":`Прикажи мање`,"detail.geometry_with_location":`{area}, са означеном вашом локацијом`,"detail.source":`Извор`,"detail.description":`Опис`,"detail.instructions":`Упутства`,"progress.start":`Почетак`,"progress.now":`Сада`,"progress.end":`Крај`,"progress.ongoing":`У току`,"progress.expires_in_label":`Истиче за`,"progress.starts_in_label":`Почиње за`,"progress.tbd":`Неодређено`,"progress.na":`N/A`,"progress.expired_label":`Истекло`,"progress.compact_active":`још {time}`,"progress.compact_prep":`за {time}`,"progress.compact_ongoing":`у току`,"progress.compact_expired":`истекло пре {time}`,"timeline.clipped_start":`Почело пре овог прозора`,"timeline.clipped_end":`Наставља се после овог прозора`,"time.just_now":`управо сада`,"time.in_less_than_1m":`за <1 мин`,"time.minutes_ago":`пре {m} мин`,"time.in_minutes":`за {m} мин`,"time.hours_ago":`пре {dur}`,"time.in_hours":`за {dur}`,"time.days_ago":`пре {d} д`,"time.in_days":`за {d} д`,"badge.severity_extreme":`Екстремно`,"badge.severity_severe":`Озбиљно`,"badge.severity_moderate":`Умерено`,"badge.severity_minor":`Мање`,"badge.severity_unknown":`Непознато`,"badge.certainty_observed":`Осмотрено`,"badge.certainty_likely":`Вероватно`,"badge.certainty_possible":`Могуће`,"badge.certainty_unlikely":`Мало вероватно`,"badge.certainty_unknown":`Непознато`},"sr-Latn":{"card.no_alerts":`Nema aktivnih upozorenja.`,"card.sources_unavailable_named":`{name} je nedostupan`,"card.sources_unavailable_count":`{count} izvora je nedostupno`,"card.sources_unavailable_one":`Izvor je nedostupan`,"card.preview":`Primer podataka`,"card.read_details":`Pročitaj detalje`,"card.open_source":`Otvori izvor ({provider})`,"card.zones_count":`{count} zona`,"card.zone_count_singular":`{count} zona`,"card.dismiss":`Zatvori`,"card.dismissed_toast":`Zatvoreno: {event}`,"card.dismissed_toast_undo":`Opozovi`,"card.close":`Zatvori`,"detail.issued":`Izdato`,"detail.onset":`Početak`,"detail.expires":`Ističe`,"detail.area":`Oblast`,"detail.distance":`Udaljenost`,"detail.area_more":`i još oblasti: {count}`,"detail.area_fewer":`Prikaži manje`,"detail.geometry_with_location":`{area}, sa označenom vašom lokacijom`,"detail.source":`Izvor`,"detail.description":`Opis`,"detail.instructions":`Uputstva`,"progress.start":`Početak`,"progress.now":`Sada`,"progress.end":`Kraj`,"progress.ongoing":`U toku`,"progress.expires_in_label":`Ističe za`,"progress.starts_in_label":`Počinje za`,"progress.tbd":`Neodređeno`,"progress.na":`N/A`,"progress.expired_label":`Isteklo`,"progress.compact_active":`još {time}`,"progress.compact_prep":`za {time}`,"progress.compact_ongoing":`u toku`,"progress.compact_expired":`isteklo pre {time}`,"timeline.clipped_start":`Počelo pre ovog prozora`,"timeline.clipped_end":`Nastavlja se posle ovog prozora`,"time.just_now":`upravo sada`,"time.in_less_than_1m":`za <1min`,"time.minutes_ago":`pre {m}min`,"time.in_minutes":`za {m}min`,"time.hours_ago":`pre {dur}`,"time.in_hours":`za {dur}`,"time.days_ago":`pre {d}d`,"time.in_days":`za {d}d`,"badge.severity_extreme":`Ekstremno`,"badge.severity_severe":`Ozbiljno`,"badge.severity_moderate":`Umereno`,"badge.severity_minor":`Manje`,"badge.severity_unknown":`Nepoznato`,"badge.certainty_observed":`Osmotreno`,"badge.certainty_likely":`Verovatno`,"badge.certainty_possible":`Moguće`,"badge.certainty_unlikely":`Malo verovatno`,"badge.certainty_unknown":`Nepoznato`},"zh-Hans":{"card.no_alerts":`无活跃警报。`,"card.sources_unavailable_named":`{name} 不可用`,"card.sources_unavailable_count":`{count} 个来源不可用`,"card.sources_unavailable_one":`一个来源不可用`,"card.preview":`示例数据`,"card.read_details":`查看详情`,"card.open_source":`打开 {provider} 来源`,"card.zones_count":`{count} 个区域`,"card.zone_count_singular":`{count} 个区域`,"card.dismiss":`忽略`,"card.dismissed_toast":`已忽略：{event}`,"card.dismissed_toast_undo":`撤销`,"card.close":`关闭`,"detail.issued":`发布时间`,"detail.onset":`开始时间`,"detail.expires":`过期时间`,"detail.area":`区域`,"detail.distance":`距离`,"detail.area_more":`及另外 {count} 个区域`,"detail.area_fewer":`收起`,"detail.geometry_with_location":`{area}，已标出您的位置`,"detail.source":`来源`,"detail.description":`描述`,"detail.instructions":`说明`,"progress.start":`开始`,"progress.now":`现在`,"progress.end":`结束`,"progress.ongoing":`进行中`,"progress.expires_in_label":`将于以下时间后过期`,"progress.starts_in_label":`将于以下时间后开始`,"progress.tbd":`待定`,"progress.na":`不适用`,"progress.expired_label":`已过期`,"progress.compact_active":`持续 {time}`,"progress.compact_prep":`{time} 后开始`,"progress.compact_ongoing":`进行中`,"progress.compact_expired":`已于 {time} 前过期`,"timeline.clipped_start":`开始于此时间窗口之前`,"timeline.clipped_end":`持续到此时间窗口之后`,"time.just_now":`刚刚`,"time.in_less_than_1m":`1分钟内`,"time.minutes_ago":`{m} 分钟前`,"time.in_minutes":`{m} 分钟后`,"time.hours_ago":`{dur} 前`,"time.in_hours":`{dur} 后`,"time.days_ago":`{d} 天前`,"time.in_days":`{d} 天后`,"badge.severity_extreme":`极端`,"badge.severity_severe":`严重`,"badge.severity_moderate":`中度`,"badge.severity_minor":`轻微`,"badge.severity_unknown":`未知`,"badge.certainty_observed":`已观测`,"badge.certainty_likely":`很可能`,"badge.certainty_possible":`可能`,"badge.certainty_unlikely":`不太可能`,"badge.certainty_unknown":`未知`},"pt-BR":{"card.no_alerts":`Nenhum alerta ativo.`,"card.sources_unavailable_named":`{name} indisponível`,"card.sources_unavailable_count":`{count} fontes indisponíveis`,"card.sources_unavailable_one":`Uma fonte está indisponível`,"card.preview":`Dados de exemplo`,"card.read_details":`Ver detalhes`,"card.open_source":`Abrir fonte {provider}`,"card.zones_count":`{count} zonas`,"card.zone_count_singular":`{count} zona`,"card.dismiss":`Dispensar`,"card.dismissed_toast":`Dispensado: {event}`,"card.dismissed_toast_undo":`Desfazer`,"card.close":`Fechar`,"card.editor_missing":`O editor visual não carregou. Copie {file} para a mesma pasta do arquivo do card ou edite este card em YAML.`,"detail.issued":`Emitido`,"detail.onset":`Início`,"detail.expires":`Expira`,"detail.area":`Área`,"detail.distance":`Distância`,"detail.area_more":`e mais {count} áreas`,"detail.area_fewer":`Mostrar menos`,"detail.geometry_with_location":`{area}, com sua localização marcada`,"detail.source":`Fonte`,"detail.description":`Descrição`,"detail.instructions":`Instruções`,"progress.start":`Início`,"progress.now":`Agora`,"progress.end":`Fim`,"progress.ongoing":`Em andamento`,"progress.expires_in_label":`Expira em`,"progress.starts_in_label":`Começa em`,"progress.tbd":`A definir`,"progress.na":`N/D`,"progress.expired_label":`Expirado`,"progress.compact_active":`por {time}`,"progress.compact_prep":`em {time}`,"progress.compact_ongoing":`em andamento`,"progress.compact_expired":`expirou há {time}`,"timeline.clipped_start":`Começou antes desta janela`,"timeline.clipped_end":`Continua além desta janela`,"time.just_now":`agora mesmo`,"time.in_less_than_1m":`em <1 min`,"time.minutes_ago":`há {m} min`,"time.in_minutes":`em {m} min`,"time.hours_ago":`há {dur}`,"time.in_hours":`em {dur}`,"time.days_ago":`há {d} d`,"time.in_days":`em {d} d`,"badge.severity_extreme":`Extremo`,"badge.severity_severe":`Severo`,"badge.severity_moderate":`Moderado`,"badge.severity_minor":`Menor`,"badge.severity_unknown":`Desconhecido`,"badge.certainty_observed":`Observado`,"badge.certainty_likely":`Provável`,"badge.certainty_possible":`Possível`,"badge.certainty_unlikely":`Improvável`,"badge.certainty_unknown":`Desconhecido`}};function Rn(e){var t,n,r,i;let a=e.toLowerCase(),o=(t=a.split(`-`)[0])==null?a:t,s=(n=(r=Ln[e])==null?Ln[a]:r)==null?Ln[o]:n;if(s)return s;let c=Object.keys(Ln).find(e=>e.toLowerCase().split(`-`)[0]===o);return(i=c?Ln[c]:void 0)==null?In:i}function W(e,t,n){var r,i;let a=(r=(i=Rn(t)[e])==null?In[e]:i)==null?e:r;if(n)for(let[e,t]of Object.entries(n))a=a.split(`{${e}}`).join(String(t));return a}const zn={"tsunami warning":{hex:`#FD6347`,rgb:`253, 99, 71`,crLight:2.978,crDark:5.714},"tornado warning":{hex:`#FF0000`,rgb:`255, 0, 0`,crLight:3.998,crDark:4.255},"extreme wind warning":{hex:`#FF8C00`,rgb:`255, 140, 0`,crLight:2.332,crDark:7.295},"severe thunderstorm warning":{hex:`#FFA500`,rgb:`255, 165, 0`,crLight:1.975,crDark:8.616},"flash flood warning":{hex:`#8B0000`,rgb:`139, 0, 0`,crLight:10.011,crDark:1.7},"flash flood statement":{hex:`#8B0000`,rgb:`139, 0, 0`,crLight:10.011,crDark:1.7},"severe weather statement":{hex:`#00FFFF`,rgb:`0, 255, 255`,crLight:1.254,crDark:13.57},"shelter in place warning":{hex:`#FA8072`,rgb:`250, 128, 114`,crLight:2.501,crDark:6.802},"evacuation immediate":{hex:`#7FFF00`,rgb:`127, 255, 0`,crLight:1.296,crDark:13.131},"civil danger warning":{hex:`#FFB6C1`,rgb:`255, 182, 193`,crLight:1.652,crDark:10.301},"nuclear power plant warning":{hex:`#4B0082`,rgb:`75, 0, 130`,crLight:12.951,crDark:1.314},"radiological hazard warning":{hex:`#4B0082`,rgb:`75, 0, 130`,crLight:12.951,crDark:1.314},"hazardous materials warning":{hex:`#4B0082`,rgb:`75, 0, 130`,crLight:12.951,crDark:1.314},"fire warning":{hex:`#A0522D`,rgb:`160, 82, 45`,crLight:5.616,crDark:3.03},"civil emergency message":{hex:`#FFB6C1`,rgb:`255, 182, 193`,crLight:1.652,crDark:10.301},"law enforcement warning":{hex:`#C0C0C0`,rgb:`192, 192, 192`,crLight:1.819,crDark:9.352},"storm surge warning":{hex:`#B524F7`,rgb:`181, 36, 247`,crLight:4.605,crDark:3.695},"hurricane force wind warning":{hex:`#CD5C5C`,rgb:`205, 92, 92`,crLight:3.976,crDark:4.279},"hurricane warning":{hex:`#DC143C`,rgb:`220, 20, 60`,crLight:4.99,crDark:3.41},"typhoon warning":{hex:`#DC143C`,rgb:`220, 20, 60`,crLight:4.99,crDark:3.41},"special marine warning":{hex:`#FFA500`,rgb:`255, 165, 0`,crLight:1.975,crDark:8.616},"blizzard warning":{hex:`#FF4500`,rgb:`255, 69, 0`,crLight:3.441,crDark:4.945},"snow squall warning":{hex:`#C71585`,rgb:`199, 21, 133`,crLight:5.42,crDark:3.139},"ice storm warning":{hex:`#8B008B`,rgb:`139, 0, 139`,crLight:8.5,crDark:2.002},"heavy freezing spray warning":{hex:`#00BFFF`,rgb:`0, 191, 255`,crLight:2.122,crDark:8.018},"winter storm warning":{hex:`#FF69B4`,rgb:`255, 105, 180`,crLight:2.648,crDark:6.426},"lake effect snow warning":{hex:`#008B8B`,rgb:`0, 139, 139`,crLight:4.145,crDark:4.104},"dust storm warning":{hex:`#FFE4C4`,rgb:`255, 228, 196`,crLight:1.225,crDark:13.893},"blowing dust warning":{hex:`#FFE4C4`,rgb:`255, 228, 196`,crLight:1.225,crDark:13.893},"high wind warning":{hex:`#DAA520`,rgb:`218, 165, 32`,crLight:2.238,crDark:7.603},"tropical storm warning":{hex:`#B22222`,rgb:`178, 34, 34`,crLight:6.677,crDark:2.548},"storm warning":{hex:`#9400D3`,rgb:`148, 0, 211`,crLight:6.563,crDark:2.593},"tsunami advisory":{hex:`#D2691E`,rgb:`210, 105, 30`,crLight:3.633,crDark:4.683},"tsunami watch":{hex:`#FF00FF`,rgb:`255, 0, 255`,crLight:3.136,crDark:5.425},"avalanche warning":{hex:`#1E90FF`,rgb:`30, 144, 255`,crLight:3.236,crDark:5.257},"earthquake warning":{hex:`#8B4513`,rgb:`139, 69, 19`,crLight:7.098,crDark:2.397},"volcano warning":{hex:`#2F4F4F`,rgb:`47, 79, 79`,crLight:8.928,crDark:1.906},"ashfall warning":{hex:`#A9A9A9`,rgb:`169, 169, 169`,crLight:2.35,crDark:7.239},"flood warning":{hex:`#00FF00`,rgb:`0, 255, 0`,crLight:1.372,crDark:12.4},"coastal flood warning":{hex:`#228B22`,rgb:`34, 139, 34`,crLight:4.389,crDark:3.876},"lakeshore flood warning":{hex:`#228B22`,rgb:`34, 139, 34`,crLight:4.389,crDark:3.876},"ashfall advisory":{hex:`#696969`,rgb:`105, 105, 105`,crLight:5.49,crDark:3.099},"high surf warning":{hex:`#228B22`,rgb:`34, 139, 34`,crLight:4.389,crDark:3.876},"extreme heat warning":{hex:`#C71585`,rgb:`199, 21, 133`,crLight:5.42,crDark:3.139},"tornado watch":{hex:`#FFFF00`,rgb:`255, 255, 0`,crLight:1.074,crDark:15.845},"severe thunderstorm watch":{hex:`#DB7093`,rgb:`219, 112, 147`,crLight:3.111,crDark:5.47},"flash flood watch":{hex:`#2E8B57`,rgb:`46, 139, 87`,crLight:4.245,crDark:4.008},"gale warning":{hex:`#DDA0DD`,rgb:`221, 160, 221`,crLight:2.07,crDark:8.221},"flood statement":{hex:`#00FF00`,rgb:`0, 255, 0`,crLight:1.372,crDark:12.4},"extreme cold warning":{hex:`#0000FF`,rgb:`0, 0, 255`,crLight:8.592,crDark:1.98},"freeze warning":{hex:`#483D8B`,rgb:`72, 61, 139`,crLight:9.068,crDark:1.876},"red flag warning":{hex:`#FF1493`,rgb:`255, 20, 147`,crLight:3.637,crDark:4.678},"storm surge watch":{hex:`#DB7FF7`,rgb:`219, 127, 247`,crLight:2.503,crDark:6.798},"hurricane watch":{hex:`#FF00FF`,rgb:`255, 0, 255`,crLight:3.136,crDark:5.425},"hurricane force wind watch":{hex:`#9932CC`,rgb:`153, 50, 204`,crLight:5.702,crDark:2.984},"typhoon watch":{hex:`#FF00FF`,rgb:`255, 0, 255`,crLight:3.136,crDark:5.425},"tropical storm watch":{hex:`#F08080`,rgb:`240, 128, 128`,crLight:2.591,crDark:6.566},"storm watch":{hex:`#FFE4B5`,rgb:`255, 228, 181`,crLight:1.234,crDark:13.787},"tropical cyclone local statement":{hex:`#FFE4B5`,rgb:`255, 228, 181`,crLight:1.234,crDark:13.787},"winter weather advisory":{hex:`#7B68EE`,rgb:`123, 104, 238`,crLight:4.153,crDark:4.097},"avalanche advisory":{hex:`#CD853F`,rgb:`205, 133, 63`,crLight:2.99,crDark:5.69},"cold weather advisory":{hex:`#AFEEEE`,rgb:`175, 238, 238`,crLight:1.289,crDark:13.196},"heat advisory":{hex:`#FF7F50`,rgb:`255, 127, 80`,crLight:2.499,crDark:6.809},"flood advisory":{hex:`#00FF7F`,rgb:`0, 255, 127`,crLight:1.345,crDark:12.648},"coastal flood advisory":{hex:`#7CFC00`,rgb:`124, 252, 0`,crLight:1.331,crDark:12.786},"lakeshore flood advisory":{hex:`#7CFC00`,rgb:`124, 252, 0`,crLight:1.331,crDark:12.786},"high surf advisory":{hex:`#BA55D3`,rgb:`186, 85, 211`,crLight:3.942,crDark:4.317},"dense fog advisory":{hex:`#708090`,rgb:`112, 128, 144`,crLight:4.055,crDark:4.196},"dense smoke advisory":{hex:`#F0E68C`,rgb:`240, 230, 140`,crLight:1.28,crDark:13.29},"small craft advisory":{hex:`#D8BFD8`,rgb:`216, 191, 216`,crLight:1.699,crDark:10.017},"brisk wind advisory":{hex:`#D8BFD8`,rgb:`216, 191, 216`,crLight:1.699,crDark:10.017},"hazardous seas warning":{hex:`#D8BFD8`,rgb:`216, 191, 216`,crLight:1.699,crDark:10.017},"dust advisory":{hex:`#BDB76B`,rgb:`189, 183, 107`,crLight:2.069,crDark:8.223},"blowing dust advisory":{hex:`#BDB76B`,rgb:`189, 183, 107`,crLight:2.069,crDark:8.223},"lake wind advisory":{hex:`#D2B48C`,rgb:`210, 180, 140`,crLight:1.972,crDark:8.627},"wind advisory":{hex:`#D2B48C`,rgb:`210, 180, 140`,crLight:1.972,crDark:8.627},"frost advisory":{hex:`#6495ED`,rgb:`100, 149, 237`,crLight:2.973,crDark:5.723},"freezing fog advisory":{hex:`#008080`,rgb:`0, 128, 128`,crLight:4.773,crDark:3.564},"freezing spray advisory":{hex:`#00BFFF`,rgb:`0, 191, 255`,crLight:2.122,crDark:8.018},"low water advisory":{hex:`#A52A2A`,rgb:`165, 42, 42`,crLight:7.084,crDark:2.402},"local area emergency":{hex:`#C0C0C0`,rgb:`192, 192, 192`,crLight:1.819,crDark:9.352},"winter storm watch":{hex:`#4682B4`,rgb:`70, 130, 180`,crLight:4.108,crDark:4.142},"rip current statement":{hex:`#40E0D0`,rgb:`64, 224, 208`,crLight:1.642,crDark:10.364},"beach hazards statement":{hex:`#40E0D0`,rgb:`64, 224, 208`,crLight:1.642,crDark:10.364},"gale watch":{hex:`#FFC0CB`,rgb:`255, 192, 203`,crLight:1.538,crDark:11.063},"avalanche watch":{hex:`#F4A460`,rgb:`244, 164, 96`,crLight:2.034,crDark:8.366},"hazardous seas watch":{hex:`#483D8B`,rgb:`72, 61, 139`,crLight:9.068,crDark:1.876},"heavy freezing spray watch":{hex:`#BC8F8F`,rgb:`188, 143, 143`,crLight:2.814,crDark:6.047},"flood watch":{hex:`#2E8B57`,rgb:`46, 139, 87`,crLight:4.245,crDark:4.008},"coastal flood watch":{hex:`#66CDAA`,rgb:`102, 205, 170`,crLight:1.931,crDark:8.814},"lakeshore flood watch":{hex:`#66CDAA`,rgb:`102, 205, 170`,crLight:1.931,crDark:8.814},"high wind watch":{hex:`#B8860B`,rgb:`184, 134, 11`,crLight:3.254,crDark:5.228},"extreme heat watch":{hex:`#800000`,rgb:`128, 0, 0`,crLight:10.95,crDark:1.554},"extreme cold watch":{hex:`#5F9EA0`,rgb:`95, 158, 160`,crLight:3.05,crDark:5.578},"freeze watch":{hex:`#00FFFF`,rgb:`0, 255, 255`,crLight:1.254,crDark:13.57},"fire weather watch":{hex:`#FFDEAD`,rgb:`255, 222, 173`,crLight:1.288,crDark:13.21},"extreme fire danger":{hex:`#E9967A`,rgb:`233, 150, 122`,crLight:2.306,crDark:7.38},"911 telephone outage":{hex:`#C0C0C0`,rgb:`192, 192, 192`,crLight:1.819,crDark:9.352},"coastal flood statement":{hex:`#6B8E23`,rgb:`107, 142, 35`,crLight:3.805,crDark:4.471},"lakeshore flood statement":{hex:`#6B8E23`,rgb:`107, 142, 35`,crLight:3.805,crDark:4.471},"special weather statement":{hex:`#FFE4B5`,rgb:`255, 228, 181`,crLight:1.234,crDark:13.787},"marine weather statement":{hex:`#FFDAB9`,rgb:`255, 218, 185`,crLight:1.314,crDark:12.948},"air quality alert":{hex:`#808080`,rgb:`128, 128, 128`,crLight:3.949,crDark:4.308},"air stagnation advisory":{hex:`#808080`,rgb:`128, 128, 128`,crLight:3.949,crDark:4.308},"hazardous weather outlook":{hex:`#EEE8AA`,rgb:`238, 232, 170`,crLight:1.253,crDark:13.578},"hydrologic outlook":{hex:`#90EE90`,rgb:`144, 238, 144`,crLight:1.417,crDark:12.006},"short term forecast":{hex:`#98FB98`,rgb:`152, 251, 152`,crLight:1.266,crDark:13.439},"administrative message":{hex:`#C0C0C0`,rgb:`192, 192, 192`,crLight:1.819,crDark:9.352},test:{hex:`#F0FFFF`,rgb:`240, 255, 255`,crLight:1.027,crDark:16.572},"child abduction emergency":{hex:`#FFFFFF`,rgb:`255, 255, 255`,crLight:1,crDark:17.015},"blue alert":{hex:`#FFFFFF`,rgb:`255, 255, 255`,crLight:1,crDark:17.015}},Bn=[`a`,`b`,`br`,`em`,`i`,`li`,`ol`,`p`,`strong`,`ul`];Fn.addHook(`afterSanitizeAttributes`,e=>{e.tagName===`A`&&(e.setAttribute(`target`,`_blank`),e.setAttribute(`rel`,`noopener noreferrer`))});function Vn(e){return e?Fn.sanitize(e,{ALLOWED_TAGS:Bn,ALLOWED_ATTR:[`href`]}):``}const Hn=[[[`tornado`],`mdi:weather-tornado`],[[`tsunami`],`mdi:tsunami`],[[`hurricane`,`tropical`,`typhoon`,`cyclone`],`mdi:weather-hurricane`],[[`thunderstorm`,`gewitter`],`mdi:weather-lightning`],[[`hail`,`hagel`],`mdi:weather-hail`],[[`flood`,`hydrologic`,`storm surge`,`hochwasser`],`mdi:home-flood`],[[`rain`,`shower`,`precipitation`,`starkregen`,`dauerregen`],`mdi:weather-pouring`],[[`snow`,`blizzard`,`winter`,`schnee`,`schneesturm`],`mdi:weather-snowy-heavy`],[[`sleet`],`mdi:weather-snowy-rainy`],[[`ice`,`freeze`,`frost`,`slippery`,`glätte`,`glatteis`],`mdi:snowflake`],[[`thaw`],`mdi:snowflake-melt`],[[`cold`,`chill`,`low temperature`,`kälte`],`mdi:thermometer-low`],[[`landslide`,`avalanche`,`lawine`],`mdi:landslide`],[[`earthquake`],`mdi:pulse`],[[`volcano`,`ashfall`,`vog`],`mdi:volcano`],[[`dust`,`sand`],`mdi:weather-dust`],[[`smoke`],`mdi:smoke`],[[`air quality`,`air stagnation`],`mdi:air-filter`],[[`fire`,`red flag`,`waldbrand`],`mdi:fire`],[[`heat`,`high temperature`,`hitze`],`mdi:weather-sunny-alert`],[[`drought`,`trockenheit`],`mdi:water-off`],[[`fog`,`nebel`],`mdi:weather-fog`],[[`sheep`,`grazier`],`mdi:weather-windy-variant`],[[`gale`,`squall`],`mdi:weather-windy`],[[`wind`,`sturm`,`orkan`,`böen`],`mdi:weather-windy`],[[`small craft`],`mdi:sail-boat`],[[`rip current`],`mdi:wave`],[[`surf`,`marine`,`coastal`,`seas`],`mdi:waves`]];function Un(e){let t=e.toLowerCase().replace(/[-/]/g,` `);for(let[e,n]of Hn)if(e.some(e=>t.includes(e)))return n;return`mdi:alert-circle-outline`}const Wn=[[[`likely`],`mdi:check-decagram`],[[`observed`],`mdi:eye-check`],[[`possible`,`unlikely`],`mdi:help-circle-outline`]];function Gn(e){let t=e.toLowerCase();for(let[e,n]of Wn)if(e.some(e=>t.includes(e)))return n;return`mdi:bullseye-arrow`}const Kn=[[[`tornado`],`#FF0000`],[[`hurricane`,`typhoon`,`tropical storm`],`#DC143C`],[[`flood`],`#228B22`],[[`blizzard`,`ice storm`],`#FF4500`],[[`snow`,`winter`],`#1E90FF`],[[`freeze`,`frost`,`ice`],`#6495ED`],[[`wind`],`#D2B48C`],[[`heat`],`#FF7F50`],[[`fire`,`red flag`],`#FF4500`],[[`fog`],`#708090`],[[`tsunami`],`#FD6347`]],qn=`#ffffff`,Jn=`#1c1c1e`,Yn={subtle:{text:2,progress:1.3},strict:{text:3,progress:2}},Xn=`subtle`;function Zn(e){return e==null?Xn:e}function Qn(e){let t=e.replace(`#`,``),n=parseInt(t.slice(0,2),16)/255,r=parseInt(t.slice(2,4),16)/255,i=parseInt(t.slice(4,6),16)/255,a=e=>e<=.04045?e/12.92:((e+.055)/1.055)**2.4;return .2126*a(n)+.7152*a(r)+.0722*a(i)}function $n(e,t){let n=Qn(e),r=Qn(t),i=Math.max(n,r),a=Math.min(n,r);return(i+.05)/(a+.05)}const er={boostLight:!1,boostDark:!1,progressBoostLight:!1,progressBoostDark:!1};function tr(e,t,n){if(n===`off`)return er;let{text:r,progress:i}=Yn[n];return{boostLight:e<r,boostDark:t<r,progressBoostLight:e<i,progressBoostDark:t<i}}function nr(e){let t=e.replace(`#`,``);return`${parseInt(t.slice(0,2),16)}, ${parseInt(t.slice(2,4),16)}, ${parseInt(t.slice(4,6),16)}`}function rr(e,t,n){return $n(e,t)>=1.9?t:n}function ir(e){return{light:rr(e,qn,`#1a1a1a`),dark:rr(e,Jn,`#f5f5f5`)}}function ar(e,t,n,r,i){let a=ir(e);return{color:e,rgb:t,textColorLight:a.light,textColorDark:a.dark,...tr(n,r,i)}}function or(e,t=Xn){let n=e.toLowerCase(),r=zn[n];if(r)return ar(r.hex,r.rgb,r.crLight,r.crDark,t);for(let[e,r]of Kn)if(e.some(e=>n.includes(e)))return ar(r,nr(r),$n(r,qn),$n(r,Jn),t)}const sr={extreme:`#D8001E`,severe:`#FF9900`,moderate:`#FFC800`,minor:`#88C840`},cr={red:sr.extreme,orange:sr.severe,yellow:sr.moderate,green:sr.minor};function lr(e){var t;if(typeof e!=`string`)return;let n=e.split(`;`);if(!(n.length<2))return cr[((t=n[1])==null?``:t).trim().toLowerCase()]}function ur(e,t=Xn){var n;let r=(n=sr[e])==null?`#808080`:n;return ar(r,nr(r),$n(r,qn),$n(r,Jn),t)}const dr={red:`#D10000`,orange:`#FF9500`,yellow:`#FFFF00`,grey:`#656565`},fr={extreme:dr.red,severe:dr.orange,moderate:dr.yellow,minor:dr.grey,unknown:dr.grey};function pr(e){var t;return(t=fr[e])==null?dr.grey:t}function mr(e,t=Xn){let n=pr(e);return ar(n,nr(n),$n(n,qn),$n(n,Jn),t)}const hr=/^#[0-9a-f]{6}$/;function gr(e,t=Xn){var n;let r=(n=e.colorHint)==null?void 0:n.trim().toLowerCase();if(r&&hr.test(r))return ar(r,nr(r),$n(r,qn),$n(r,Jn),t)}function _r(e){var t;return(t=e.providerColors)==null?e.colorTheme===`eccc`:t}function vr(e){return e.startsWith(`http://`)||e.startsWith(`https://`)?e:``}function G(e){if(!e||e===`None`||e.trim()===``)return 0;let t=new Date(e.trim());return isNaN(t.getTime())?0:t.getTime()/1e3}function yr(e,t,n,r){let i=Math.max(n,r);return i>e&&i<=t?0:i}function br(e,t,n,r){let i=e=>e*Math.PI/180,a=i(r-t),o=i(n-e),s=Math.sin(a/2)**2+Math.cos(i(t))*Math.cos(i(r))*Math.sin(o/2)**2;return 12742*Math.asin(Math.min(1,Math.sqrt(s)))}function xr(e,t){if(typeof e==`number`&&typeof t==`number`&&Number.isFinite(e)&&Number.isFinite(t)&&!(Math.abs(e)>90||Math.abs(t)>180))return[t,e]}function Sr(e,t){var n,r;if(e){if(t){var i;let n=(i=e.states)==null||(i=i[t])==null?void 0:i.attributes,r=xr(n==null?void 0:n.latitude,n==null?void 0:n.longitude);if(r)return r}return xr((n=e.config)==null?void 0:n.latitude,(r=e.config)==null?void 0:r.longitude)}}function Cr(e,t){return t===`mi`?Math.round(e/1.609344*100)/100:e}function wr(e){return e===`mi`?`mi`:`km`}function Tr(e,t,n){let r=Cr(e,t),i=+(r<10),a;try{a=Ar(n,{minimumFractionDigits:0,maximumFractionDigits:i}).format(r)}catch{a=r.toFixed(i)}return`${a} ${t}`}function Er(e,t=Date.now()/1e3){let n=e.sentTs,r=n>0?n:t,i=e.onsetTs;i===0&&(i=r);let a=i+3600,o=e.endsTs;o===0&&(o=a);let s=e.endsTs>0,c=t>=i,l=s&&t>=o,u,d,f,p;l?(u=i,d=o,f=o,p=`Expired`):c?(u=i,d=o,f=t,p=`Active`):(u=t,d=o,f=i,p=`Preparation`);let m=d-u,h=m>0?m:1,g=(f-u)/h*100,_=Math.max(0,Math.min(100,Math.round(g*10)/10)),v=Math.round((o-t)/3600*10)/10,ee=Math.round((i-t)/3600*10)/10,y=Math.round((i-t)/60);return{isActive:c,isExpired:l,phaseText:p,progressPct:_,remainingHours:v,onsetHours:ee,onsetMinutes:y,onsetTs:i,endsTs:o,sentTs:n,nowTs:t,hasEndTime:s}}const Dr=/* @__PURE__ */ new Map,Or=/* @__PURE__ */ new Map;function kr(e,t,n,r){let i=`${t==null?``:t}\u0000${JSON.stringify(n)}`,a=e.get(i);return a===void 0&&(a=r(),e.size>=128&&e.clear(),e.set(i,a)),a}function K(e,t){return kr(Dr,e,t,()=>new Intl.DateTimeFormat(e,t))}function Ar(e,t){return kr(Or,e,t,()=>new Intl.NumberFormat(e,t))}function jr(e){if(!e)return{locale:void 0};let t=e.language;return e.time_format===`12`?{locale:t,hour12:!0}:e.time_format===`24`?{locale:t,hour12:!1}:{locale:t}}function Mr(e,t,n){let r=K(`en-CA`,{year:`numeric`,month:`2-digit`,day:`2-digit`,timeZone:n});return r.format(e)===r.format(t)}function Nr(e,t){var n,r;return t!=null&&t.timeZone?(n=(r=K(t.language,{timeZoneName:`short`,timeZone:t.timeZone}).formatToParts(e).find(e=>e.type===`timeZoneName`))==null?void 0:r.value)==null?``:n:``}function Pr(e,t){var n,r,i,a,o,s;let c=t==null?void 0:t.language,l=t==null?void 0:t.date_format,u=t==null?void 0:t.timeZone;if(!l||l===`language`)return K(c,{timeZone:u}).format(e);let d=K(c,{day:`numeric`,month:`numeric`,year:`numeric`,timeZone:u}).formatToParts(e),f=(n=(r=d.find(e=>e.type===`day`))==null?void 0:r.value)==null?``:n,p=(i=(a=d.find(e=>e.type===`month`))==null?void 0:a.value)==null?``:i,m=(o=(s=d.find(e=>e.type===`year`))==null?void 0:s.value)==null?``:o;switch(l){case`DMY`:return`${f}/${p}/${m}`;case`MDY`:return`${p}/${f}/${m}`;case`YMD`:return`${m}/${p}/${f}`;default:return K(c,{timeZone:u}).format(e)}}function Fr(e,t,n){let r=jr(t),i={hour:n,minute:`2-digit`,timeZone:t==null?void 0:t.timeZone};return r.hour12!==void 0&&(i.hour12=r.hour12),K(r.locale,i).format(e)}function Ir(e,t,n=`en`,r){if(e<=0)return W(`progress.na`,n);let i=/* @__PURE__ */ new Date(e*1e3),a=r===void 0?/* @__PURE__ */ new Date:/* @__PURE__ */ new Date(r*1e3),o=Nr(i,t),s=Fr(i,t,`2-digit`),c=o?`${s} ${o}`:s;return Mr(i,a,t==null?void 0:t.timeZone)?c:`${c} (${Pr(i,t)})`}function Lr(e,t,n=`en`){if(e<=100)return W(`progress.na`,n);let r=/* @__PURE__ */ new Date(e*1e3),i=Nr(r,t),a=Fr(r,t,`numeric`),o=i?`${a} ${i}`:a;return`${Pr(r,t)}, ${o}`}function Rr(e,t=Date.now()/1e3,n=`en`){let r=e-t,i=Math.abs(r),a=r<0;if(i<60)return W(a?`time.just_now`:`time.in_less_than_1m`,n);if(i<3600){let e=Math.floor(i/60);return W(a?`time.minutes_ago`:`time.in_minutes`,n,{m:e})}if(i<86400){let e=Math.floor(i/3600),t=Math.floor(i%3600/60),r=t>0?`${e}h ${t}m`:`${e}h`;return W(a?`time.hours_ago`:`time.in_hours`,n,{dur:r})}let o=Math.floor(i/86400);return W(a?`time.days_ago`:`time.in_days`,n,{d:o})}function zr(e,t=Date.now()/1e3){let n=Math.abs(e-t);if(n<60)return`<1m`;if(n<3600)return`${Math.floor(n/60)}m`;if(n<86400){let e=Math.floor(n/3600),t=Math.floor(n%3600/60);return t>0?`${e}h ${t}m`:`${e}h`}let r=Math.floor(n/86400),i=Math.floor(n%86400/3600);return i>0?`${r}d ${i}h`:`${r}d`}function Br(e,t=!0){let n=(e.headline||``).trim();if(!n)return``;if(!t)return n;let r=n.toLowerCase().replace(/[.\s]+$/,``),i=e.event.toLowerCase();return r.startsWith(i)||i.startsWith(r)?``:n}function Vr(e){if(!e)return``;let t=/^\s*[·•-]\s/,n=/^\.[A-Z]/;return e.split(/\n{2,}/).map(e=>{let r=e.split(`
`),i=[];for(let e of r){var a,o;i.length===0?i.push(e.trimStart()):t.test(e)||n.test(e.trimStart())||(a=(o=i[i.length-1])==null?void 0:o.trimEnd().endsWith(`:`))!=null&&a?i.push(e):i[i.length-1]+=` `+e.trimStart()}return i.map(e=>e.replace(/ {2,}/g,` `)).map(e=>e.trimEnd()).filter(Boolean).join(`
`)}).filter(Boolean).join(`

`)}function Hr(e){var t;let n=e.trim(),r=n.includes(`;`)?/;\s*/:/,\s*/,i=n.split(r).map(e=>e.trim()).filter(Boolean);return i.length<=4?{first:n,more:0}:{first:(t=i[0])==null?n:t,more:i.length-1}}function Ur(e){let t=(e||``).toLowerCase().replace(/\s/g,``);return[`extreme`,`severe`,`moderate`,`minor`].includes(t)?t:`unknown`}const Wr={extreme:0,severe:1,moderate:2,minor:3,unknown:4},Gr=(e,t)=>{var n,r;let i=((n=Wr[e.severity])==null?4:n)-((r=Wr[t.severity])==null?4:r);return i===0?(e.onsetTs||1/0)-(t.onsetTs||1/0):i},Kr=(e,t)=>{var n,r;let i=e.onsetTs||1/0,a=t.onsetTs||1/0;return i===a?((n=Wr[e.severity])==null?4:n)-((r=Wr[t.severity])==null?4:r):i-a};function qr(e,t,n){if(t===`onset`)return[...e].sort(Kr);if(t===`severity`)return[...e].sort(Gr);if(t===`distance`&&n){let t=new Map(e.map(e=>[e,e.point?br(e.point[0],e.point[1],n[0],n[1]):-1]));return[...e].sort((e,n)=>{var r,i;let a=((r=t.get(e))==null?-1:r)-((i=t.get(n))==null?-1:i);return a===0?Gr(e,n):a})}return e}function Jr(e,t){return e.zones.some(e=>t.has(e.toUpperCase()))}function Yr(e){return!!(e.bbox||e.geometryRef||e.point)}function Xr(e,t){let n={...e};for(let e of t)n.zones.length===0&&e.zones.length>0&&(n.zones=e.zones),!n.eventCode&&e.eventCode&&(n.eventCode=e.eventCode),!n.certainty&&e.certainty&&(n.certainty=e.certainty,n.certaintyInferred=e.certaintyInferred),!n.urgency&&e.urgency&&(n.urgency=e.urgency),!n.instruction&&e.instruction&&(n.instruction=e.instruction),!n.url&&e.url&&(n.url=e.url),!Yr(n)&&Yr(e)&&(e.bbox&&(n.bbox=e.bbox),e.geometryRef&&(n.geometryRef=e.geometryRef),e.point&&(n.point=e.point));return n}function Zr(e){var t;let n=e=>e.replace(/<[^>]*>/g,` `).replace(/\s+/g,` `).trim().toLowerCase(),r=n((t=e.matchText)==null?e.description:t);return r?`${n(e.headline)}\0${r}`:``}function Qr(e,t,n,r){let i=e;if(n&&n.size>0){let t=/* @__PURE__ */ new Set;i=e.filter(e=>{if(!e.id||!n.has(e.provider))return!0;let r=`${e.provider}\0${e.id}`;return!t.has(r)&&(t.add(r),!0)})}let a=/* @__PURE__ */ new Map,o=[];for(let e of i){let t=`${e.event}\0${e.severity}\0${e.onsetTs}\0${e.endsTs}\0${e.provider}`,n=a.get(t);n?n.push(e):(a.set(t,[e]),o.push(t))}let s=o.map(e=>{let t=a.get(e),n=`merged:${e}`;if(t.length===1)return{...t[0],dismissAliases:[n]};let r={...t.reduce((e,t)=>t.sentTs>e.sentTs||t.sentTs===e.sentTs&&t.id<e.id?t:e)},i=/* @__PURE__ */ new Set,o=/* @__PURE__ */ new Set;for(let e of t){for(let t of e.zones)i.add(t.toUpperCase());e.areaDesc&&o.add(e.areaDesc)}return r.zones=[...i],r.areaDesc=[...o].join(`; `),r.mergedCount=t.length,r.id=n,r.dismissAliases=t.map(e=>e.id),r});if(t&&t.length>1){let e=/* @__PURE__ */ new Map;for(let[n,r]of t.entries())e.has(r)||e.set(r,n);let n=n=>{var i;return(r!=null&&r.has(n)?t.length+1:0)+((i=e.get(n))==null?t.length:i)},i=e=>{let t=/* @__PURE__ */ new Map;for(let n of s){let r=e(n);if(!r)continue;let i=t.get(r);i?i.push(n):t.set(r,[n])}let r=/* @__PURE__ */ new Set,i=/* @__PURE__ */ new Map;for(let e of t.values()){let t=e.reduce((e,t)=>n(t.provider)<n(e.provider)?t:e).provider,o=e.filter(e=>e.provider===t),s=e.filter(e=>e.provider!==t);if(s.length!==0){for(let e of s)r.add(e);for(let e of o){var a;let t=o.length===1?Xr(e,s):{...e},n=/* @__PURE__ */ new Set([...(a=e.alsoFrom)==null?[]:a,...s.flatMap(e=>{var t;return[e.provider,...(t=e.alsoFrom)==null?[]:t]})]);n.delete(e.provider),t.alsoFrom=[...n],i.set(e,t)}}}s=s.filter(e=>!r.has(e)).map(e=>{var t;return(t=i.get(e))==null?e:t})};i(e=>e.endsTs===0?``:`${e.event}\0${e.endsTs}`),i(Zr)}return s}function $r(e,t,n){let r;if(t&&t!==`auto`)r=Xe[t]*3600;else{let t=0;for(let r of e)r.endsTs>0&&(t=Math.max(t,r.endsTs)),r.onsetTs>n&&(t=Math.max(t,r.onsetTs));r=Math.min(604800,Math.max(21600,(t-n)*1.04))}let i=r*.125;return{startTs:n-i,endTs:n+r,nowTs:n,nowPct:i/(i+r)*100}}function ei(e,t){let{startTs:n,endTs:r}=t,i=r-n||1,a=e=>Math.max(0,Math.min(100,(e-n)/i*100)),o=e.onsetTs,s=!e.hasEndTime,c=s?1/0:e.endsTs;if(c<=n)return{startPct:0,endPct:0,clipStart:!0,clipEnd:!1,openEnd:s,fadeFromPct:null,offAxis:`start`};if(o>=r)return{startPct:100,endPct:100,clipStart:!1,clipEnd:!s,openEnd:s,fadeFromPct:null,offAxis:`end`};let l=a(o),u=s?100:a(c);return{startPct:l,endPct:u,clipStart:o<n,clipEnd:!s&&c>r,openEnd:s,fadeFromPct:s?(a(Math.max(o,t.nowTs))-l)/(u-l||1)*100:null,offAxis:null}}const ti=[900,1800,3600,7200,10800,21600,43200,86400,172800,259200];function ni(e,t){let n=/* @__PURE__ */ new Date(e*1e3);if(t)try{let r=K(`en-US`,{timeZone:t,hourCycle:`h23`,year:`numeric`,month:`numeric`,day:`numeric`,hour:`numeric`,minute:`numeric`,second:`numeric`}).formatToParts(n),i=e=>{var t,n;return Number((t=(n=r.find(t=>t.type===e))==null?void 0:n.value)==null?NaN:t)},a=Date.UTC(i(`year`),i(`month`)-1,i(`day`),i(`hour`)%24,i(`minute`),i(`second`))/1e3;if(!isNaN(a))return a-Math.floor(e)}catch{}return-n.getTimezoneOffset()*60}function ri(e,t,n=8){var r;let{startTs:i,endTs:a}=e,o=a-i;if(o<=0)return[];let s=Math.max(2,Math.min(8,n)),c=(r=ti.find(e=>o/e<=s))==null?ti[ti.length-1]:r,l=Math.min(c,86400),u=[],d=ni(i,t),f=Math.ceil((i+d)/l)*l;for(let e=0;e<=16;e++,f+=l){let e=f-ni(f-d,t);if(!(e<i)){if(e>a)break;u.push({ts:e,pct:(e-i)/o*100,dayBoundary:f%86400==0,minutes:c<3600,minor:f%c!==0})}}return u}function ii(e,t,n,r){let i=e.filter(e=>!e.minor),a=e.map(e=>{let a=!e.minor&&e.pct>r,o=i.find(t=>t.pct>e.pct);return{tick:e,edge:a,quiet:e.minor||Math.abs(e.pct-t)<n||!a&&o!==void 0&&o.pct>r&&o.pct-e.pct<2*n}});if(a.every(e=>e.quiet)){let e=a.find(e=>Math.abs(e.tick.pct-t)>=n);e&&(e.quiet=!1,e.edge=e.tick.pct>r)}return a}function ai(e,t){return Fr(/* @__PURE__ */ new Date(e*1e3),t,`numeric`)}function oi(e,t){let n=/* @__PURE__ */ new Date(e.ts*1e3);if(e.dayBoundary){let e=K(t==null?void 0:t.language,{weekday:`short`,day:`numeric`,timeZone:t==null?void 0:t.timeZone}).formatToParts(n),s=t==null?void 0:t.date_format;if(s&&s!==`language`){var r,i,a,o;let t=(r=(i=e.find(e=>e.type===`weekday`))==null?void 0:i.value)==null?``:r,n=(a=(o=e.find(e=>e.type===`day`))==null?void 0:o.value)==null?``:a;return s===`DMY`?`${n} ${t}`:`${t} ${n}`}return e.map(e=>e.value).join(``)}if(!e.minutes){let e=jr(t),r={hour:`numeric`,timeZone:t==null?void 0:t.timeZone};e.hour12!==void 0&&(r.hour12=e.hour12);let i=K(e.locale,r).formatToParts(n);if(i.some(e=>e.type===`dayPeriod`))return i.map(e=>e.value).join(``).replace(/\s+/g,` `).trim()}return Fr(n,t,e.minutes?`numeric`:`2-digit`)}const si=6e4;function ci(e,t){let n=ni(e,t),r=Math.floor((e+n)/86400)*86400+86400;return r-ni(r-n,t)}function li(e,t,n={}){var r;if(e.length===0&&n.wakeAtTs===void 0)return si;let i=t+si/1e3,a=e=>{e>=t&&e<i&&(i=e)};n.wakeAtTs!==void 0&&a(n.wakeAtTs);let o=e=>{let n=e-t,r=Math.abs(n)<86400?60:3600,i=Math.abs(n)%r;a(t+(n>0?i:r-i))},s=(r=n.barPx)==null?0:r,c=!!n.timeline;for(let n of e){let e=Er(n,t);if(a(e.onsetTs),o(e.onsetTs),e.hasEndTime&&(a(e.endsTs),o(e.endsTs)),e.isActive||(c=!0),s>0&&e.hasEndTime&&!e.isExpired){let n=Math.max(1/s,.001),r=Math.max(e.endsTs-e.onsetTs,1);a(t+(e.isActive?n*r:n*(e.endsTs-t)**2/r))}}if(c&&a(Math.floor(t/60)*60+60),a(ci(t,n.timeZone)),n.timeline){let e=n.timeline.lanePx>0?n.timeline.lanePx:400;a(t+n.timeline.spanS/e)}let l=(Math.ceil(i)-t+.05)*1e3;return Math.min(si,Math.max(1e3,l))}function ui(e){var t;let n=e.split(`/`);return((t=n[n.length-1])==null?``:t).toUpperCase()}function di(e){var t;let n=[];if(Array.isArray(e.AffectedZones))for(let t of e.AffectedZones)typeof t==`string`&&t&&n.push(ui(t));if(Array.isArray((t=e.Geocode)==null?void 0:t.UGC))for(let t of e.Geocode.UGC){if(typeof t!=`string`||!t)continue;let e=t.toUpperCase();n.includes(e)||n.push(e)}return n}const fi=/^\/[A-Z]\.([A-Z]{3})\./,pi={NEW:`New`,CON:`Continued`,EXT:`Extended`,EXB:`Extended`,EXA:`Expanded`,COR:`Corrected`,EXP:`Expiring`},mi=/* @__PURE__ */ new Set([`CAN`,`UPG`]);function hi(e){var t;if(!Array.isArray(e.VTEC))return``;let n=[];for(let t of e.VTEC){var r;let e=typeof t==`string`?(r=fi.exec(t))==null?void 0:r[1]:void 0;e&&n.push(e)}if(n.length===0)return``;let i=n.find(e=>!mi.has(e));return i?(t=pi[i])==null?``:t:null}var gi=class{constructor(){this.provider=`nws`,this.stableIds=!0}canHandle(e){let t=e.Alerts;if(!Array.isArray(t))return!1;if(t.length===0)return!0;let n=t[0];return typeof n==`object`&&!!n&&`Event`in n&&`Severity`in n}parseAlerts(e){let t=e.Alerts;if(!Array.isArray(t))return[];let n=[];for(let e of t){if(typeof e!=`object`||!e)continue;let t=hi(e);t!==null&&n.push(this._normalize(e,t))}return n}_normalize(e,t){let n=Ur(e.Severity),r=G(e.Ends);return{id:e.ID,event:e.Event||`Unknown`,severity:n,severityLabel:e.Severity&&Ur(e.Severity)!==`unknown`?e.Severity:n.charAt(0).toUpperCase()+n.slice(1),certainty:e.Certainty||``,urgency:e.Urgency||``,sentTs:G(e.Sent),onsetTs:G(e.Onset),endsTs:r||G(e.Expires),endsAtHazardEnd:r>0,description:e.Description||``,instruction:e.Instruction||``,url:e.URL||``,headline:e.Headline||``,areaDesc:e.AreaDesc||e.AreasAffected||``,zones:di(e),eventCode:e.NWSCode||``,provider:`nws`,isTest:e.Status===`Test`,phase:t,severityInferred:!e.Severity||Ur(e.Severity)===`unknown`,certaintyInferred:!1}}};const _i={severe_thunderstorm_warning:[`WST`,`STW`],severe_weather_warning:[`WSW`,`SWW`],flood_warning:[`WFL`],heatwave_warning:[`WHW`],marine_wind_warning:[`WMS`],ocean_wind_warning:[`WOW`],fire_weather_warning:[`WFW`],sheep_graziers_warning:[`WSG`]};function vi(e){let t=e.toLowerCase();if(t in _i)return t;let n=e.toUpperCase();for(let[e,r]of Object.entries(_i))if(r.includes(n)||t.includes(e))return e;return``}function yi(e){return e.includes(`EXT`)?{severity:`extreme`,label:`Extreme`}:e.includes(`SEV`)?{severity:`severe`,label:`Severe`}:null}function bi(e,t,n){let r=e.toLowerCase();if(r.includes(`extreme`)||r.includes(`tropical cyclone`))return{severity:`extreme`,label:`Extreme`};if(r.includes(`severe`))return{severity:`severe`,label:`Severe`};if(r.includes(`major`))return{severity:`severe`,label:`Major`};if(r.includes(`moderate`))return{severity:`moderate`,label:`Moderate`};if(r.includes(`minor`)||r.includes(`initial`))return{severity:`minor`,label:`Minor`};let i=t.toLowerCase();return i.includes(`tropical_cyclone`)?{severity:`extreme`,label:`Extreme`}:i.includes(`severe`)||i.includes(`fire_weather`)?{severity:`severe`,label:`Severe`}:n===`major`?{severity:`moderate`,label:`Major`}:{severity:`minor`,label:`Minor`}}const xi={amp:`&`,lt:`<`,gt:`>`,quot:`"`,apos:`'`,nbsp:` `};function Si(e){return!e.includes(`<`)&&!e.includes(`&`)?e.trim():e.replace(/<!--[\s\S]*?-->|<\/?[a-z][^>]*>/gi,` `).replace(/&(#x[0-9a-f]+|#\d+|[a-z]+);/gi,(e,t)=>{var n;let r=t.toLowerCase();if(r.startsWith(`#`)){let t=r[1]===`x`?parseInt(r.slice(2),16):parseInt(r.slice(1),10);return t>0&&t<=1114111?String.fromCodePoint(t):e}return(n=xi[r])==null?e:n}).replace(/\s+/g,` `).trim()}function Ci(e){let[t=``,...n]=e.split(/<\/?p\b[^>]*>|<br\s*\/?>/i).map(Si).filter(Boolean);return{title:t,headline:n.join(` `)}}function wi(e){let t=e.area_id?`${e.area_id}_`:``,n=!!t&&e.id.startsWith(t),r=n?e.id.slice(t.length):e.id,i=vi(e.type)||(n?e.type:``);return!i||!(n||/^ID[A-Z]\d+$/.test(r))?`https://www.bom.gov.au/weather-and-climate/warnings-and-alerts`:`https://www.bom.gov.au/warning/${i.replace(/_/g,`-`)}/${r}`}function Ti(e){if(typeof e!=`object`||!e)return null;let t=e,n=e=>typeof t[e]==`string`?t[e]:``,r=e=>Si(n(e)),i=n(`id`);if(!i)return null;let a=t.severity_code,o=(Array.isArray(a)?a:[a]).filter(e=>typeof e==`string`).map(e=>e.toUpperCase()),s=n(`area_id`),{title:c,headline:l}=Ci(n(`title`));return{id:i,...s?{area_id:s}:{},area_name:r(`area_name`),sub_title:r(`sub_title`),description:n(`description`),advice:n(`advice`),instructions:n(`instructions`),type:n(`type`),title:c,short_title:r(`short_title`),state:n(`state`)||n(`area_state_code`),warning_group_type:n(`warning_group_type`),issue_time:n(`issue_time`),expiry_time:n(`expiry_time`),phase:n(`phase`),...o.length?{severity_code:o}:{},...l?{headline:l}:{}}}const Ei={new:`New`,alert:`New`,update:`Updated`,renewal:`Renewed`,upgrade:`Upgraded`,downgrade:`Downgraded`,final:`Final`};var Di=class{constructor(){this.provider=`bom`,this.stableIds=!0}canHandle(e){let t=e.warnings;if(!Array.isArray(t))return!1;if(t.length===0)return typeof e.attribution==`string`&&e.attribution.toLowerCase().includes(`bureau of meteorology`);let n=t[0];return typeof n==`object`&&!!n&&`issue_time`in n&&(`warning_group_type`in n||`issue_datetime_utc`in n)}parseAlerts(e){let t=e.warnings;return Array.isArray(t)?t.map(Ti).filter(e=>e!==null).filter(e=>e.phase!==`cancelled`).map(e=>this._normalize(e)):[]}_normalize(e){var t,n;let r=G(e.issue_time),i=e.title||e.short_title||e.type.replace(/_/g,` `),a=yi((t=e.severity_code)==null?[]:t),{severity:o,label:s}=a==null?bi(i,e.type,e.warning_group_type):a;return{id:e.id,event:i,severity:o,severityLabel:s,certainty:``,urgency:``,sentTs:r,onsetTs:r,endsTs:G(e.expiry_time),description:e.description||``,instruction:e.advice||e.instructions||``,url:wi(e),headline:e.headline||e.short_title||i,areaDesc:e.area_name||e.sub_title||e.state,zones:e.area_id?[e.area_id.toUpperCase()]:[],eventCode:``,provider:`bom`,phase:(n=Ei[e.phase.toLowerCase()])==null?``:n,severityInferred:!a,certaintyInferred:!1}}};const Oi={"#880e4f":{severity:`extreme`,label:`Extreme`},"#ff0000":{severity:`severe`,label:`Severe`},"#ff9900":{severity:`moderate`,label:`Moderate`},"#ffff00":{severity:`minor`,label:`Minor`}};function ki(e,t){if(typeof e==`number`)switch(e){case 4:return{severity:`extreme`,label:`Extreme`};case 3:return{severity:`severe`,label:`Severe`};case 2:return{severity:`moderate`,label:`Moderate`};case 1:return{severity:`minor`,label:`Minor`};case 0:return{severity:`unknown`,label:`Unknown`}}if(typeof t==`string`){let e=Oi[t.toLowerCase()];if(e)return e}return{severity:`unknown`,label:`Unknown`}}function Ai(e){return typeof e==`object`&&!!e&&typeof e.level==`number`&&typeof e.color==`string`}var ji=class{constructor(){this.provider=`dwd`}canHandle(e){return typeof e.warning_count!=`number`||typeof e.region_name!=`string`?!1:e.warning_count>0?Ai(e.warning_1):!0}parseAlerts(e){let t=typeof e.warning_count==`number`?e.warning_count:0;if(t<=0)return[];let n=typeof e.region_name==`string`?e.region_name:``,r=[];for(let i=1;i<=t;i++){let t=e[`warning_${i}`];if(!t||typeof t!=`object`)continue;let a=t,o=typeof a.level==`number`?a.level:void 0;if(o===0)continue;let{severity:s,label:c}=ki(o,a.color),l=G(a.start_time),u=G(a.end_time),d=typeof a.event_code==`number`?String(a.event_code):``,f=typeof a.event==`string`?a.event:``;r.push({id:`dwd_${d||f}_${l}`,event:f,severity:s,severityLabel:c,certainty:``,urgency:``,sentTs:0,onsetTs:l,endsTs:u,description:typeof a.description==`string`?a.description:``,instruction:typeof a.instruction==`string`?a.instruction:``,url:`https://www.dwd.de/DE/wetter/warnungen_gemeinden/warnWetter_node.html`,headline:typeof a.headline==`string`?a.headline:``,areaDesc:n,zones:[],eventCode:d,provider:`dwd`,phase:``,severityInferred:!1,certaintyInferred:!1})}return r}};function Mi(e,t,n){var r;return n?(e==null||(r=e.localize)==null?void 0:r.call(e,`component.swissweather.entity.sensor.warnings.state_attributes.${t}.state.${n}`))||n:``}function Ni(e){switch(e){case 5:case 4:return{severity:`extreme`,label:`Extreme`};case 3:return{severity:`severe`,label:`Severe`};case 2:return{severity:`moderate`,label:`Moderate`};case 1:return{severity:`minor`,label:`Minor`};default:return{severity:`unknown`,label:`Unknown`}}}var Pi=class{constructor(){this.provider=`meteoswiss`}canHandle(e){return Array.isArray(e.warning_types)&&Array.isArray(e.warning_levels_numeric)&&Array.isArray(e.warning_valid_from)}parseAlerts(e,t){let n=t=>Array.isArray(e[t])?e[t]:[],r=n(`warning_types`),i=n(`warning_levels`),a=n(`warning_levels_numeric`),o=n(`warning_valid_from`),s=n(`warning_valid_to`),c=n(`warning_texts`),l=n(`warning_links`),u=e=>r.length>0&&l.length>0&&l.length%r.length===0?String(l[e*(l.length/r.length)]):l.length>0?String(l[0]):`https://www.meteoswiss.admin.ch/services-and-publications/applications/hazards.html#tab=severe-weather-map&weather-tab=all`,d=e=>typeof e==`string`?e:typeof e==`number`||typeof e==`boolean`?String(e):``,f=[];for(let e=0;e<r.length;e++){let n=Number(a[e]);if(n===0)continue;let l=d(r[e]),p=Mi(t,`warning_types`,l),{severity:m,label:h}=Ni(n),g=Mi(t,`warning_levels`,d(i[e]))||h,_=o[e]==null?0:G(String(o[e])),v=s[e]==null?0:G(String(s[e]));f.push({id:`meteoswiss_${l}_${_}`,event:p,severity:m,severityLabel:g,certainty:``,urgency:``,sentTs:0,onsetTs:_,endsTs:v,description:d(c[e]),instruction:``,url:u(e),headline:``,areaDesc:``,zones:[],eventCode:l.replace(/_/g,` `),provider:`meteoswiss`,phase:``,severityInferred:!1,certaintyInferred:!1,iconHint:l})}return f}};function Fi(e){var t;if(!e||typeof e!=`string`)return;let n=parseInt(((t=e.split(`;`)[0])==null?``:t).trim(),10);if(n>=4)return`extreme`;if(n===3)return`severe`;if(n===2)return`moderate`;if(n===1)return`minor`}function Ii(e){var t,n;return!e||typeof e!=`string`||(t=(n=e.split(`;`)[2])==null?void 0:n.trim())==null?``:t}function Li(e){if(!e||typeof e!=`string`)return``;let t=e.split(`;`);return t.length>1?t.slice(1).join(`;`).trim():``}var Ri=class{constructor(){this.provider=`meteoalarm`}canHandle(e){return typeof e.attribution==`string`&&e.attribution.toLowerCase().includes(`meteoalarm`)?!0:typeof e.awareness_level==`string`&&typeof e.awareness_type==`string`}parseAlerts(e){let t=q(e.event),n=q(e.headline);if(!t&&!n)return[];let r=q(e.awareness_level),i=Fi(r)||Ur(q(e.severity)),a=Ii(r)||q(e.severity)||i.charAt(0).toUpperCase()+i.slice(1),o=G(q(e.onset)||q(e.effective)),s=G(q(e.expires)),c=G(q(e.effective)),l=Li(q(e.awareness_type)),u=t||l||n,d=!Fi(r)&&!q(e.severity),f=lr(r);return[{id:`meteoalarm_${u}_${o}`,event:u,severity:i,severityLabel:a,certainty:q(e.certainty),urgency:q(e.urgency),sentTs:c,onsetTs:o||c,endsTs:s,description:q(e.description),instruction:q(e.instruction),url:``,headline:n||u,areaDesc:q(e.senderName),zones:[],eventCode:``,provider:`meteoalarm`,iconHint:l,phase:``,severityInferred:d,certaintyInferred:!1,...f!==void 0&&{colorHint:f}}]}};function q(e){return typeof e==`string`?e:``}var zi=class{constructor(){this.provider=`pirateweather`,this.relay=!0}canHandle(e){return typeof e.attribution==`string`&&e.attribution.toLowerCase().includes(`pirate weather`)}parseAlerts(e){let t=[],n=typeof e.title==`string`&&e.title!==``,r=typeof e.title_0==`string`&&e.title_0!==``;if(n&&!r){let n=this._parseOne(e,``);n&&t.push(n)}for(let n=0;;n++){let r=`_${n}`;if(typeof e[`title${r}`]!=`string`||e[`title${r}`]===``)break;let i=this._parseOne(e,r);i&&t.push(i)}return t}_parseOne(e,t){let n=Bi(e[`title${t}`]);if(!n)return null;let r=Bi(e[`severity${t}`]),i=Ur(r),a=r?r.charAt(0).toUpperCase()+r.slice(1).toLowerCase():i.charAt(0).toUpperCase()+i.slice(1),o=G(Bi(e[`time${t}`])),s=G(Bi(e[`expires${t}`])),c=e[`regions${t}`],l=Array.isArray(c)?c.join(`, `):Bi(c),u=Bi(e[`uri${t}`]),d=Bi(e[`description${t}`]);return{id:`pirateweather_${n}_${o}`,event:n,severity:i,severityLabel:a,certainty:``,urgency:``,sentTs:o,onsetTs:o,endsTs:s,description:d,instruction:``,url:u,headline:n,areaDesc:l,zones:[],eventCode:``,provider:`pirateweather`,phase:``,severityInferred:!r||Ur(r)===`unknown`,certaintyInferred:!1}}};function Bi(e){return typeof e==`string`?e:``}var Vi=class{constructor(){this.provider=`cap`,this.stableIds=!0,this.carriesPoint=!0}canHandle(e){return typeof e.incident_platform_version==`string`&&typeof e.id==`string`}parseAlerts(e){var t;let n=J(e.id);if(!n)return[];let r=J(e.event),i=J(e.severity),a=J(e.severity_normalized),o=Ur(a||i),s=i||a,c=s?s.charAt(0).toUpperCase()+s.slice(1).toLowerCase():o.charAt(0).toUpperCase()+o.slice(1),l=G(J(e.sent)||J(e.effective)),u=G(J(e.onset))||l,d=G(J(e.ends)),f=Math.max(d,G(J(e.expires))),p=J(e.icon),m=p.startsWith(`mdi:`)?p:void 0,h=J(e.geometry_ref)||void 0,g=Ji(e.bbox),_=g!==void 0&&g[0]===g[2]&&g[1]===g[3],v=(t=Yi(e.points))==null?_?xr(g[1],g[0]):void 0:t,ee=_?void 0:g,y=Gi(e.parameters),b=y?lr(y.awareness_level):void 0;return[{id:n,event:r||`Unknown`,severity:o,severityLabel:c,certainty:J(e.certainty),urgency:J(e.urgency),sentTs:l,onsetTs:u,endsTs:f,endsAtHazardEnd:d>0&&f===d,description:J(e.description),instruction:J(e.instruction),url:vr(J(e.url))||vr(J(e.web)),headline:J(e.headline),areaDesc:J(e.area_desc),zones:Wi(e),eventCode:Ki(e,y),provider:`cap`,isTest:e.status===`Test`,phase:Ui(J(e.phase)),severityInferred:!i&&!a,certaintyInferred:!1,...m!==void 0&&{providerIcon:m},...h!==void 0&&{geometryRef:h},...ee!==void 0&&{bbox:ee},...v!==void 0&&{point:v},...b!==void 0&&{colorHint:b}}]}};const Hi={new:`New`,update:`Update`,cancel:`Cancel`,expired:`Expired`};function Ui(e){return Hi[e.toLowerCase()]||``}function Wi(e){let t=[],n=/* @__PURE__ */ new Set,r=e=>{if(typeof e!=`string`)return;let r=e.toUpperCase();n.has(r)||(n.add(r),t.push(r))};for(let t of[`affected_zones`,`geocode_ugc`,`geocode_same`]){let n=e[t];if(Array.isArray(n))for(let e of n)r(e)}let i=e.geocodes;if(i&&typeof i==`object`&&!Array.isArray(i)){for(let e of Object.values(i))if(Array.isArray(e))for(let t of e)r(t)}return t}function Gi(e){return e&&typeof e==`object`&&!Array.isArray(e)?e:void 0}function Ki(e,t){return qi(t==null?void 0:t.NationalWeatherService)||qi(t==null?void 0:t.SAME)||J(e.event_code_nws)||J(e.event_code_same)}function qi(e){return J(Array.isArray(e)?e[0]:e)}function J(e){return typeof e==`string`?e:``}function Ji(e){if(Array.isArray(e)&&e.length===4&&e.every(e=>typeof e==`number`&&Number.isFinite(e)))return[e[0],e[1],e[2],e[3]]}function Yi(e){if(!Array.isArray(e)||e.length!==1)return;let t=e[0];if(Array.isArray(t)&&t.length===2)return xr(t[1],t[0])}const Xi=`environnement canada`,Zi={red:`extreme`,orange:`severe`,yellow:`moderate`,grey:`minor`,green:`unknown`,rouge:`extreme`,jaune:`moderate`,gris:`minor`,vert:`unknown`},Qi={warning:`severe`,watch:`moderate`,advisory:`minor`,statement:`minor`,ending:`unknown`},$i={high:`severe`,medium:`moderate`,moderate:`moderate`,low:`minor`,élevé:`severe`,élevée:`severe`,modéré:`moderate`,modérée:`moderate`,faible:`minor`},ea={high:`Likely`,moderate:`Possible`,medium:`Possible`,low:`Unlikely`,élevée:`Likely`,élevé:`Likely`,modérée:`Possible`,modéré:`Possible`,faible:`Unlikely`},ta=`Final`,na={new:`New`,issued:`New`,continued:`Continued`,updated:`Updated`,extended:`Updated`,expired:ta,ended:ta,émis:`New`,maintenu:`Continued`,"mis à jour":`Updated`,prolongé:`Updated`,terminé:ta,annulé:ta};function ra(e){var t;return e?(t=Zi[e.toLowerCase()])==null?`unknown`:t:`unknown`}function ia(e){var t;return e?(t=Qi[e.toLowerCase()])==null?`unknown`:t:`unknown`}function aa(e){var t;return e?(t=$i[e.toLowerCase()])==null?`unknown`:t:`unknown`}function oa(...e){var t;let n=`unknown`,r=(t=Wr[n])==null?0:t;for(let t of e){var i,a;let e=(i=(a=Wr[t])==null?Wr.unknown:a)==null?0:i;e<r&&(n=t,r=e)}return n}function sa(e){return e.charAt(0).toUpperCase()+e.slice(1).toLowerCase()}function ca(e){var t;if(!e)return``;let n=e.toLowerCase();return(t=na[n])==null?sa(e):t}function la(e){var t;return e?(t=ea[e.toLowerCase()])==null?``:t:``}function ua(e){return typeof e==`string`&&e.toLowerCase().includes(Xi)}function da(e){return ua(e)?`https://meteo.gc.ca/index_f.html`:`https://weather.gc.ca/index_e.html`}function fa(e){if(typeof e!=`string`)return!1;let t=e.toLowerCase();return t.includes(`environment canada`)||t.includes(Xi)}const pa={warnings:`warning`,watches:`watch`,advisories:`advisory`,statements:`statement`,endings:`ending`};function ma(e){if(!fa(e.attribution)||`alerts`in e)return null;let t=[];for(let n=1;;n++){let r=e[`alert_${n}`];if(typeof r!=`string`)break;let i=e[`alert_time_${n}`];t.push(`${r}@${typeof i==`string`?i:``}`)}return t.length>0?t.join(`|`):null}const ha=[[`title`,`title`],[`issued`,`date`],[`expiry`,`expiry_time`],[`color`,`alert_colour_level`],[`text`,`text`],[`area`,`area`],[`status`,`status`],[`confidence`,`confidence`],[`impact`,`impact`],[`alert_code`,`alert_code`],[`url`,`url`],[`validity_time`,`validity_time`],[`event_end_time`,`event_end_time`]];function ga(e,t){let n={};for(let[t,r]of ha){let i=e[r];typeof i==`string`&&i!==``&&(n[t]=i)}let r=pa[t];return r&&(n.type=r),n}var _a=class{constructor(){this.provider=`eccc`}canHandle(e){return fa(e.attribution)}parseAlerts(e){let t=e.alerts;if(!Array.isArray(t))return[];let n=da(e.attribution);return t.filter(e=>typeof e==`object`&&!!e).filter(e=>{let t=ya(e.status).toLowerCase();return t!==`cancelled`&&t!==`annulé`}).map(e=>this._normalize(e,n))}_normalize(e,t){let n=G(e.issued),r=ca(e.status),i=r===ta,a=G(e.expiry),o=!i&&G(e.validity_time)||n,s=G(e.event_end_time),c=i?a:yr(n,o,s,a),l=oa(ra(e.color),ia(e.type),aa(e.impact)),u=ya(e.title),d=ya(e.alert_code),f=ya(e.area),p=va(e.color,l),m=ya(e.impact),h=m?sa(m):void 0,g=h==null?l.charAt(0).toUpperCase()+l.slice(1):h,_=la(e.confidence);return{id:`eccc_${d||u||`unknown`}_${f}_${n}`,event:u,severity:l,severityLabel:g,certainty:_,urgency:``,sentTs:n,onsetTs:o,endsTs:c,endsAtHazardEnd:!i&&s>0&&c===s,description:ya(e.text),instruction:``,url:ya(e.url)||t,headline:u,areaDesc:f,zones:[],eventCode:d,provider:`eccc`,phase:r,severityInferred:!e.color&&!e.type&&!e.impact,certaintyInferred:!e.confidence,colorHint:p,severityBadgeLabel:h}}};function va(e,t){let n=e?e.trim().toLowerCase():``,r=dr[n];return r==null?pr(t):r}function ya(e){return typeof e==`string`?e:``}function ba(e){let t=e.toLowerCase();return t.includes(`emergency warning`)?{severity:`extreme`,label:`Emergency Warning`,inferred:!1}:t.includes(`watch and act`)?{severity:`severe`,label:`Watch and Act`,inferred:!1}:t.includes(`advice`)?{severity:`moderate`,label:`Advice`,inferred:!1}:t.includes(`planned burn`)?{severity:`minor`,label:`Planned Burn`,inferred:!1}:{severity:`unknown`,label:xa(e)||`Unknown`,inferred:!0}}function xa(e){return e.replace(/\w\S*/g,e=>e.charAt(0).toUpperCase()+e.slice(1).toLowerCase())}function Sa(e){return e.toLowerCase().replace(/[^a-z0-9]+/g,`_`).replace(/^_+|_+$/g,``)}function Ca(e){if(e==null||e===``)return``;if(typeof e==`number`)return`${e} ha`;let t=e.trim();return/^\d+(\.\d+)?$/.test(t)?`${t} ha`:t}function wa(e){let t=[],n=(e,n)=>{n&&t.push(`${e}: ${n}`)};return n(`Status`,Ea(e.status)),n(`Type`,Ea(e.type)),n(`Location`,Ea(e.location)),n(`Council area`,Ea(e.council_area)),n(`Size`,Ca(e.size)),n(`Responsible agency`,Ea(e.responsible_agency)),t.join(`

`)}var Ta=class{constructor(){this.provider=`nsw_rfs`,this.feedSources=[`nsw_rural_fire_service_feed`],this.carriesPoint=!0,this.stableIds=!0}canHandle(e){return typeof e.category==`string`&&typeof e.status==`string`&&typeof e.responsible_agency==`string`}parseAlerts(e){return this.canHandle(e)?[this._normalize(e)]:[]}_normalize(e){let t=G(e.publication_date),{severity:n,label:r,inferred:i}=ba(Ea(e.category)),a=Ea(e.location),o=Ea(e.type),s=o?xa(o):a||`Fire Incident`,c=xr(e.latitude,e.longitude);return{id:Ea(e.external_id)||`nsw_rfs_${Sa(a)}_${t}`,event:s,severity:n,severityLabel:r,certainty:``,urgency:``,sentTs:t,onsetTs:t,endsTs:0,description:wa(e),instruction:``,url:`https://www.fire.nsw.gov.au/firesnearme/`,headline:a||s,areaDesc:Ea(e.council_area)||a||`NSW`,zones:[],eventCode:``,provider:`nsw_rfs`,phase:``,severityInferred:i,certaintyInferred:!1,providerIcon:`mdi:fire`,...c!==void 0&&{point:c}}}};function Ea(e){return typeof e==`string`?e:``}const Da=/^(?:amtliche\s+)?(?:(?:extreme\s+)?(?:unwetter)?warnung|vorabinformation)\s+(?:vor\s+)?/i;function Oa(e){return e.replace(/\w\S*/g,e=>e.charAt(0).toUpperCase()+e.slice(1).toLowerCase())}function ka(e){if(!Da.test(e))return e;let t=e.replace(Da,``).trim();return t?Oa(t):e}function Aa(e,t){if(!t)return e;let n=`Herausgeber: ${t}`;return e?`${e}\n\n${n}`:n}var ja=class{constructor(){this.provider=`nina`,this.stableIds=!0,this.relay=!0}canHandle(e){return typeof e.recommended_actions==`string`&&typeof e.affected_areas==`string`&&typeof e.id==`string`}parseAlerts(e){if(!this.canHandle(e))return[];let t=Y(e.id);if(!t)return[];let n=Y(e.headline),r=Y(e.severity),i=Ur(r),a=G(Y(e.sent)),o=G(Y(e.start))||a,s=G(Y(e.expires));return[{id:t,event:ka(n)||`Warnung`,severity:i,severityLabel:r?r.charAt(0).toUpperCase()+r.slice(1).toLowerCase():i.charAt(0).toUpperCase()+i.slice(1),certainty:``,urgency:``,sentTs:a,onsetTs:o,endsTs:s,description:Aa(Y(e.description),Y(e.sender)),matchText:Y(e.description),instruction:Y(e.recommended_actions),url:vr(Y(e.web)),headline:n,areaDesc:Y(e.affected_areas),zones:[],eventCode:``,provider:`nina`,phase:``,severityInferred:!1,certaintyInferred:!1}]}};function Ma(e,t){return e===`on`&&t.device_class===`safety`&&typeof t.id==`string`&&t.id!==``&&!(`headline`in t)&&!(`affected_areas`in t)}function Y(e){return typeof e==`string`?e:``}const Na=`inmet`;function Pa(e){return typeof e==`string`?e:``}function Fa(e){return typeof e==`string`||typeof e==`number`?String(e):``}function Ia(e){return e.toLowerCase().replace(/[^a-z0-9]+/g,`_`).replace(/^_+|_+$/g,``)}function La(e){return Array.isArray(e)?e.filter(e=>typeof e==`string`&&e.trim()!==``).join(`

`):Pa(e)}function Ra(e){let t=Pa(e).trim();return t?G(/(?:[zZ]|[+-]\d\d:?\d\d)$/.test(t)?t:`${t}-03:00`):0}function za(e){if(!Array.isArray(e)||e.length!==4)return;let[t,n,r,i]=e;if(Ba(t)&&Ba(n)&&Ba(r)&&Ba(i)&&!(t<-180||r>180||n<-90||i>90)&&!(t>r||n>i))return[t,n,r,i]}function Ba(e){return typeof e==`number`&&Number.isFinite(e)}function Va(e){return e.replace(/\w\S*/g,e=>e.charAt(0).toUpperCase()+e.slice(1).toLowerCase())}function Ha(e){let t=e.trim().toLowerCase();if(t){if(t.includes(`vermel`)||t===`red`||t===`#ff0000`)return`extreme`;if(t.includes(`laranja`)||t===`orange`||t===`#f96602`)return`severe`;if(t.includes(`amarel`)||t===`yellow`||t===`#fffe00`)return`moderate`}}function Ua(e){let t=Pa(e.severity),n=t.toLowerCase();if(n.includes(`grande`))return{severity:`extreme`,label:t,inferred:!1};if(n.includes(`potencial`))return{severity:`moderate`,label:t,inferred:!1};if(n===`perigo`||n.includes(`perigo`))return{severity:`severe`,label:t,inferred:!1};let r=Ha(Pa(e.color));return r?{severity:r,label:t||Va(Pa(e.color)),inferred:!0}:{severity:`unknown`,label:t||`Unknown`,inferred:!0}}var Wa=class{constructor(){this.provider=`inmet`,this.feedSources=[Na],this.stableIds=!0}canHandle(e){return e.source===Na&&Fa(e.alert_id)!==``&&typeof e.description==`string`&&typeof e.severity==`string`}parseAlerts(e){if(!this.canHandle(e))return[];let t=e,n=Fa(t.alert_id),r=Pa(t.description)||`INMET Alert`,{severity:i,label:a,inferred:o}=Ua(t),s=Ra(t.updated_at)||Ra(t.start_date),c=Ra(t.start_date)||s,l=Ra(t.end_date),u=za(t.bbox),d=t.finished?`Final`:t.updated?`Update`:t.future?`Future`:``;return[{id:n||`inmet_${Ia(r)}_${c}`,event:r,severity:i,severityLabel:a,certainty:``,urgency:``,sentTs:s,onsetTs:c,endsTs:l,description:La(t.risks),instruction:La(t.instructions),url:Pa(t.url),headline:r,areaDesc:Pa(t.area)||`Brazil`,zones:[],eventCode:``,provider:`inmet`,phase:d,severityInferred:o,certaintyInferred:!1,providerIcon:Pa(e.icon)||`mdi:alert`,colorHint:Pa(t.color),...u!==void 0&&{bbox:u}}]}};const Ga={R:`extreme`,O:`severe`,Y:`moderate`,B:`minor`,W:`severe`,A:`moderate`,S:`minor`};function Ka(e,t){if(!t)return e;let n=`Source: ${t}`;return e?`${e}\n\n${n}`:n}var qa=class{constructor(){this.provider=`msn`,this.relay=!0}canHandle(e){return X(e.attribution).toLowerCase().includes(`msn weather`)&&this._rawAlerts(e)!==void 0}parseAlerts(e){let t=this._rawAlerts(e);if(!t)return[];let n=[];return t.forEach(e=>{var t;if(!e||typeof e!=`object`||Array.isArray(e))return;let r=e,i=X(r.title)||X(r.event);if(!i)return;let a=X(r.severity)||X(r.level),o=(t=Ga[X(r.significance).toUpperCase()])==null?Ur(a):t,s=a?a.charAt(0).toUpperCase()+a.slice(1).toLowerCase():o.charAt(0).toUpperCase()+o.slice(1),c=G(X(r.start)),l=G(X(r.end)),u=X(r.description),d=X(r.source),f=[X(r.event),X(r.start),X(r.end),X(r.title)].join(`|`);n.push({id:`msn_${f}`,event:i,severity:o,severityLabel:s,certainty:``,urgency:``,sentTs:0,onsetTs:c,endsTs:l,description:Ka(u,d),matchText:u,instruction:X(r.safety_guide),url:``,headline:i,areaDesc:``,zones:[],eventCode:``,provider:`msn`,phase:``,severityInferred:o===`unknown`,certaintyInferred:!1})}),n}_rawAlerts(e){let t=e.all_alerts;if(Array.isArray(t))return t;let n=e.alerts;return Array.isArray(n)?n:void 0}};function X(e){return typeof e==`string`?e:``}const Ja=new gi,Ya=new Vi,Xa=[Ya,Ja,new Di,new Ta,new Wa,new ja,new ji,new Pi,new Ri,new _a,new zi,new qa],Za=[/^sensor\..*alerts?$/i,/^sensor\..*warnings?$/i,/^binary_sensor\.meteoalarm/i,/^sensor\.dwd_weather_warnings/i,/^sensor\.weather_warnings_at_/i,/^sensor\..*cap_alert_/i,/^binary_sensor\..*_warn(?:ing|ung)_\d+$/i];function Qa(e){return Xa.some(t=>t.canHandle(e))}function $a(e,t){if(e&&e!==`cap`&&Ya.canHandle(t))return Ya;if(e){let t=Xa.find(t=>t.provider===e);if(t)return t}for(let e of Xa)if(e.canHandle(t))return e;return Ja}var eo;const to=`__weatherAlertsCardActionDetails`,no=window,{cache:ro,failures:io,inFlight:ao,listeners:oo}=(eo=no[to])==null?no[to]={cache:/* @__PURE__ */ new Map,failures:/* @__PURE__ */ new Map,inFlight:/* @__PURE__ */ new Map,listeners:/* @__PURE__ */ new Set}:eo,so=[{platform:`nina`,key:e=>Ma(e.state,e.attributes)?`nina:${String(e.attributes.id)}`:null,fetch:_o},{platform:`environment_canada`,key:e=>{let t=ma(e.attributes);return t===null?null:`eccc:${t}`},fetch:vo}];function co(e){for(let t of so){let n=t.key(e);if(n!==null)return{source:t,key:n}}return null}function lo(e){var t,n;return(t=(n=co(e))==null?void 0:n.key)==null?null:t}function uo(e,t){let n=lo(t);if(n===null)return t.attributes;let r=ro.get(e);return(r==null?void 0:r.key)===n?{...t.attributes,...r.attributes}:t.attributes}function fo(e){return oo.add(e),()=>{oo.delete(e)}}function po(){for(let e of oo)e()}function mo(e,t,n=Date.now()){let r=/* @__PURE__ */ new Map;for(let a of t){var i;let t=e.states[a],o=t?co(t):null;if(o===null){ro.delete(a),io.delete(a);continue}let{source:s,key:c}=o;if(ao.get(a)===c)continue;let l=ro.get(a);if((l==null?void 0:l.key)===c&&n-l.at<9e5)continue;let u=io.get(a);if((u==null?void 0:u.key)===c&&n-u.at<3e5)continue;let d=(i=e.entities)==null||(i=i[a])==null?void 0:i.platform;if(d!==void 0&&d!==s.platform)continue;let f=r.get(s);f?f.push({entityId:a,key:c}):r.set(s,[{entityId:a,key:c}])}for(let[t,n]of r){for(let{entityId:e,key:t}of n)ao.set(e,t);t.fetch(e,n.map(({entityId:e})=>e)).then(e=>{let t=Date.now(),r=!1;for(let{entityId:i,key:a}of n){if(ao.get(i)!==a)continue;ao.delete(i);let n=e[i];n?(ro.set(i,{key:a,attributes:n,at:t}),io.delete(i)):(io.set(i,{key:a,at:t}),r=!0)}r&&setTimeout(po,3e5),po()})}}const ho=e=>typeof e==`object`&&!!e&&!Array.isArray(e);async function go(e,t,n,r){let i=e.connection;if(!i)return null;try{let e=await i.sendMessagePromise({type:`call_service`,domain:t,service:n,...r,return_response:!0});return ho(e==null?void 0:e.response)?e.response:null}catch(e){return console.warn(`weather-alerts-card: ${t}.${n} failed`,e),null}}async function _o(e,t){let n=await go(e,`nina`,`get_details`,{target:{entity_id:t}}),r={};for(let e of t){let t=n==null?void 0:n[e];ho(t)&&(r[e]=t)}return r}async function vo(e,t){let n={},r=e.connection;if(!r)return n;let i=/* @__PURE__ */ new Map;return await Promise.all(t.map(async e=>{try{let t=await r.sendMessagePromise({type:`config/entity_registry/get`,entity_id:e}),n=t==null?void 0:t.translation_key;if(!(t!=null&&t.config_entry_id)||!n||!(n in pa))return;let a=i.get(t.config_entry_id);a?a.push({entityId:e,list:n}):i.set(t.config_entry_id,[{entityId:e,list:n}])}catch(t){console.warn(`weather-alerts-card: entity registry lookup failed`,e,t)}})),await Promise.all([...i].map(async([t,r])=>{let i=await go(e,`environment_canada`,`get_alerts`,{service_data:{config_entry_id:t}});if(i)for(let{entityId:e,list:t}of r){let r=i[t];Array.isArray(r)&&(n[e]={alerts:r.filter(ho).map(e=>ga(e,t))})}})),n}function yo(e){if(!e)return[];let t=[];for(let n of[e.device,...e.devices||[]])n&&!t.includes(n)&&t.push(n);return t}function bo(e,t,n){let r=n==null?e.entities?Object.values(e.entities):null:n;if(!r)return[];let i=[];for(let n of r){if(!n||n.device_id!==t)continue;let r=n.entity_id;if(!r)continue;let a=e.states[r];a&&Qa(uo(r,a))&&i.push(r)}return i}function xo(e,t,n){let r=n==null?e.entities?Object.values(e.entities):null:n;return r?r.filter(e=>(e==null?void 0:e.device_id)===t&&!!e.entity_id):[]}function So(e,t,n){if(n)return n.some(e=>(e==null?void 0:e.device_id)===t);let r=e.entities;if(!r)return!1;for(let e of Object.values(r))if((e==null?void 0:e.device_id)===t)return!0;return!1}async function Co(e,t){let n=async()=>{let n=await e.sendMessagePromise({type:`config/entity_registry/list`});t(n==null?[]:n)},r=null,i=!1,a=()=>{r===null?(n().catch(()=>{}),r=setTimeout(()=>{r=null,i&&(i=!1,a())},250)):i=!0},o=await e.subscribeEvents(()=>a(),`entity_registry_updated`);return await n(),()=>{r!==null&&(clearTimeout(r),r=null),i=!1,o()}}const wo={nws_alerts:{domain:`binary_sensor`,deviceClass:`connectivity`}},To=/* @__PURE__ */ new WeakMap;function Eo(e,t,n){let r=e.entities,i=r==null?void 0:r[t];if(!r||!(i!=null&&i.device_id))return[];let a=To.get(r);a||To.set(r,a=/* @__PURE__ */ new Map);let o=a.get(t);return o||(o=Object.values(r).filter(e=>{var t;return(e==null?void 0:e.device_id)===i.device_id&&e.platform===i.platform&&((t=e.entity_id)==null?void 0:t.startsWith(`${n}.`))}).map(e=>e.entity_id),a.set(t,o)),o}function Do(e,t){var n;let r=(n=e.entities)==null||(n=n[t])==null?void 0:n.platform,i=r?wo[r]:void 0;if(!i)return null;for(let n of Eo(e,t,i.domain)){var a;let t=e.states[n];if((t==null?void 0:t.state)===`off`&&((a=t.attributes)==null?void 0:a.device_class)===i.deviceClass)return G(t.last_changed)||null}return null}function Oo(e,t){return e!==null&&t-e>=120}function Z(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a}const ko=`weather-alerts-card:dismissals-changed`;function Ao(){return Math.floor(Date.now()/1e3)}function jo(e){return`${e.severity}|${e.sentTs}|${e.endsTs}|${e.phase||``}`}function Mo(e,t){let n=[e,...t].filter(Boolean).sort().join(`
`),r=0x811c9dc5;for(let e=0;e<n.length;e++)r^=n.charCodeAt(e),r=Math.imul(r,16777619);return(r>>>0).toString(16).padStart(8,`0`)}function No(e){return`weather-alerts-card:dismissals:v1:`+e}function Po(e){if(!e)return[];let t=[];if(e.entity&&t.push(e.entity),e.entities)for(let n of e.entities)n&&t.push(n);for(let n of[...yo(e)].sort())t.push(`device:${n}`);if(e.sources)for(let n of e.sources)n&&t.push(`source:${n}`);return t}function Fo(e){let[t,...n]=Po(e);return t===void 0?``:Mo(t,n)}function Io(){try{return typeof localStorage<`u`?localStorage:null}catch{return null}}function Lo(e){if(typeof window<`u`)try{window.dispatchEvent(new CustomEvent(ko,{detail:{scope:e}}))}catch{}}function Ro(e,t){if(typeof window>`u`)return()=>{};let n=n=>{let r=n.detail;r&&r.scope===e&&t()},r=No(e),i=e=>{(e.key===null||e.key===r)&&t()};return window.addEventListener(ko,n),window.addEventListener(`storage`,i),()=>{window.removeEventListener(ko,n),window.removeEventListener(`storage`,i)}}function zo(e,t=Ao()){let n=/* @__PURE__ */ new Map,r=Io();if(!r)return n;let i;try{i=r.getItem(No(e))}catch{return n}if(!i)return n;let a;try{a=JSON.parse(i)}catch{return n}if(!a||typeof a!=`object`)return n;let o=a;for(let[e,r]of Object.entries(o)){if(!r||typeof r!=`object`)continue;let i=r;typeof i.sig==`string`&&typeof i.dismissedAt==`number`&&typeof i.lastSeenAt==`number`&&(t-i.lastSeenAt>2592e3||n.set(e,{sig:i.sig,dismissedAt:i.dismissedAt,lastSeenAt:i.lastSeenAt}))}return n}function Bo(e,t){let n=Io();if(!n){Lo(e);return}let r=No(e);try{if(t.size===0)n.removeItem(r);else{let e={};for(let[n,r]of t)e[n]=r;n.setItem(r,JSON.stringify(e))}}catch{}Lo(e)}function Vo(e,t,n=Ao()){let r=new Map(e);return r.set(t.id,{sig:jo(t),dismissedAt:n,lastSeenAt:n}),r}function Ho(e,t){if(!e.has(t))return e;let n=new Map(e);return n.delete(t),n}function Uo(e,t,n=Ao()){var r;if(t.size===0)return{visible:e,updatedMap:t};let i=null,a=[];for(let r of e){let e=t.get(r.id);if(!e){var o;let e=(o=r.dismissAliases)==null?void 0:o.find(e=>t.has(e));if(e===void 0){a.push(r);continue}i||(i=new Map(t)),i.set(r.id,{...t.get(e),sig:jo(r),lastSeenAt:n}),i.delete(e);continue}let s=jo(r);e.sig===s?n-e.lastSeenAt>3600&&(i||(i=new Map(t)),i.set(r.id,{...e,lastSeenAt:n})):(i||(i=new Map(t)),i.delete(r.id),a.push(r))}return{visible:a,updatedMap:(r=i)==null?t:r}}async function Wo(e,t){try{var n;let r=await e.sendMessagePromise({type:`cap_alerts/geometry`,geometry_ref:t}),i=r==null||(n=r.features)==null||(n=n[0])==null?void 0:n.geometry;return!i||typeof i.type!=`string`?null:i}catch{return null}}const Go=1e-4,Ko=111.32;function qo(e){return Math.max(-85.05112878,Math.min(85.05112878,e))}function Jo(e,t=10){let n=1/0,r=1/0,i=-1/0,a=-1/0;for(let[t,o]of e)t<n&&(n=t),t>i&&(i=t),o<r&&(r=o),o>a&&(a=o);Number.isFinite(n)||(n=i=0,r=a=0);let o=(n+i)/2,s=(r+a)/2,c=Math.max(Math.cos(s*Math.PI/180),.01),l=t/Ko,u=t/(Ko*c);i-n<2*u&&(n=o-u,i=o+u);let d=Math.max((a-r)/2,l);a-r<2*l&&(r=s-l,a=s+l);let f=qo(a),p=Math.max(Math.min(r,f-2*d),-85.05112878);return[n,p,i,f]}function Yo(e){return`M${Q(e.x)},${Q(e.y)}l0.0001,0`}function Xo(e,t,n,r){let[i,a,o,s]=e,c=(a+s)/2,l=Math.cos(c*Math.PI/180)||Go,u=Math.max((o-i)*l,Go),d=Math.max(s-a,Go),f=`0 0 ${Q(u)} ${Q(d)}`,p=(e,t)=>[(e-i)*l,s-t];return{viewBox:f,shapePath:Qo(t,p),...n&&{marker:Zo(n,p)},...r&&{referenceMarker:Zo(r,p)}}}function Zo([e,t],n){let[r,i]=n(e,t);return{x:Number(Q(r)),y:Number(Q(i))}}function Qo(e,t){return es(e).map(e=>ts(e,t)).filter(e=>e!==null).join(``)}function $o(e,t){return`wac-geometry-mask-${`${e}-${t}`.replace(/[^A-Za-z0-9_-]+/g,`_`)}`}function es(e){if(!e)return[];if(e.type===`Polygon`){let t=e.coordinates,n=Array.isArray(t)?t[0]:void 0;return n?[n]:[]}if(e.type===`MultiPolygon`){let t=e.coordinates;return Array.isArray(t)?t.map(e=>Array.isArray(e)&&e.length>0?e[0]:null).filter(e=>Array.isArray(e)&&e.length>0):[]}return[]}function ts(e,t){if(!Array.isArray(e)||e.length===0)return null;let n=[];for(let r of e){if(!Array.isArray(r))continue;let[e,i]=r;e!==void 0&&i!==void 0&&n.push(t(e,i))}return n.length===0?null:(ns(n)<0&&n.reverse(),`${n.map(([e,t],n)=>`${n===0?`M`:`L`}${Q(e)},${Q(t)}`).join(``)}Z`)}function ns(e){let t=0;for(let n=0;n<e.length;n++){let[r,i]=e[n],[a,o]=e[(n+1)%e.length];t+=r*o-a*i}return t/2}function Q(e){return Number(e.toFixed(5)).toString()}function rs(e,t){return`${(e||``).replace(/\/+$/,``)}/api/map_tiles/raster/{z}/{x}/{y}.png?token=${encodeURIComponent(t)}`}async function is(e){try{let t=await e.sendMessagePromise({type:`map_tiles/access_token`}),n=t==null?void 0:t.token;return typeof n==`string`&&n.length>0?n:null}catch{return null}}const as=.15;function os(e,t,n){let r=256*2**n,i=(e+180)/360*r,a=qo(t)*Math.PI/180;return[i,(1-Math.log(Math.tan(a)+1/Math.cos(a))/Math.PI)/2*r]}function ss(e,t,n,r){for(let i=16;i>=1;i--){let[a,o]=os(e,r,i),[s,c]=os(n,t,i);if(s-a<=512&&c-o<=512)return i}return 1}function cs(e,t,n,r){return e.split(`{z}`).join(String(t)).split(`{x}`).join(String(n)).split(`{y}`).join(String(r)).split(`{s}`).join(`a`)}function ls(e,t,n){let r=(n==null?void 0:n.tileUrl)||`/api/map_tiles/raster/{z}/{x}/{y}.png`,i=(n==null?void 0:n.attribution)||`© OpenStreetMap contributors`,[a,o,s,c]=e,l=Math.max((s-a)*as,Go),u=Math.max((c-o)*as,Go),d=a-l,f=s+l,p=qo(o-u),m=qo(c+u),h=ss(d,p,f,m),g=2**h,[_,v]=os(d,m,h),[ee,y]=os(f,p,h),b=Math.max(ee-_,Go),x=Math.max(y-v,Go),te=`0 0 ${Q(b)} ${Q(x)}`,S=`${Q(b)} / ${Q(x)}`,C=[],ne=Math.floor(_/256),re=Math.floor((ee-1e-6)/256),ie=Math.floor(v/256),w=Math.floor((y-1e-6)/256);if((re-ne+1)*(w-ie+1)<=16){for(let e=ie;e<=w;e++)if(!(e<0||e>=g))for(let t=ne;t<=re;t++){let n=(t%g+g)%g;C.push({href:cs(r,h,n,e),x:Number((t*256-_).toFixed(3)),y:Number((e*256-v).toFixed(3)),size:256})}}let T=(e,t)=>{let[n,r]=os(e,t,h);return[n-_,r-v]};return{viewBox:te,aspect:S,tiles:C,shapePath:Qo(t,T),attribution:i,...(n==null?void 0:n.point)&&{marker:Zo(n.point,T)},...(n==null?void 0:n.referencePoint)&&{referenceMarker:Zo(n.referencePoint,T)}}}function us(e,t,n){e.dispatchEvent(new CustomEvent(t,{detail:n,bubbles:!0,composed:!0}))}function ds(e){return(e==null?void 0:e.tap_action)!==void 0}function fs(e,t,n,r){switch(n.action){case`more-info`:{var i;let t=(i=n.entity)==null?r:i;if(!t)return;us(e,`hass-more-info`,{entityId:t});break}case`navigate`:{let e=n.navigation_path;if(!e)return;let t=n.navigation_replace===!0;t?history.replaceState(null,``,e):history.pushState(null,``,e),us(window,`location-changed`,{replace:t});break}case`url`:if(!n.url_path)return;window.open(n.url_path,`_blank`,`noopener`);break;case`toggle`:{var a;let e=(a=n.entity)==null?r:a;if(!e||!(t!=null&&t.callService))return;t.callService(`homeassistant`,`toggle`,{entity_id:e});break}case`call-service`:case`perform-action`:{var o,s;let e=(o=n.perform_action)==null?n.service:o;if(!e||!(t!=null&&t.callService))return;let r=e.indexOf(`.`);if(r<0)return;let i=e.slice(0,r),a=e.slice(r+1);t.callService(i,a,(s=n.data)==null?n.service_data:s,n.target);break}case`fire-dom-event`:us(e,`ll-custom`,n)}}const ps=o`
  @keyframes pulse-ring {
    0%, 100% { opacity: 0; }
    50% { opacity: 0.7; }
  }
  @keyframes ongoing-pulse {
    0% { opacity: 1; }
    50% { opacity: 0.7; }
    100% { opacity: 1; }
  }
  @keyframes stripe-march {
    to { transform: translateX(calc(var(--wac-flow, 1) * var(--wac-stripe-tile, 24px))); }
  }
  @keyframes fill-shimmer {
    0% { transform: translateX(calc(var(--wac-flow, 1) * -23.333%)); }
    60% { transform: translateX(calc(var(--wac-flow, 1) * 23.333%)); }
    100% { transform: translateX(calc(var(--wac-flow, 1) * 23.333%)); }
  }
  :host {
    display: block;
  }
  ha-card {
    position: relative;
    background: var(--wac-card-background, var(--ha-card-background, var(--card-background-color)));
  }
  .error {
    padding: 16px;
    color: var(--error-color, red);
  }
  .degraded-badge {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 8px 16px;
    background: color-mix(in srgb, var(--warning-color) 14%, transparent);
    color: var(--primary-text-color);
    font-size: 0.85em;
    border-bottom: 1px solid var(--divider-color);
  }
  .degraded-badge ha-icon {
    color: var(--warning-color);
    --mdc-icon-size: 18px;
    flex-shrink: 0;
  }
  .degraded-dot {
    position: absolute;
    top: 8px;
    right: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    width: 18px;
    height: 18px;
    border-radius: 50%;
    background: var(--warning-color);
    box-shadow: 0 0 0 2px var(--card-background-color, #fff);
    z-index: 2;
  }
  .degraded-dot ha-icon {
    color: var(--card-background-color, #fff);
    --mdc-icon-size: 12px;
  }
  .severity-extreme,
  .severity-severe { --color: var(--error-color); --color-rgb: 244, 67, 54; --color-on: #ffffff; }
  .severity-moderate { --color: var(--warning-color); --color-rgb: 255, 152, 0; --color-on: #1a1a1a; }
  .severity-minor { --color: var(--info-color); --color-rgb: 33, 150, 243; --color-on: #ffffff; }
  .severity-unknown { --color: var(--secondary-text-color); --color-rgb: 128, 128, 128; --color-on: var(--primary-text-color); }
  .alert-card {
    --wac-fg: var(--color);
    --wac-progress-fg: var(--color);
    --wac-progress-fill-color: var(--wac-progress-fg);
    --wac-progress-fill-opacity: 0.10;
    --wac-progress-fill-expired-opacity: 0.06;
    position: relative;
    margin-bottom: var(--wac-alert-gap, 16px);
    padding: 0;
    border-radius: var(--wac-alert-border-radius, 12px);
    background: var(--wac-alert-background, transparent);
    border: var(--wac-alert-border, 1px solid var(--divider-color));
    box-shadow: var(--wac-alert-shadow, var(--ha-card-box-shadow, 0 2px 5px rgba(0,0,0,0.1)));
    overflow: hidden;
    transition: border-color 0.2s ease-in-out, box-shadow 0.2s ease-in-out, transform 0.15s ease-out;
  }
  [data-theme-mode="light"] .alert-card.boost-light,
  [data-theme-mode="dark"] .alert-card.boost-dark {
    --wac-fg: color-mix(in oklch, var(--color) 65%, var(--primary-text-color));
  }
  [data-theme-mode="light"] .alert-card.progress-boost-light,
  [data-theme-mode="dark"] .alert-card.progress-boost-dark {
    --wac-progress-fg: color-mix(in oklch, var(--color) 65%, var(--primary-text-color));
  }
  [data-theme-mode="light"] .alert-card { --color-on: var(--color-on-light, #ffffff); }
  [data-theme-mode="dark"]  .alert-card { --color-on: var(--color-on-dark,  #1a1a1a); }
  [data-theme-mode="dark"] .alert-card { --wac-progress-fill-opacity: 0.14; }
  .alert-card:last-child {
    margin-bottom: 0;
  }
  .alert-card.tappable {
    cursor: pointer;
  }
  .alert-card.tappable:focus-visible {
    outline: 2px solid var(--wac-focus-ring, var(--primary-color));
    outline-offset: 2px;
  }
  .alert-card::before {
    content: "";
    position: absolute;
    left: 0; top: 0; bottom: 0;
    width: 6px;
    background: var(--color);
  }
  .alert-card.severity-extreme,
  .alert-card.severity-severe {
    border-color: var(--color);
  }
  .pulse-ring {
    position: absolute;
    inset: 0;
    border-radius: inherit;
    pointer-events: none;
    z-index: 0;
    box-shadow: inset 0 0 0 2px var(--wac-fg);
    opacity: 0;
    animation: pulse-ring 2s ease-in-out infinite;
  }
  .alert-header-row {
    display: flex;
    align-items: center;
    padding: 12px 16px;
    gap: 16px;
  }
  .icon-box {
    display: flex;
    align-items: center;
    justify-content: center;
    background: rgba(var(--color-rgb), 0.1);
    color: var(--wac-fg);
    width: calc(44px * var(--wac-scale, 1));
    height: calc(44px * var(--wac-scale, 1));
    border-radius: 50%;
    flex-shrink: 0;
    box-sizing: border-box;
    border: 2px solid transparent;
    transition: border 0.2s, background 0.2s, color 0.2s;
  }
  .active .icon-box {
    border-color: var(--color);
    background: rgba(var(--color-rgb), 0.12);
  }
  .expired .icon-box {
    border-color: var(--divider-color);
    opacity: 0.5;
  }
  .expired {
    opacity: 0.6;
  }
  .preparation .icon-box {
    border: 2px dashed var(--color);
  }
  .icon-border-dashed .icon-box {
    border-style: dashed;
  }
  .icon-border-solid .icon-box {
    border-style: solid;
  }
  .icon-box ha-icon { --mdc-icon-size: calc(26px * var(--wac-scale, 1)); }
  .info-box { flex-grow: 1; }
  .title-row { margin-bottom: 4px; }
  .alert-title {
    font-size: calc(1.15rem * var(--wac-scale, 1));
    font-weight: 600;
    line-height: 1.2;
    color: var(--primary-text-color);
  }
  .alert-headline {
    font-size: calc(0.8rem * var(--wac-scale, 1));
    line-height: 1.3;
    color: var(--secondary-text-color);
    margin-bottom: 4px;
  }
  .area-desc {
    display: flex;
    align-items: flex-start;
    gap: 4px;
    font-size: calc(0.8rem * var(--wac-scale, 1));
    line-height: 1.4;
    color: var(--secondary-text-color);
    margin-bottom: 6px;
    max-width: 100%;
    opacity: 0.85;
  }
  .area-desc ha-icon {
    flex-shrink: 0;
    margin-top: 1px;
    --mdc-icon-size: calc(13px * var(--wac-scale, 1));
    width: calc(13px * var(--wac-scale, 1));
    height: calc(13px * var(--wac-scale, 1));
    opacity: 0.7;
  }
  .area-desc-text {
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }
  .compact .alert-expanded .alert-headline {
    padding: 4px 12px 0;
    margin-bottom: 2px;
  }
  .compact .alert-expanded .area-desc {
    padding: 4px 12px 0;
    margin-bottom: 4px;
  }
  .badges-row {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }
  .badge {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    line-height: 1;
    font-size: calc(0.75rem * var(--wac-scale, 1));
    padding: 2px 8px;
    border-radius: 12px;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }
  .severity-badge {
    background: var(--color);
    color: var(--color-on);
    font-weight: 700;
  }
  .certainty-badge {
    background: var(--secondary-background-color);
    color: var(--secondary-text-color);
    border: 1px solid var(--divider-color);
  }
  .phase-badge {
    background: var(--secondary-background-color);
    color: var(--secondary-text-color);
    border: 1px solid var(--divider-color);
  }
  .event-code-badge {
    background: var(--secondary-background-color);
    color: var(--secondary-text-color);
    border: 1px solid var(--divider-color);
    font-family: monospace;
    text-transform: none;
    letter-spacing: 1px;
  }
  .badge-inferred {
    font-style: italic;
  }
  .badge-inferred::before {
    content: '~';
    opacity: 0.6;
    margin-right: 1px;
  }
  .zones-badge {
    background: transparent;
    color: var(--secondary-text-color);
    border: none;
    padding: 2px 0;
    font-weight: 400;
  }
  .zones-badge::before { content: '('; opacity: 0.5; }
  .zones-badge::after { content: ')'; opacity: 0.5; }
  .progress-section {
    padding: 0 16px 16px 16px;
  }
  .progress-labels {
    display: flex;
    justify-content: space-between;
    align-items: stretch;
    font-size: calc(0.85rem * var(--wac-scale, 1));
    color: var(--primary-text-color);
    margin-bottom: 6px;
  }
  .label-left, .label-center, .label-right {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .label-sub {
    font-size: calc(0.7rem * var(--wac-scale, 1));
    color: var(--secondary-text-color);
    text-transform: uppercase;
  }
  .label-center {
    text-align: center;
    font-weight: bold;
    color: var(--wac-fg);
    white-space: nowrap;
  }
  .label-right { text-align: right; }
  .progress-track {
    height: 8px;
    background: var(--secondary-background-color);
    border-radius: 4px;
    overflow: hidden;
    position: relative;
  }
  .progress-fill {
    height: 100%;
    position: absolute;
    top: 0;
    overflow: hidden;
    transition: width 0.3s ease;
  }
  .active .progress-fill {
    background-color: var(--wac-progress-fg);
  }
  .expired .progress-fill {
    background-color: var(--divider-color);
  }
  .preparation .progress-fill {
    background-color: var(--wac-progress-fg);
    --wac-flow: -1;
  }
  .deco-striped .progress-fill {
    background-color: transparent;
  }
  .deco-solid .progress-fill,
  .compact .deco-solid.alert-card::before {
    background-image: none;
    animation: none;
  }
  .deco-striped .progress-fill::after,
  .deco-shimmer .progress-fill::after {
    content: "";
    position: absolute;
    top: 0;
    bottom: 0;
    left: -100%;
    right: -100%;
  }
  .deco-striped .progress-fill::after,
  .compact .deco-striped.alert-card::before {
    background-image: linear-gradient(
      -45deg,
      var(--wac-progress-fg) 25%,
      transparent 25%,
      transparent 50%,
      var(--wac-progress-fg) 50%,
      var(--wac-progress-fg) 75%,
      transparent 75%
    );
    background-size: var(--wac-stripe-tile, 24px) var(--wac-stripe-tile, 24px);
    animation: stripe-march var(--wac-stripe-dur, 6s) steps(var(--wac-stripe-steps, 24)) infinite;
  }
  @media (min-resolution: 2dppx) {
    .deco-striped .progress-fill::after { --wac-stripe-steps: 48; }
    .compact .deco-striped.alert-card::before { --wac-stripe-steps: 24; }
  }
  @media (min-resolution: 3dppx) {
    .deco-striped .progress-fill::after { --wac-stripe-steps: 72; }
    .compact .deco-striped.alert-card::before { --wac-stripe-steps: 36; }
  }
  .deco-shimmer .progress-fill::after,
  .compact .deco-shimmer.alert-card::before {
    background-image: linear-gradient(90deg, transparent 0%, rgba(255,255,255,0.3) 50%, transparent 100%);
    background-size: 13.333% 100%;
    background-position: 50% 0;
    background-repeat: no-repeat;
    animation: fill-shimmer 5s ease-in-out infinite;
  }
  .deco-pulse .progress-fill,
  .compact .deco-pulse.alert-card::before {
    animation: ongoing-pulse 5s infinite;
  }
  .alert-details-section {
    border-top: 1px solid var(--divider-color);
    background: rgba(var(--rgb-primary-text-color), 0.02);
  }
  .details-summary {
    padding: 10px 16px;
    font-size: calc(0.9rem * var(--wac-scale, 1));
    font-weight: 500;
    color: var(--secondary-text-color);
    cursor: pointer;
    display: flex;
    justify-content: space-between;
    align-items: center;
    transition: background 0.2s;
    user-select: none;
  }
  .details-summary:hover {
    background: rgba(var(--color-rgb), 0.05);
    color: var(--primary-text-color);
  }
  .chevron {
    transition: transform 0.2s;
  }
  .chevron.expanded {
    transform: rotate(180deg);
  }
  .details-content {
    padding: 16px;
    font-size: calc(0.9rem * var(--wac-scale, 1));
  }
  .meta-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(100px, 1fr));
    gap: 12px;
    margin-bottom: 16px;
    padding-bottom: 12px;
    border-bottom: 1px dashed var(--divider-color);
  }
  .meta-item { display: flex; flex-direction: column; }
  .meta-label {
    font-size: calc(0.7rem * var(--wac-scale, 1));
    color: var(--secondary-text-color);
    text-transform: uppercase;
  }
  .meta-value {
    font-weight: 500;
    color: var(--primary-text-color);
  }
  .area-toggle {
    align-self: flex-start;
    background: transparent;
    border: none;
    padding: 0;
    margin: 0;
    font: inherit;
    font-size: calc(0.8rem * var(--wac-scale, 1));
    color: var(--secondary-text-color);
    cursor: pointer;
    text-decoration: underline dotted;
    text-underline-offset: 2px;
  }
  .area-toggle:hover,
  .area-toggle:focus-visible {
    color: var(--primary-text-color);
    outline: none;
  }
  .meta-relative {
    font-size: calc(0.75rem * var(--wac-scale, 1));
    color: var(--secondary-text-color);
    font-style: italic;
  }
  .alert-geometry {
    display: block;
    width: 100%;
    max-width: 260px;
    height: 120px;
    margin: 0 auto 16px;
    overflow: visible;
  }
  .alert-geometry .geometry-frame {
    fill: rgba(var(--color-rgb), 0.04);
    stroke: var(--divider-color);
    stroke-width: 1px;
    vector-effect: non-scaling-stroke;
  }
  .alert-geometry .geometry-fill {
    fill: rgba(var(--color-rgb), 0.18);
    stroke: none;
  }
  .alert-geometry .geometry-shape {
    fill: none;
    stroke: var(--wac-fg, var(--color));
    stroke-width: 3px;
    stroke-linejoin: round;
    vector-effect: non-scaling-stroke;
  }
  .alert-geometry.point .geometry-frame {
    fill: none;
  }
  .alert-geometry .geometry-marker {
    fill: none;
    stroke: var(--wac-fg, var(--color));
    stroke-width: 10px;
    stroke-linecap: round;
    vector-effect: non-scaling-stroke;
  }
  .alert-geometry .geometry-marker-casing {
    fill: none;
    stroke: rgba(255, 255, 255, 0.85);
    stroke-width: 14px;
    stroke-linecap: round;
    vector-effect: non-scaling-stroke;
  }
  .alert-geometry .geometry-reference-ring {
    fill: none;
    stroke: var(--secondary-text-color);
    stroke-width: 8px;
    stroke-linecap: round;
    vector-effect: non-scaling-stroke;
  }
  .alert-geometry .geometry-reference-core {
    fill: none;
    stroke: var(--wac-surface, var(--card-background-color, #fff));
    stroke-width: 4px;
    stroke-linecap: round;
    vector-effect: non-scaling-stroke;
  }
  .alert-geometry-map {
    position: relative;
    display: block;
    width: 100%;
    max-width: 320px;
    max-height: 220px;
    margin: 0 auto 16px;
    border-radius: 8px;
    overflow: hidden;
    border: 1px solid var(--divider-color);
  }
  .alert-geometry.map {
    display: block;
    width: 100%;
    height: 100%;
    margin: 0;
    max-width: none;
    overflow: hidden;
  }
  .alert-geometry.map image {
    image-rendering: auto;
  }
  .alert-geometry.map .geometry-tiles {
    filter: var(--map-filter, none);
  }
  .alert-geometry.map.dark .geometry-tiles {
    filter: var(--map-filter, invert(0.9) hue-rotate(170deg) brightness(1.5) contrast(1.2) saturate(0.3));
  }
  .alert-geometry.map .geometry-frame {
    fill: none;
    stroke: rgba(var(--rgb-primary-text-color, 128, 128, 128), 0.25);
  }
  .alert-geometry.map .geometry-fill {
    fill: rgba(var(--color-rgb), 0.22);
  }
  .alert-geometry.map .geometry-shape {
    stroke-width: 4px;
  }
  .alert-geometry.map .geometry-shape-casing {
    fill: none;
    stroke: rgba(255, 255, 255, 0.85);
    stroke-width: 8px;
    stroke-linejoin: round;
    vector-effect: non-scaling-stroke;
  }
  .alert-geometry.map .geometry-marker {
    stroke-width: 9px;
  }
  .alert-geometry.map .geometry-reference-core {
    stroke: rgba(255, 255, 255, 0.95);
  }
  .geometry-attrib {
    position: absolute;
    right: 0;
    bottom: 0;
    font-size: 9px;
    line-height: 1.2;
    padding: 1px 4px;
    color: #333;
    background: rgba(255, 255, 255, 0.7);
    border-top-left-radius: 4px;
    pointer-events: none;
  }
  .text-block { margin-bottom: 16px; }
  .text-label {
    font-weight: 600;
    margin-bottom: 4px;
    color: var(--primary-text-color);
  }
  .text-body {
    white-space: pre-wrap;
    color: var(--secondary-text-color);
    line-height: 1.5;
    background: var(--primary-background-color);
    padding: 10px;
    border-radius: 8px;
    border: 1px solid var(--divider-color);
  }
  .provider-hint {
    font-size: calc(0.7rem * var(--wac-scale, 1));
    color: var(--secondary-text-color);
    letter-spacing: 0.5px;
    opacity: 0.5;
    margin-right: 6px;
    flex-shrink: 0;
  }
  .provider-hint::after {
    content: '·';
    margin-left: 6px;
    opacity: 0.6;
  }
  .footer-link { text-align: right; margin-top: 10px; }
  .footer-link a {
    color: var(--wac-fg);
    text-decoration: none;
    font-weight: 500;
    font-size: calc(0.85rem * var(--wac-scale, 1));
  }
  .dismiss-button {
    background: transparent;
    border: none;
    cursor: pointer;
    padding: 0;
    margin: 0;
    flex-shrink: 0;
    width: calc(24px * var(--wac-scale, 1));
    height: calc(24px * var(--wac-scale, 1));
    border-radius: 50%;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    color: var(--secondary-text-color);
    opacity: 0.6;
    transition: opacity 0.2s, background 0.2s;
    --mdc-icon-size: calc(18px * var(--wac-scale, 1));
  }
  .dismiss-button:hover,
  .dismiss-button:focus-visible {
    opacity: 1;
    background: rgba(var(--rgb-primary-text-color, 128, 128, 128), 0.08);
    outline: none;
  }
  .alert-header-row:not(.compact-row) > .dismiss-button {
    position: absolute;
    top: 6px;
    right: 6px;
    margin-left: 0;
  }
  .compact-row > .dismiss-button {
    margin-left: 4px;
  }
  .dismiss-button.labeled {
    border-left: 1px solid var(--divider-color);
    border-bottom: 1px solid var(--divider-color);
    border-radius: 12px;
    padding: 2px 8px 2px 4px;
    color: var(--secondary-text-color);
    opacity: 1;
    gap: 4px;
    font-size: calc(0.78rem * var(--wac-scale, 1));
    width: auto;
    height: auto;
    --mdc-icon-size: calc(16px * var(--wac-scale, 1));
  }
  .dismiss-button.labeled:hover,
  .dismiss-button.labeled:focus-visible {
    background: rgba(var(--rgb-primary-text-color, 128, 128, 128), 0.08);
    opacity: 1;
  }
  .alert-header-row:not(.compact-row) > .dismiss-button.labeled {
    position: absolute;
    top: 0px;
    right: 0px;
    margin-left: 0;
  }
  .compact-row > .dismiss-button.labeled {
    border: none;
    border-radius: 50%;
    padding: 0;
    color: var(--secondary-text-color);
    gap: 0;
    font-size: inherit;
    width: calc(24px * var(--wac-scale, 1));
    height: calc(24px * var(--wac-scale, 1));
    --mdc-icon-size: calc(18px * var(--wac-scale, 1));
  }
  .compact-row > .dismiss-button.labeled span {
    display: none;
  }
  .alert-card.swipe-enabled {
    touch-action: pan-y;
    cursor: grab;
  }
  .alert-card.swiping {
    transition: none !important;
    user-select: none;
    cursor: grabbing;
  }
  .alert-card.swipe-exit {
    transform: translateX(-110%) !important;
    opacity: 0 !important;
    transition: transform 0.2s ease-in, opacity 0.2s ease-in !important;
  }
  @media (prefers-reduced-motion: reduce) {
    .alert-card.swipe-exit {
      transition: none !important;
    }
  }
  .compact .alert-card {
    margin-bottom: var(--wac-alert-gap, 4px);
    border-radius: var(--wac-alert-border-radius, 8px);
  }
  .compact .alert-card:last-child {
    margin-bottom: 0;
  }
  .compact .alert-card::before {
    display: block;
    top: auto;
    bottom: 0;
    left: -100%;
    right: -100%;
    width: auto;
    height: 4px;
    border-radius: 0;
    z-index: 1;
    --wac-stripe-tile: 12px;
    --wac-stripe-steps: 12;
    --wac-stripe-dur: 3s;
  }
  .compact .alert-header-row.compact-row {
    padding: 8px 12px;
    gap: 10px;
    cursor: pointer;
    user-select: none;
  }
  .compact .alert-header-row.compact-row:hover {
    background: rgba(var(--color-rgb), 0.05);
  }
  .compact .icon-box {
    width: calc(32px * var(--wac-scale, 1));
    height: calc(32px * var(--wac-scale, 1));
  }
  .compact .icon-box ha-icon {
    --mdc-icon-size: calc(18px * var(--wac-scale, 1));
  }
  .compact .alert-title {
    font-size: calc(0.95rem * var(--wac-scale, 1));
    flex-grow: 1;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .compact-time {
    font-size: calc(0.8rem * var(--wac-scale, 1));
    color: var(--wac-fg);
    font-weight: 600;
    white-space: nowrap;
    flex-shrink: 0;
  }
  .compact-chevron {
    color: var(--secondary-text-color);
    transition: transform 0.2s;
    flex-shrink: 0;
    --mdc-icon-size: calc(20px * var(--wac-scale, 1));
  }
  .compact-chevron.expanded {
    transform: rotate(180deg);
  }
  .compact .alert-expanded {
    padding-top: 4px;
    border-top: 1px solid var(--divider-color);
  }
  .compact .alert-card::after {
    content: "";
    position: absolute;
    bottom: 0;
    left: 0;
    width: var(--progress, 0%);
    height: 4px;
    background: var(--secondary-background-color);
    z-index: 2;
  }
  .compact .ongoing.alert-card::after {
    width: 100%;
    z-index: 0;
  }
  .compact .active.alert-card::before {
    background-color: var(--wac-progress-fg);
  }
  .compact .expired.alert-card::before {
    background-color: var(--divider-color);
  }
  .compact .preparation.alert-card::before {
    background-color: var(--wac-progress-fg);
    --wac-flow: -1;
  }
  .compact .preparation.deco-striped.alert-card::before,
  .compact .active.deco-striped.alert-card::before,
  .compact .ongoing.deco-striped.alert-card::before {
    background-color: var(--secondary-background-color);
  }
  .compact .ongoing.alert-card::before {
    background-color: var(--wac-progress-fg);
  }
  .timeline-body {
    --wac-tl-gutter: clamp(96px, 40%, 280px);
    --wac-tl-row: calc(36px * var(--wac-scale, 1));
    --wac-tl-axis: calc(18px * var(--wac-scale, 1));
    --wac-tl-gap: 4px;
    --wac-tl-bar: calc(10px * var(--wac-scale, 1));
    --wac-tl-arrow-len: calc(7px * var(--wac-scale, 1));
    --wac-tl-now-color: var(--primary-text-color);
    padding: 12px 16px;
    display: flex;
    flex-direction: column;
    gap: var(--wac-tl-gap);
  }
  .timeline-body.headed {
    padding-top: 4px;
  }
  .timeline-axis,
  .timeline .alert-card {
    display: grid;
    grid-template-columns: var(--wac-tl-gutter) minmax(0, 1fr);
    align-items: center;
    column-gap: 10px;
  }
  .timeline-body.dismissable .timeline-axis,
  .timeline-body.dismissable .alert-card {
    grid-template-columns: var(--wac-tl-gutter) minmax(0, 1fr) auto;
  }
  .timeline-dismiss-spacer {
    width: calc(24px * var(--wac-scale, 1));
  }
  .timeline .alert-card {
    margin: 0;
    padding: 0;
    border: none;
    border-radius: var(--wac-alert-border-radius, 8px);
    box-shadow: none;
    background: transparent;
    min-height: var(--wac-tl-row);
    overflow: visible;
  }
  .timeline .alert-card::before,
  .timeline .alert-card::after {
    content: none;
  }
  .timeline .alert-card.tappable:hover {
    background: rgba(var(--color-rgb), 0.05);
  }
  .timeline-gutter {
    display: flex;
    align-items: center;
    gap: 8px;
    min-width: 0;
  }
  .timeline-gutter-text {
    display: flex;
    flex-direction: column;
    min-width: 0;
    line-height: 1.25;
  }
  .timeline-time {
    font-size: calc(0.7rem * var(--wac-scale, 1));
    color: var(--secondary-text-color);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .timeline .icon-box {
    position: relative;
    width: calc(28px * var(--wac-scale, 1));
    height: calc(28px * var(--wac-scale, 1));
  }
  .timeline .icon-box ha-icon {
    --mdc-icon-size: calc(16px * var(--wac-scale, 1));
  }
  .timeline .alert-title {
    font-size: calc(0.9rem * var(--wac-scale, 1));
    font-weight: 500;
    min-width: 0;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .timeline .severity-extreme .alert-title,
  .timeline .severity-severe .alert-title {
    font-weight: 600;
  }
  .timeline-lane {
    position: relative;
    height: var(--wac-tl-row);
    min-width: 0;
  }
  .timeline-lane::after {
    content: "";
    position: absolute;
    top: calc(-1 * var(--wac-tl-gap));
    bottom: 0;
    left: var(--wac-tl-now, 11.111%);
    width: 2px;
    margin-left: -1px;
    background: var(--wac-tl-now-color);
    opacity: 0.7;
    pointer-events: none;
    z-index: 2;
  }
  .timeline-bar {
    position: absolute;
    top: 50%;
    height: var(--wac-tl-bar);
    margin-top: calc(var(--wac-tl-bar) / -2);
    min-width: 2px;
    border-radius: calc(var(--wac-tl-bar) / 2);
    background-color: var(--wac-progress-fg);
    z-index: 1;
  }
  .timeline .preparation .timeline-bar {
    background-color: var(--secondary-background-color);
    background-image: linear-gradient(
      -45deg,
      var(--wac-progress-fg) 25%,
      transparent 25%,
      transparent 50%,
      var(--wac-progress-fg) 50%,
      var(--wac-progress-fg) 75%,
      transparent 75%
    );
    background-size: var(--wac-tl-bar) var(--wac-tl-bar);
  }
  .timeline .expired .timeline-bar {
    background-color: var(--divider-color);
  }
  .timeline-span {
    position: absolute;
    top: 0;
    bottom: 0;
    left: calc(-1 * var(--wac-tl-arrow-len));
    right: calc(-1 * var(--wac-tl-arrow-len));
  }
  .timeline-span-lane {
    position: absolute;
    top: 0;
    bottom: 0;
    left: var(--wac-tl-arrow-len);
    right: var(--wac-tl-arrow-len);
  }
  .timeline-row:not(.expired) .timeline-span {
    --wac-tl-elapsed: calc(var(--wac-tl-arrow-len) + (100% - 2 * var(--wac-tl-arrow-len)) * var(--wac-tl-now-f, 0.11111));
    -webkit-mask-image: linear-gradient(to right, rgba(0, 0, 0, 0.4) var(--wac-tl-elapsed), #000 var(--wac-tl-elapsed));
    mask-image: linear-gradient(to right, rgba(0, 0, 0, 0.4) var(--wac-tl-elapsed), #000 var(--wac-tl-elapsed));
  }
  .timeline .severity-extreme,
  .timeline .severity-severe {
    --wac-tl-bar: calc(14px * var(--wac-scale, 1));
  }
  .timeline-day-line {
    position: absolute;
    top: calc(-1 * var(--wac-tl-gap));
    bottom: 0;
    width: 1px;
    background: var(--divider-color);
    pointer-events: none;
  }
  .timeline .ongoing .timeline-span {
    animation: ongoing-pulse 5s infinite;
  }
  .timeline-bar.clip-start {
    border-top-left-radius: 0;
    border-bottom-left-radius: 0;
  }
  .timeline-bar.clip-end {
    border-top-right-radius: 0;
    border-bottom-right-radius: 0;
  }
  .timeline-clip {
    --wac-tl-arrow: calc(var(--wac-tl-bar) / 2 + 2px);
    position: absolute;
    top: 50%;
    z-index: 1;
    width: 0;
    height: 0;
    margin-top: calc(-1 * var(--wac-tl-arrow));
    border-top: var(--wac-tl-arrow) solid transparent;
    border-bottom: var(--wac-tl-arrow) solid transparent;
  }
  .timeline-clip.start {
    left: calc(1px - var(--wac-tl-arrow-len));
    border-right: var(--wac-tl-arrow-len) solid var(--wac-progress-fg);
  }
  .timeline-clip.end {
    right: calc(1px - var(--wac-tl-arrow-len));
    border-left: var(--wac-tl-arrow-len) solid var(--wac-progress-fg);
  }
  .timeline .expired .timeline-clip.start { border-right-color: var(--divider-color); }
  .timeline .expired .timeline-clip.end { border-left-color: var(--divider-color); }
  .timeline-bar.off-axis {
    display: none;
  }
  .timeline-bar.open-end {
    --wac-tl-fade-mid: calc(var(--wac-tl-fade-from, 0%) + (100% - var(--wac-tl-fade-from, 0%)) * 0.25);
    border-top-right-radius: 0;
    border-bottom-right-radius: 0;
    -webkit-mask-image: linear-gradient(to right, #000 var(--wac-tl-fade-from, 0%), rgba(0, 0, 0, 0.35) var(--wac-tl-fade-mid), transparent 100%);
    mask-image: linear-gradient(to right, #000 var(--wac-tl-fade-from, 0%), rgba(0, 0, 0, 0.35) var(--wac-tl-fade-mid), transparent 100%);
  }
  .timeline-axis {
    font-size: calc(0.7rem * var(--wac-scale, 1));
    color: var(--secondary-text-color);
  }
  .timeline-axis .timeline-lane {
    height: var(--wac-tl-axis);
  }
  .timeline-axis .timeline-lane::after {
    content: none;
  }
  .timeline-tick {
    position: absolute;
    top: 0;
    padding-left: 3px;
    line-height: var(--wac-tl-axis);
    white-space: nowrap;
  }
  .timeline-tick::before {
    content: "";
    position: absolute;
    left: 0;
    bottom: 0;
    width: 1px;
    height: 4px;
    background: currentColor;
    opacity: 0.6;
  }
  .timeline-tick.edge {
    padding-left: 0;
    padding-right: 3px;
    transform: translateX(-100%);
  }
  .timeline-tick.edge::before {
    left: auto;
    right: 0;
  }
  .timeline-tick.quiet {
    padding: 0;
  }
  .timeline-tick.day {
    font-weight: 600;
    color: var(--primary-text-color);
  }
  .timeline-now-label {
    position: absolute;
    top: 0;
    left: var(--wac-tl-now, 11.111%);
    padding-left: 6px;
    line-height: var(--wac-tl-axis);
    white-space: nowrap;
    font-weight: 500;
    color: var(--primary-text-color);
  }
  .timeline-now-head {
    position: absolute;
    bottom: -3px;
    left: var(--wac-tl-now, 11.111%);
    width: 0;
    height: 0;
    margin-left: -5px;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 6px solid var(--wac-tl-now-color);
    z-index: 3;
  }
  .fill-mode-background:not(.compact) .alert-card::after {
    content: "";
    position: absolute;
    top: 0;
    bottom: 0;
    left: var(--progress, 0%);
    right: 0;
    z-index: 0;
    background: var(--wac-progress-fill-color);
    opacity: var(--wac-progress-fill-opacity);
    transition: left 0.3s ease;
    pointer-events: none;
  }
  .fill-mode-background:not(.compact) .expired.alert-card::after {
    left: 0;
    opacity: var(--wac-progress-fill-expired-opacity);
  }
  .fill-mode-background .progress-track {
    display: none;
  }
  .fill-mode-background.compact .alert-card::before {
    top: 0;
    height: auto;
    left: var(--progress, 0%);
    right: 0;
    transform: none;
    z-index: 0;
    opacity: var(--wac-progress-fill-opacity);
    background-image: none;
    animation: none;
  }
  .fill-mode-background.compact .active.alert-card::before,
  .fill-mode-background.compact .preparation.alert-card::before,
  .fill-mode-background.compact .ongoing.alert-card::before {
    background-color: var(--wac-progress-fill-color);
  }
  .fill-mode-background.compact .expired.alert-card::before {
    left: 0;
    background-color: var(--wac-progress-fill-color);
    opacity: var(--wac-progress-fill-expired-opacity);
  }
  .fill-mode-background.compact .alert-card::after {
    display: none;
  }
  .fill-mode-background .alert-header-row,
  .fill-mode-background .alert-expanded,
  .fill-mode-background .progress-section,
  .fill-mode-background .alert-details-section {
    position: relative;
    z-index: 1;
  }
  .no-animations .alert-card {
    animation: none !important;
  }
  .no-animations .pulse-ring {
    display: none;
  }
  .no-animations .timeline-span {
    animation: none !important;
  }
  .editor-still .timeline-span {
    animation: none !important;
  }
  .no-animations .progress-fill,
  .no-animations .progress-fill::after,
  .no-animations .alert-card::before,
  .no-animations .alert-card::after {
    animation: none !important;
    transition: none !important;
  }
  .no-animations .deco-shimmer .progress-fill::after,
  .no-animations.compact:not(.fill-mode-background) .deco-shimmer.alert-card::before {
    transform: translateX(calc(var(--wac-flow, 1) * -16.667%)) !important;
  }
  .preview-label {
    text-align: center;
    font-size: calc(0.75rem * var(--wac-scale, 1));
    font-style: italic;
    color: var(--secondary-text-color);
    padding: 8px 16px 0;
    opacity: 0.7;
  }
  dialog.detail-dialog {
    width: min(560px, 92vw);
    max-width: min(560px, 92vw);
    max-height: 86vh;
    padding: 0;
    border: none;
    border-radius: var(--ha-card-border-radius, 12px);
    background: var(--ha-card-background, var(--card-background-color, #fff));
    color: var(--primary-text-color);
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.35);
    overflow: hidden;
  }
  dialog.detail-dialog::backdrop {
    background: rgba(0, 0, 0, 0.55);
  }
  .detail-dialog-close {
    flex: none;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: calc(32px * var(--wac-scale, 1));
    height: calc(32px * var(--wac-scale, 1));
    padding: 0;
    margin: 0;
    border: none;
    border-radius: 50%;
    background: transparent;
    color: var(--secondary-text-color);
    cursor: pointer;
  }
  .detail-dialog-close:hover {
    background: var(--secondary-background-color);
  }
  .detail-dialog-close:focus-visible {
    outline: 2px solid var(--wac-focus-ring, var(--primary-color));
    outline-offset: 2px;
  }
  .detail-dialog-close ha-icon {
    --mdc-icon-size: calc(20px * var(--wac-scale, 1));
  }
  .detail-dialog-body {
    max-height: 86vh;
    overflow-y: auto;
    overscroll-behavior: contain;
  }
  .detail-dialog-body .alert-card {
    margin-bottom: 0;
    border: none;
    border-radius: 0;
    box-shadow: none;
  }
  .no-alerts {
    padding: 20px;
    text-align: center;
    font-style: italic;
    color: var(--secondary-text-color);
  }
  .no-alerts ha-icon {
    margin-bottom: 10px;
  }
  .no-alerts-caveat {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 6px;
    margin-top: 12px;
    font-style: normal;
    font-size: 0.9em;
    color: var(--primary-text-color);
  }
  .no-alerts-caveat ha-icon {
    color: var(--warning-color);
    --mdc-icon-size: 16px;
    margin-bottom: 0;
  }
`;var ms;const hs=6e4,gs=10;function _s(){let e=document.createElement(`div`);return e.setConfig=()=>void 0,e.style.padding=`16px`,e.textContent=W(`card.editor_missing`,document.documentElement.lang||`en`,{file:`weather-alerts-card-editor.js`}),e}console.info(`%c  WEATHER-ALERTS-CARD  %c  Version 3.13.2  `,`color: white; background: #555; font-weight: bold;`,`color: white; background: #007acc; font-weight: bold;`);const vs={nws:`NWS`,bom:`BoM`,meteoalarm:`MeteoAlarm`,dwd:`DWD`,meteoswiss:`MeteoSwiss`,eccc:`Environment Canada`,pirateweather:`Pirate Weather`,cap:`CAP`,nsw_rfs:`NSW RFS`,inmet:`INMET`,nina:`NINA`,msn:`MSN Weather`},ys={nws:`NWS`,bom:`BoM`,meteoalarm:`MA`,dwd:`DWD`,meteoswiss:`MS`,eccc:`EC`,pirateweather:`PW`,cap:`CAP`,nsw_rfs:`RFS`,inmet:`INMET`,nina:`NINA`,msn:`MSN`},bs=/* @__PURE__ */ new Set([`button`,`scene`,`script`,`input_button`]),xs=`sensor.nws_alerts_alerts`;function Ss(){let e=Date.now()/1e3,t=3600;return[{id:`preview-1`,event:`Gentle Wind Watch`,severity:`minor`,severityLabel:`Minor`,certainty:`Possible`,urgency:`Future`,sentTs:e-t,onsetTs:e+t,endsTs:e+6*t,description:`A gentle breeze may arrive later. This is sample data showing an upcoming alert.`,instruction:``,url:``,headline:`Gentle Wind Watch for Sampletown County`,areaDesc:`Sampletown County`,zones:[`SAMPLE02`],eventCode:`WIA`,provider:`nws`,phase:``,severityInferred:!0,certaintyInferred:!1},{id:`preview-2`,event:`Sunshine Heat Advisory`,severity:`moderate`,severityLabel:`Moderate`,certainty:`Likely`,urgency:`Expected`,sentTs:e-2*t,onsetTs:e-t,endsTs:e+2*t,description:`This is a sample alert demonstrating the card layout. No action required.`,instruction:`Enjoy the weather! This is placeholder data for the card preview.`,url:``,headline:`Sunshine Heat Advisory for Pleasantville`,areaDesc:`Pleasantville, USA`,zones:[`SAMPLE01`],eventCode:`HTA`,provider:`nws`,phase:`Update`,severityInferred:!1,certaintyInferred:!1},{id:`preview-3`,event:`Frost Advisory`,severity:`minor`,severityLabel:`Minor`,certainty:`Likely`,urgency:`Expected`,sentTs:e-8*t,onsetTs:e-6*t,endsTs:e-2*t,description:`A light frost occurred overnight. This is sample data showing an expired alert.`,instruction:``,url:``,headline:`Frost Advisory expired for Pleasantville`,areaDesc:`Pleasantville, USA`,zones:[`SAMPLE01`],eventCode:`FRA`,provider:`nws`,phase:``,severityInferred:!1,certaintyInferred:!0}]}let $=ms=class extends ze{constructor(...e){super(...e),this._expandedAlerts=/* @__PURE__ */ new Map,this._forcePreview=!1,this._detailPopupAlertId=null,this._dismissals=/* @__PURE__ */ new Map,this._dismissalsScope=``,this._swipeState=null,this._swipeStartX=0,this._swipeStartY=0,this._swipeCurrentDx=0,this._swipeRAF=null,this._swipePointerId=null,this._swipeExitTimeout=null,this._swipeJustDragged=!1,this._swipeExiting=null,this._registryEntries=null,this._geometryCache=/* @__PURE__ */ new Map,this._geometryMisses=/* @__PURE__ */ new Map,this._geometryInFlight=/* @__PURE__ */ new Set,this._mapTilesToken=null,this._mapTilesInFlight=!1,this._mapTilesTimer=null,this._onMapTilesReady=()=>this._refreshMapTilesToken(),this._clockTimer=null,this._onClockTick=()=>{this._clockTimer=null,this.requestUpdate()},this._onVisibilityChange=()=>{document.hidden?this._teardownClock():this.requestUpdate()},this._hostPx=0,this._hostObserver=null,this._now=Date.now()/1e3,this._alerts=[],this._timelineLanePx=0,this._timelineLaneObserver=null,this._timelineLaneEl=null,this._motionQuery=window.matchMedia(`(prefers-reduced-motion: reduce)`),this._onMotionChange=()=>this.requestUpdate(),this._pendingDismissals=null,this._dismissalReconcileScheduled=!1}connectedCallback(){super.connectedCallback(),this._motionQuery.addEventListener(`change`,this._onMotionChange),this._config&&(this._dismissalsScope=``,this._reloadDismissalsIfScopeChanged()),this._maybeSubscribeRegistry(),this._maybeAcquireMapTilesToken(),document.addEventListener(`visibilitychange`,this._onVisibilityChange),this._unsubscribeActionDetails=fo(()=>this.requestUpdate()),this._observeHost(),this.hasUpdated&&this.requestUpdate(),this._maybeObserveTimelineLane()}disconnectedCallback(){var e,t,n;super.disconnectedCallback(),this._motionQuery.removeEventListener(`change`,this._onMotionChange),(e=this._unsubscribeDismissals)==null||e.call(this),this._unsubscribeDismissals=void 0,this._teardownRegistrySubscription(),this._teardownMapTilesToken(),document.removeEventListener(`visibilitychange`,this._onVisibilityChange),(t=this._unsubscribeActionDetails)==null||t.call(this),this._unsubscribeActionDetails=void 0,this._teardownClock(),(n=this._hostObserver)==null||n.disconnect(),this._hostObserver=null,this._teardownTimelineLaneObserver(),this._geometryInFlight.clear(),this._swipeRAF!==null&&(cancelAnimationFrame(this._swipeRAF),this._swipeRAF=null),this._swipeExitTimeout!==null&&(clearTimeout(this._swipeExitTimeout),this._swipeExitTimeout=null),this._swipeState=null,this._swipeExiting=null,this._hasStateKeySources()&&ms._editorExpandedState.set(this._entityStateKey(),this._expandedAlerts)}willUpdate(e){super.willUpdate(e),this._now=Date.now()/1e3,this._alerts=this._getAlerts(!0,this._now)}updated(e){super.updated(e),(e.has(`hass`)||e.has(`_config`))&&this.isConnected&&(this._maybeSubscribeRegistry(),this._maybeAcquireMapTilesToken()),this.isConnected&&(this._maybeFetchGeometry(),this._maybeFetchActionDetails()),this._armClock(),this._maybeObserveTimelineLane();let t=this._detailPopupEl;this._detailPopupAlertId&&!t?this._closeDetailPopup():t&&!t.open&&(typeof t.showModal==`function`?t.showModal():t.setAttribute(`open`,``))}_maybeSubscribeRegistry(){var e,t;if(yo(this._config).length===0){this._teardownRegistrySubscription();return}let n=(e=this.hass)==null?void 0:e.connection;n&&n!==this._subscribedRegistryConn&&((t=this._unsubscribeRegistry)==null||t.call(this),this._unsubscribeRegistry=void 0,this._subscribedRegistryConn=n,Co(n,e=>{this._registryEntries=e,this.requestUpdate()}).then(e=>{this._subscribedRegistryConn===n?this._unsubscribeRegistry=e:e()}).catch(()=>{this._subscribedRegistryConn===n&&(this._subscribedRegistryConn=void 0)}))}_teardownRegistrySubscription(){var e;(e=this._unsubscribeRegistry)==null||e.call(this),this._unsubscribeRegistry=void 0,this._subscribedRegistryConn=void 0}_maybeFetchGeometry(){var e,t;if(((e=this._config)==null?void 0:e.showGeometry)!==!0)return;let n=(t=this.hass)==null?void 0:t.connection;if(!n)return;n!==this._geometryConn&&(this._geometryCache=/* @__PURE__ */ new Map,this._geometryMisses.clear(),this._geometryInFlight.clear(),this._geometryConn=n);let r=/* @__PURE__ */ new Set;for(let e of this._alerts)e.geometryRef&&r.add(e.geometryRef);for(let e of[...this._geometryCache.keys()])r.has(e)||this._geometryCache.delete(e);for(let e of[...this._geometryInFlight])r.has(e)||this._geometryInFlight.delete(e);for(let e of[...this._geometryMisses.keys()])r.has(e)||this._geometryMisses.delete(e);let i=Date.now();for(let e of r){if(this._geometryCache.has(e)||this._geometryInFlight.has(e))continue;let t=this._geometryMisses.get(e);t&&(t.attempts>=10||i-t.at<6e4)||(this._geometryInFlight.add(e),Wo(n,e).then(t=>{if(n===this._geometryConn){if(this._geometryInFlight.delete(e),t===null){var r;let t=this._geometryMisses.get(e);this._geometryMisses.set(e,{at:Date.now(),attempts:((r=t==null?void 0:t.attempts)==null?0:r)+1})}else this._geometryMisses.delete(e),this._geometryCache.set(e,t),this.requestUpdate()}}).catch(()=>{n===this._geometryConn&&this._geometryInFlight.delete(e)}))}}_maybeFetchActionDetails(){if(!this.hass||!this._config)return;let e=/* @__PURE__ */ new Set;for(let t of[this._config.entity,...this._config.entities||[]])t&&e.add(t);for(let t of yo(this._config))for(let n of xo(this.hass,t,this._registryEntries))e.add(n.entity_id);mo(this.hass,e)}_wantsMapTiles(){var e,t,n;return((e=this._config)==null?void 0:e.showGeometry)===!0&&((t=this._config)==null?void 0:t.geometryStyle)===`map`&&!((n=this._config)!=null&&n.geometryTileUrl)}_maybeAcquireMapTilesToken(){var e;if(!this._wantsMapTiles()){this._teardownMapTilesToken();return}let t=(e=this.hass)==null?void 0:e.connection;t&&t!==this._mapTilesConn&&(this._teardownMapTilesToken(),this._mapTilesConn=t,typeof t.addEventListener==`function`&&t.addEventListener(`ready`,this._onMapTilesReady),this._mapTilesTimer=setInterval(this._onMapTilesReady,12e5),this._refreshMapTilesToken())}_refreshMapTilesToken(){let e=this._mapTilesConn;e&&!this._mapTilesInFlight&&(this._mapTilesInFlight=!0,is(e).then(t=>{e===this._mapTilesConn&&(this._mapTilesInFlight=!1,t!==null&&t!==this._mapTilesToken&&(this._mapTilesToken=t))}).catch(()=>{e===this._mapTilesConn&&(this._mapTilesInFlight=!1)}))}_teardownMapTilesToken(){let e=this._mapTilesConn;e&&typeof e.removeEventListener==`function`&&e.removeEventListener(`ready`,this._onMapTilesReady),this._mapTilesTimer!==null&&(clearInterval(this._mapTilesTimer),this._mapTilesTimer=null),this._mapTilesConn=void 0,this._mapTilesInFlight=!1,this._mapTilesToken!==null&&(this._mapTilesToken=null)}_staleWakeTs(e){var t,n;if(!this.hass)return;let r;for(let i of[(t=this._config)==null?void 0:t.entity,...((n=this._config)==null?void 0:n.entities)||[]]){let t=i?Do(this.hass,i):null;if(t===null)continue;let n=t+120;n>e&&(r===void 0||n<r)&&(r=n)}return r}_armClock(){if(this._teardownClock(),!this.isConnected||document.hidden)return;let e=Date.now()/1e3,t=this._staleWakeTs(e);if(this._alerts.length===0&&t===void 0)return;let n;if(this._isTimeline){var r;let t=$r(this._alerts,(r=this._config)==null?void 0:r.timelineHorizon,e);n={spanS:t.endTs-t.startTs,lanePx:this._timelineLanePx}}let i=li(this._alerts,e,{timeZone:this._locale.timeZone,barPx:n?0:this._hostPx||400,timeline:n,wakeAtTs:t});this._clockTimer=setTimeout(this._onClockTick,i)}_teardownClock(){this._clockTimer!==null&&(clearTimeout(this._clockTimer),this._clockTimer=null)}_observeHost(){this._hostObserver||typeof ResizeObserver>`u`||(this._hostObserver=new ResizeObserver(e=>{var t,n;this._hostPx=Math.round((t=(n=e[e.length-1])==null?void 0:n.contentRect.width)==null?0:t)}),this._hostObserver.observe(this))}_maybeObserveTimelineLane(){var e,t;let n=this._isTimeline?(e=(t=this.shadowRoot)==null?void 0:t.querySelector(`.timeline-axis .timeline-lane`))==null?null:e:null;n!==this._timelineLaneEl&&(this._teardownTimelineLaneObserver(),n&&typeof ResizeObserver<`u`&&(this._timelineLaneEl=n,this._timelineLaneObserver=new ResizeObserver(e=>{var t,n;let r=(t=(n=e[e.length-1])==null?void 0:n.contentRect.width)==null?0:t,i=Math.round(r/8)*8;i!==this._timelineLanePx&&(this._timelineLanePx=i)}),this._timelineLaneObserver.observe(n)))}_teardownTimelineLaneObserver(){var e;(e=this._timelineLaneObserver)==null||e.disconnect(),this._timelineLaneObserver=null,this._timelineLaneEl=null}setConfig(e){var t,n,r;if(!(e.entity||(t=e.entities)!=null&&t.length)&&!e.device&&!((n=e.devices)!=null&&n.length)&&!((r=e.sources)!=null&&r.length))throw Error(`You need to define an entity, device, or feed`);let{_preview:i,...a}=e;if(!a.entity&&a.entities&&a.entities.length>0){var o;a.entity=(o=a.entities[0])==null?``:o}this._config=a,this._forcePreview=!!i;let s=this._entityStateKey(),c=ms._editorExpandedState.get(s);c&&(this._expandedAlerts=c),this._reloadDismissalsIfScopeChanged()}_hasStateKeySources(){var e;return!!((e=this._config)!=null&&e.entity)||yo(this._config).length>0}get _scopeHash(){return Fo(this._config)}_configuredScopeTokens(){return Po(this._config)}_reloadDismissalsIfScopeChanged(){let e=this._scopeHash;e!==this._dismissalsScope&&(this._dismissalsScope=e,this._dismissals=e?zo(e):/* @__PURE__ */ new Map,this._resubscribeDismissals())}_resubscribeDismissals(){var e;(e=this._unsubscribeDismissals)==null||e.call(this),this._unsubscribeDismissals=void 0,this.isConnected&&this._dismissalsScope&&(this._unsubscribeDismissals=Ro(this._dismissalsScope,()=>{this._dismissals=zo(this._dismissalsScope)}))}getCardSize(){let e=this._getAlerts(!1);if(this._isTimeline)return 1+Math.ceil(e.length*36/50);let t=this._isCompact?1:3;return Math.max(1,e.length*t)}static async getConfigElement(){try{await import(`./weather-alerts-card-editor.js?v=3.13.2`)}catch(e){return console.error(`weather-alerts-card: the editor file did not load`,e),_s()}return document.createElement(`weather-alerts-card-editor`)}static getStubConfig(e){if(e){let t=Object.keys(e.states).filter(e=>Za.some(t=>t.test(e))).find(t=>{let n=e.states[t];return n?n.state!==`0`&&n.state!==`off`&&n.state!==`unknown`&&n.state!==`unavailable`:!1});if(t)return{entity:t}}return{entity:xs}}get _inEditor(){return this.preview===!0||this.editMode===!0}_isPickerStub(){var e,t,n;let r=this._config;return this.preview===void 0&&this.editMode===void 0&&r.entity===xs&&!((e=r.entities)!=null&&e.length)&&yo(r).length===0&&!((t=r.sources)!=null&&t.length)&&!((n=this.hass)!=null&&n.states[xs])}_registryPending(){var e;return yo(this._config).length>0&&this._registryEntries===null&&!((e=this.hass)!=null&&e.entities)}_getAllEntities(){if(!this._config)return[];let e=this._config.entity,t=this._config.entities||[],n=/* @__PURE__ */ new Set,r=[];for(let i of[e,...t])i&&!n.has(i)&&(n.add(i),r.push(i));if(this.hass)for(let e of yo(this._config))for(let t of bo(this.hass,e,this._registryEntries))n.has(t)||(n.add(t),r.push(t));if(this._config.sources&&this._config.sources.length>0&&this.hass)for(let e of this._resolveSourceEntities(this._config.sources))n.has(e)||(n.add(e),r.push(e));return r}_resolveSourceEntities(e){if(!this.hass)return[];let t=new Set(e),n=[];for(let[e,i]of Object.entries(this.hass.states)){var r;let a=(r=i.attributes)==null?void 0:r.source;typeof a==`string`&&t.has(a)&&Qa(i.attributes)&&n.push(e)}return n.sort()}_entityStateKey(){return[...this._configuredScopeTokens()].sort().join(`,`)}_deviceHasAnyEntity(e){return this.hass?So(this.hass,e,this._registryEntries):!1}_getAlerts(e=!0,t=Date.now()/1e3){if(!this.hass||!this._config)return[];let n=[],r=[],i=/* @__PURE__ */ new Set,a=/* @__PURE__ */ new Set,o=/* @__PURE__ */ new Set;for(let e of this._getAllEntities()){let t=this.hass.states[e];if(!t)continue;let s=uo(e,t),c=$a(this._config.provider,s);i.has(c.provider)||(i.add(c.provider),r.push(c.provider),c.stableIds&&a.add(c.provider),c.relay&&o.add(c.provider));let l=c.parseAlerts(s,this.hass);for(let t of l)t.sourceEntityId=e;n.push(...l)}let s=this._filterAndSort(n,{providerPriority:r,stableIdProviders:a,relayProviders:o,nowTs:t});if(this._config.allowDismiss&&!this._forcePreview&&this._dismissals.size>0){let{visible:t,updatedMap:n}=Uo(s,this._dismissals);e&&n!==this._dismissals&&this._scheduleDismissalReconcile(n),s=t}return s}_scheduleDismissalReconcile(e){this._pendingDismissals=e,this._dismissalReconcileScheduled||(this._dismissalReconcileScheduled=!0,queueMicrotask(()=>{this._dismissalReconcileScheduled=!1;let e=this._pendingDismissals;this._pendingDismissals=null,e&&this._dismissalsScope&&(this._dismissals=e,Bo(this._dismissalsScope,e))}))}_onDismiss(e){var t;if(!this._dismissalsScope)return;let n=Vo(this._dismissals,e);this._dismissals=n,Bo(this._dismissalsScope,n),((t=this._config)==null?void 0:t.showDismissUndo)!==!1&&this._fireUndoToast(e)}_onUndo(e){if(!this._dismissalsScope)return;let t=Ho(this._dismissals,e);t!==this._dismissals&&(this._dismissals=t,Bo(this._dismissalsScope,t))}_fireUndoToast(e){let t=this._lang;this.dispatchEvent(new CustomEvent(`hass-notification`,{detail:{message:W(`card.dismissed_toast`,t,{event:e.event}),duration:4e3,action:{text:W(`card.dismissed_toast_undo`,t),action:()=>this._onUndo(e.id)}},bubbles:!0,composed:!0}))}_canDismiss(){var e;return!!((e=this._config)!=null&&e.allowDismiss)&&!this._forcePreview}_swipeEnabled(){var e,t;return this._canDismiss()&&(((e=this._config)==null?void 0:e.dismissTrigger)===`swipe`||((t=this._config)==null?void 0:t.dismissTrigger)===`both`)}_onSwipePointerDown(e,t){if(!this._swipeEnabled()||this._swipeState||t.button!==0)return;this._swipePointerId=t.pointerId,this._swipeStartX=t.clientX,this._swipeStartY=t.clientY,this._swipeCurrentDx=0;let n=t.currentTarget.getBoundingClientRect();this._swipeState={id:e.id,offset:0,locked:!1,cardWidth:n.width}}_onSwipePointerMove(e,t){if(!this._swipeState||this._swipeState.id!==e.id||t.pointerId!==this._swipePointerId)return;let n=t.clientX-this._swipeStartX,r=t.clientY-this._swipeStartY;if(!this._swipeState.locked){if(Math.abs(r)-Math.abs(n)>12||n>=0){this._swipeState=null;return}try{t.currentTarget.setPointerCapture(t.pointerId)}catch{}this._swipeState={...this._swipeState,locked:!0}}this._swipeCurrentDx=Math.min(0,n),this._swipeRAF===null&&(this._swipeRAF=requestAnimationFrame(()=>{this._swipeRAF=null,this._swipeState&&this._swipeState.id===e.id&&(this._swipeState={...this._swipeState,offset:this._swipeCurrentDx},this.requestUpdate())}))}_onSwipePointerUp(e,t){if(!this._swipeState||this._swipeState.id!==e.id||t.pointerId!==this._swipePointerId)return;let n=t.currentTarget;n.hasPointerCapture(t.pointerId)&&n.releasePointerCapture(t.pointerId),this._swipeRAF!==null&&(cancelAnimationFrame(this._swipeRAF),this._swipeRAF=null);let{offset:r,cardWidth:i,locked:a}=this._swipeState;if(this._swipeState=null,this._swipePointerId=null,a&&(this._swipeJustDragged=!0,setTimeout(()=>{this._swipeJustDragged=!1},0)),a&&r<=-(i*.4)){this._swipeExiting=e.id;let t=this._motionQuery.matches?0:200;this._swipeExitTimeout=window.setTimeout(()=>{this._swipeExitTimeout=null,this._swipeExiting=null,this._onDismiss(e)},t)}else this.requestUpdate()}_onSwipePointerCancel(e,t){if(!this._swipeState||this._swipeState.id!==e.id||t.pointerId!==this._swipePointerId)return;let n=t.currentTarget;n.hasPointerCapture(t.pointerId)&&n.releasePointerCapture(t.pointerId),this._swipeRAF!==null&&(cancelAnimationFrame(this._swipeRAF),this._swipeRAF=null),this._swipeState=null,this._swipePointerId=null,this.requestUpdate()}_swipeCardStyle(e,t){var n;if(this._swipeExiting===e.id)return t;if(((n=this._swipeState)==null?void 0:n.id)===e.id){let{offset:e,cardWidth:n}=this._swipeState;return`${t} transform: translateX(${e}px); opacity: ${Math.max(0,1+e/n).toFixed(2)};`}return t}_swipeCardClass(e){var t;let n=[];return this._swipeEnabled()&&n.push(`swipe-enabled`),this._swipeExiting===e.id?n.push(`swipe-exit`):((t=this._swipeState)==null?void 0:t.id)===e.id&&this._swipeState.locked&&n.push(`swiping`),n.join(` `)}_isLabeledDismissActive(){var e,t;return this._canDismiss()&&((e=this._config)==null?void 0:e.dismissTrigger)!==`swipe`&&((t=this._config)==null?void 0:t.dismissButtonStyle)===`labeled`&&!this._isCompact&&!this._isTimeline}_renderDismissButton(e){var t;return!this._canDismiss()||((t=this._config)==null?void 0:t.dismissTrigger)===`swipe`&&!this._isTimeline?k:this._isLabeledDismissActive()?O`
        <button
          type="button"
          class="dismiss-button labeled"
          aria-label=${W(`card.dismiss`,this._lang)}
          title=${W(`card.dismiss`,this._lang)}
          @click=${t=>{t.stopPropagation(),this._onDismiss(e)}}
        >
          <ha-icon icon="mdi:close"></ha-icon>
          <span>${W(`card.dismiss`,this._lang)}</span>
        </button>
      `:O`
      <button
        type="button"
        class="dismiss-button"
        aria-label=${W(`card.dismiss`,this._lang)}
        title=${W(`card.dismiss`,this._lang)}
        @click=${t=>{t.stopPropagation(),this._onDismiss(e)}}
      >
        <ha-icon icon="mdi:close"></ha-icon>
      </button>
    `}_filterAndSort(e,t){if(!this._config)return e;let n=e;this._config.hideTestAlerts!==!1&&(n=n.filter(e=>!e.isTest));let r=this._config.maxDistanceKm,i=Sr(this.hass,this._config.myLocationEntity);if(typeof r==`number`&&Number.isFinite(r)&&r>0&&i&&(n=n.filter(e=>!e.point||br(e.point[0],e.point[1],i[0],i[1])<=r)),this._config.deduplicate!==!1&&(n=Qr(n,t==null?void 0:t.providerPriority,t==null?void 0:t.stableIdProviders,t==null?void 0:t.relayProviders)),!(t!=null&&t.skipZones)&&this._config.zones&&this._config.zones.length>0){let e=new Set(this._config.zones.map(e=>e.toUpperCase()));n=n.filter(t=>Jr(t,e))}if(this._config.eventCodes&&this._config.eventCodes.length>0){let e=new Set(this._config.eventCodes.map(e=>e.toUpperCase()));n=n.filter(t=>t.eventCode&&e.has(t.eventCode.toUpperCase()))}if(this._config.excludeEventCodes&&this._config.excludeEventCodes.length>0){let e=new Set(this._config.excludeEventCodes.map(e=>e.toUpperCase()));n=n.filter(t=>!t.eventCode||!e.has(t.eventCode.toUpperCase()))}if(this._config.minSeverity){var a;let e={extreme:0,severe:1,moderate:2,minor:3,unknown:4},t=(a=e[this._config.minSeverity])==null?4:a;n=n.filter(n=>{var r;return n.severity===`unknown`||((r=e[n.severity])==null?4:r)<=t})}if(this._config.hideExpired!==!1){var o;let e=(o=t==null?void 0:t.nowTs)==null?Date.now()/1e3:o;n=n.filter(t=>t.endsTs===0||t.endsTs>e)}return qr(n,this._config.sortOrder||`default`,i)}get _locale(){var e,t;if(!this.hass)return{language:navigator.language||`en`,time_format:`language`,date_format:`language`,timeZone:void 0};let n=((e=this._config)==null?void 0:e.timezone)===`browser`?K(void 0,{}).resolvedOptions().timeZone:(t=this.hass.config)==null?void 0:t.time_zone;return{...this.hass.locale,timeZone:n}}get _lang(){var e;return((e=this.hass)==null||(e=e.locale)==null?void 0:e.language)||`en`}get _animationsEnabled(){var e,t;return((e=this._config)==null?void 0:e.animations)===!0||((t=this._config)==null?void 0:t.animations)!==!1&&!this._motionQuery.matches}get _animClass(){let e=this._animationsEnabled?``:`no-animations`;return this._isTimeline&&this._inEditor?`${e} editor-still`:e}get _isCompact(){var e;return((e=this._config)==null?void 0:e.layout)===`compact`}get _isTimeline(){var e;return((e=this._config)==null?void 0:e.layout)===`timeline`}get _layoutClass(){return this._isTimeline?`timeline`:this._isCompact?`compact`:``}get _colorTheme(){var e;return((e=this._config)==null?void 0:e.colorTheme)||`severity`}get _providerColors(){return!!this._config&&_r(this._config)}get _fontScale(){var e;switch((e=this._config)==null?void 0:e.fontSize){case`small`:return .85;case`large`:return 1.2;case`x-large`:return 1.4;default:return}}get _scaleStyle(){let e=this._fontScale;return e===void 0?``:`--wac-scale: ${e}`}_scaledPx(e){let t=this._fontScale;return t===void 0?e:Math.round(e*t)}get _contrastMode(){var e;return Zn((e=this._config)==null?void 0:e.enhanceContrast)}_resolveEventColor(e,t){if(this._providerColors){let n=gr(e,t);if(n)return n}switch(this._colorTheme){case`nws`:return or(e.event,t);case`meteoalarm`:return ur(e.severity,t);case`eccc`:return mr(e.severity,t);default:return}}_alertColorStyle(e){let t=this._resolveEventColor(e,this._contrastMode);if(!t)return``;let{color:n,rgb:r,textColorLight:i,textColorDark:a}=t;return`--color: ${n}; --color-rgb: ${r}; --color-on-light: ${i}; --color-on-dark: ${a};`}_alertBoostClasses(e){let t=this._contrastMode;if(t===`off`)return``;let n=this._resolveEventColor(e,t);if(!n)return``;let r=[];return n.boostLight&&r.push(`boost-light`),n.boostDark&&r.push(`boost-dark`),n.progressBoostLight&&r.push(`progress-boost-light`),n.progressBoostDark&&r.push(`progress-boost-dark`),r.join(` `)}_decoPhase(e){return e.isExpired?null:e.isActive?e.hasEndTime?`active`:`ongoing`:`preparation`}_alertDecoClasses(e,t=!1){var n,r,i,a;let o=this._decoPhase(e);if(!o)return``;let s=(n=(r=this._config)==null||(r=r.progressStyle)==null?void 0:r[o])==null?Ze[o]:n,c=(i=(a=this._config)==null||(a=a.iconBorderStyle)==null?void 0:a[o])==null?Qe[o]:i;return t?`icon-border-${c}`:`deco-${s} icon-border-${c}`}_renderPulseRing(e){return e.severity===`severe`||e.severity===`extreme`?O`<div class="pulse-ring" aria-hidden="true"></div>`:k}get _themeMode(){var e;let t=(e=this.hass)==null||(e=e.themes)==null?void 0:e.darkMode;return typeof t==`boolean`?t?`dark`:`light`:window.matchMedia(`(prefers-color-scheme: dark)`).matches?`dark`:`light`}_normalizeText(e){return(e||``).replace(/\n{2,}/g,`

`).trim()}_toggleDetails(e){if(this._swipeJustDragged){this._swipeJustDragged=!1;return}let t=new Map(this._expandedAlerts);t.set(e,!t.get(e)),this._expandedAlerts=t,this._hasStateKeySources()&&ms._editorExpandedState.set(this._entityStateKey(),t)}_onCardAction(e){var t,n;if(this._swipeJustDragged){this._swipeJustDragged=!1;return}let r=this._rowAction();r&&r.action!==`none`&&(r.action===`details`?this._openDetailPopup(e):fs(this,this.hass,r,(t=e.sourceEntityId)==null?(n=this._config)==null?void 0:n.entity:t))}_rowAction(){var e,t;return(e=(t=this._config)==null?void 0:t.tap_action)==null?this._isTimeline?ms.TIMELINE_DEFAULT_ACTION:void 0:e}_openDetailPopup(e){this._detailPopupAlertId=e.id}_closeDetailPopup(){this._detailPopupAlertId=null}_onCardActionKeydown(e,t){if(t.key!==`Enter`&&t.key!==` `&&t.key!==`Spacebar`)return;let n=t.target;n&&n!==t.currentTarget&&n.closest(`button, a`)||(t.preventDefault(),this._onCardAction(e))}_sourceLinkLabel(e){let t=vs[e.provider]||`Alert`;return W(`card.open_source`,this._lang,{provider:t})}_isBroken(e,t){var n;let r=uo(e,t);return(t.state===`unavailable`||t.state===`unknown`||lo(t)!==null)&&$a((n=this._config)==null?void 0:n.provider,r).parseAlerts(r).length===0}_friendlyName(e){var t;return((t=this.hass)==null||(t=t.states[e])==null||(t=t.attributes)==null?void 0:t.friendly_name)||e}_deviceName(e){var t;let n=(t=this.hass)==null||(t=t.devices)==null?void 0:t[e];return(n==null?void 0:n.name_by_user)||(n==null?void 0:n.name)||null}_brokenSources(){var e,t;if(!this.hass)return[];let n=[],r=/* @__PURE__ */ new Set;for(let a of[(e=this._config)==null?void 0:e.entity,...((t=this._config)==null?void 0:t.entities)||[]]){if(!a||r.has(a))continue;r.add(a);let e=this.hass.states[a];if(!e||this._isBroken(a,e))n.push({name:this._friendlyName(a)});else if(Oo(Do(this.hass,a),this._now)){var i;let e=(i=this.hass.entities)==null||(i=i[a])==null?void 0:i.device_id,t=e&&this._deviceName(e)||this._friendlyName(a);n.push({name:t,stale:!0})}}let a=this.hass.devices;for(let e of yo(this._config)){if(a&&!a[e]){n.push({name:null});continue}let t=!1,r=!1;for(let n of xo(this.hass,e,this._registryEntries)){var o,s;let e=n.entity_id;if(bs.has((o=e.split(`.`,1)[0])==null?``:o)||n.platform===`nina`&&e.startsWith(`sensor.`))continue;let i=this.hass.states[e];if(!i)continue;let a=uo(e,i);$a((s=this._config)==null?void 0:s.provider,a).parseAlerts(a).length>0?t=!0:i.state===`unavailable`?r=!0:lo(i)===null?i.state===`unknown`&&n.entity_category!==`diagnostic`&&(r=!0):r=!0}!t&&r&&n.push({name:this._deviceName(e)})}return n}_degradedLabel(e){let[t]=e;return t!==void 0&&e.length===1?t.name&&t.stale?W(`card.sources_stale_named`,this._lang,{name:t.name}):t.name?W(`card.sources_unavailable_named`,this._lang,{name:t.name}):W(`card.sources_unavailable_one`,this._lang):W(`card.sources_unavailable_count`,this._lang,{count:e.length})}_renderDegradedStrip(e){let t=this._degradedLabel(e);return O`
      <div class="degraded-badge">
        <ha-icon icon="mdi:alert-outline"></ha-icon>
        <span>${t}</span>
      </div>
    `}_renderDegradedDot(e){let t=this._degradedLabel(e);return O`
      <span class="degraded-dot" role="img" title=${t} aria-label=${t}>
        <ha-icon icon="mdi:alert-outline"></ha-icon>
      </span>
    `}render(){if(!this._config)return O``;if(!this.hass)return this._renderPreview();let e=this._getAllEntities().map(e=>this.hass.states[e]).filter(Boolean);if(this._forcePreview&&this._inEditor)return this._renderPreview();let t=yo(this._config).some(e=>this._deviceHasAnyEntity(e));if(e.length===0&&!t){if(this._inEditor||this._isPickerStub())return this._renderPreview();if(this._registryPending())return this.style.display=``,O`<ha-card .header=${this._config.title||``}></ha-card>`}let n=this._brokenSources(),r=this._config.unavailableBehavior||`message`,i=n.length>0&&r!==`hide`,a=this._alerts,o=a.length>0;if(!o&&this._config.hideNoAlerts&&!i)return this.style.display=`none`,O``;this.style.display=``;let s=this._animClass,c=this._layoutClass,l=this._config.progressFill===`background`?`fill-mode-background`:``,u=i&&o&&r===`message`,d=i&&o&&r===`compact`;return O`
      <ha-card .header=${this._config.title||``} class="${s} ${c} ${l}" data-theme-mode=${this._themeMode} style=${this._scaleStyle}>
        ${d?this._renderDegradedDot(n):k}
        ${u?this._renderDegradedStrip(n):k}
        ${o?this._renderAlertList(a):this._renderNoAlerts(i?n:[])}
      </ha-card>
      ${this._renderDetailPopup(a)}
    `}_renderDetailPopup(e){if(!this._detailPopupAlertId)return k;let t=e.find(e=>e.id===this._detailPopupAlertId);if(!t)return k;let n=Er(t,this._now),r=n.isActive&&!n.hasEndTime,i=[`alert-card`,`severity-${t.severity}`,n.phaseText.toLowerCase(),r?`ongoing`:``,this._alertDecoClasses(n),this._alertBoostClasses(t)].filter(Boolean).join(` `),a=`${this._alertColorStyle(t)} --progress: ${r?0:n.progressPct}%;`;return O`
      <dialog
        class="detail-dialog"
        aria-label=${t.event}
        @close=${()=>this._closeDetailPopup()}
        @click=${this._onDetailPopupClick}
      >
        <div
          class="detail-dialog-body ${this._animationsEnabled?``:`no-animations`}"
          data-theme-mode=${this._themeMode}
          style=${this._scaleStyle}
        >
          <div class=${i} style=${a}>
            ${this._renderAlertBody(t,n,{expanded:!0,inPopup:!0})}
          </div>
        </div>
      </dialog>
    `}_onDetailPopupClick(e){e.target===e.currentTarget&&this._dismissDetailPopup(e.currentTarget)}_dismissDetailPopup(e){let t=e==null?this._detailPopupEl:e;t&&typeof t.close==`function`?t.close():this._closeDetailPopup()}_renderDetailPopupClose(){let e=W(`card.close`,this._lang);return O`
      <button
        type="button"
        class="detail-dialog-close"
        aria-label=${e}
        title=${e}
        @click=${()=>this._dismissDetailPopup()}
      >
        <ha-icon icon="mdi:close"></ha-icon>
      </button>
    `}get _detailPopupEl(){var e,t;return(e=(t=this.shadowRoot)==null?void 0:t.querySelector(`dialog.detail-dialog`))==null?null:e}_renderPreview(){var e;let t=this._filterAndSort(Ss(),{skipZones:!0,nowTs:this._now}),n=this._animClass,r=this._layoutClass,i=((e=this._config)==null?void 0:e.progressFill)===`background`?`fill-mode-background`:``;return O`
      <ha-card .header=${this._config.title||``} class="${n} ${r} ${i}" data-theme-mode=${this._themeMode} style=${this._scaleStyle}>
        <div class="preview-label">${W(`card.preview`,this._lang)}</div>
        ${this._renderAlertList(t)}
      </ha-card>
    `}_renderNoAlerts(e=[]){return O`
      <div class="no-alerts">
        <ha-icon icon="mdi:weather-sunny"></ha-icon><br>
        ${W(`card.no_alerts`,this._lang)}
        ${e.length>0?O`<div class="no-alerts-caveat">
            <ha-icon icon="mdi:alert-outline"></ha-icon>${this._degradedLabel(e)}
          </div>`:k}
      </div>
    `}_renderAlertList(e){return this._isTimeline?this._renderTimeline(e):e.map(e=>this._renderAlert(e))}_renderTimeline(e){var t,n;let r=this._now,i=$r(e,(t=this._config)==null?void 0:t.timelineHorizon,r),a=this._locale,o=this._timelineLanePx,s=o>0?52/o*100:25,c=ri(i,a.timeZone,Math.floor(100/s)).filter(e=>Math.abs(e.pct-i.nowPct)>=s/2),l=ii(c,i.nowPct,s,88),u=ai(r,a),d=i.endTs-i.startTs>=172800?c.filter(e=>e.dayBoundary).map(e=>e.pct):[],f=this._canDismiss(),p=!!((n=this._config)!=null&&n.title);return O`
      <div class="timeline-body ${f?`dismissable`:``} ${p?`headed`:``}" style="--wac-tl-now: ${i.nowPct.toFixed(3)}%; --wac-tl-now-f: ${(i.nowPct/100).toFixed(5)}">
        <div class="timeline-axis">
          <div class="timeline-gutter" aria-hidden="true"></div>
          <div class="timeline-lane">
            ${l.map(({tick:e,edge:t,quiet:n})=>O`
              <span class="timeline-tick ${e.dayBoundary?`day`:``} ${t?`edge`:``} ${n?`quiet`:``} ${e.minor?`minor`:``}" style="left: ${e.pct.toFixed(3)}%" aria-hidden="true">${n?k:oi(e,a)}</span>
            `)}
            <span class="timeline-now-head" role="img" aria-label="${W(`progress.now`,this._lang)} ${u}"></span>
            <span class="timeline-now-label" aria-hidden="true">${u}</span>
          </div>
          ${f?O`<span class="timeline-dismiss-spacer" aria-hidden="true"></span>`:k}
        </div>
        ${e.map(e=>this._renderTimelineRow(e,i,d))}
      </div>
    `}_renderTimelineRow(e,t,n){var r;let i=this._lang,a=Er(e,this._now),o=ei(a,t),s=a.isActive&&!a.hasEndTime,c=this._rowAction(),l=!!c&&c.action!==`none`,u=[`alert-card`,`timeline-row`,`severity-${e.severity}`,a.phaseText.toLowerCase(),s?`ongoing`:``,this._alertDecoClasses(a,!0),this._alertBoostClasses(e),l?`tappable`:``].filter(Boolean).join(` `),d=[`timeline-bar`,o.clipStart?`clip-start`:``,o.clipEnd?`clip-end`:``,o.openEnd?`open-end`:``,o.offAxis?`off-axis off-${o.offAxis}`:``].filter(Boolean).join(` `),f=`left: ${o.startPct.toFixed(3)}%; width: ${(o.endPct-o.startPct).toFixed(3)}%;`+(o.fadeFromPct===null?``:` --wac-tl-fade-from: ${o.fadeFromPct.toFixed(3)}%;`),p=`${Ir(a.onsetTs,this._locale,i,this._now)} – ${a.hasEndTime?Ir(a.endsTs,this._locale,i,this._now):W(`progress.ongoing`,i)}`,m=this._phaseTimeLabel(a);return O`
      <div
        class=${u}
        style=${this._alertColorStyle(e)}
        role=${l?`button`:k}
        tabindex=${l?`0`:k}
        aria-label=${l?`${e.event}: ${m}`:k}
        @click=${l?()=>this._onCardAction(e):k}
        @keydown=${l?t=>this._onCardActionKeydown(e,t):k}
      >
        <div class="timeline-gutter" title=${e.event}>
          <div class="icon-box">
            ${this._renderPulseRing(e)}
            <ha-icon icon=${(r=e.providerIcon)==null?Un(e.iconHint||e.event):r}></ha-icon>
          </div>
          <div class="timeline-gutter-text">
            <span class="alert-title">${this._renderProviderHint(e,!0)}${e.event}</span>
            <span class="timeline-time">${m}</span>
          </div>
        </div>
        <div class="timeline-lane" aria-hidden="true">
          ${n.map(e=>O`<span class="timeline-day-line" style="left: ${e.toFixed(3)}%"></span>`)}
          <div class="timeline-span">
            <div class="timeline-span-lane">
              <div class=${d} style=${f} title=${p}></div>
              ${o.clipStart?O`<span class="timeline-clip start" title=${W(`timeline.clipped_start`,i)}></span>`:k}
              ${o.clipEnd?O`<span class="timeline-clip end" title=${W(`timeline.clipped_end`,i)}></span>`:k}
            </div>
          </div>
        </div>
        ${this._renderDismissButton(e)}
      </div>
    `}_phaseTimeLabel(e){let t=this._lang;return e.isExpired?W(`progress.compact_expired`,t,{time:zr(e.endsTs,e.nowTs)}):e.isActive&&!e.hasEndTime?W(`progress.compact_ongoing`,t):e.isActive?W(`progress.compact_active`,t,{time:zr(e.endsTs,e.nowTs)}):W(`progress.compact_prep`,t,{time:zr(e.onsetTs,e.nowTs)})}_renderAlert(e){let t=`severity-${e.severity}`,n=Er(e,this._now),r=n.phaseText.toLowerCase(),i=this._expandedAlerts.get(e.id)||!1;return this._isCompact?this._renderCompactAlert(e,t,r,n,i):this._renderFullAlert(e,t,r,n,i)}_renderCompactAlert(e,t,n,r,i){var a;let o=r.isActive&&!r.hasEndTime,s=this._phaseTimeLabel(r),c=o?`ongoing`:``,l=this._alertBoostClasses(e),u=this._alertDecoClasses(r),d=o?``:`--progress: ${r.progressPct}%;`,f=this._swipeCardClass(e),p=ds(this._config),m=p&&this._config.tap_action.action!==`none`,h=this._swipeCardStyle(e,`${this._alertColorStyle(e)} ${d}`);return O`
      <div
        class="alert-card ${t} ${n} ${c} ${u} ${l} ${f} ${m?`tappable`:``}"
        style=${h}
        role=${m?`button`:k}
        tabindex=${m?`0`:k}
        @pointerdown=${t=>this._onSwipePointerDown(e,t)}
        @pointermove=${t=>this._onSwipePointerMove(e,t)}
        @pointerup=${t=>this._onSwipePointerUp(e,t)}
        @pointercancel=${t=>this._onSwipePointerCancel(e,t)}
        @click=${m?()=>this._onCardAction(e):k}
        @keydown=${m?t=>this._onCardActionKeydown(e,t):k}
      >
        ${this._renderPulseRing(e)}
        <div
          class="alert-header-row compact-row"
          @click=${p?k:()=>this._toggleDetails(e.id)}
        >
          <div class="icon-box">
            <ha-icon icon=${(a=e.providerIcon)==null?Un(e.iconHint||e.event):a}></ha-icon>
          </div>
          ${this._renderProviderHint(e)}
          <span class="alert-title">${e.event}</span>
          <span class="compact-time">${s}</span>
          ${p?k:O`
          <ha-icon
            icon="mdi:chevron-down"
            class="compact-chevron ${i?`expanded`:``}"
          ></ha-icon>
          `}
          ${this._renderDismissButton(e)}
        </div>
        ${i?this._renderExpandedContent(e,r):k}
      </div>
    `}_renderExpandedContent(e,t){var n,r;return O`
      <div class="alert-expanded">
        ${this._renderHeadline(e)}
        ${e.areaDesc?O`
          <div class="area-desc" title=${e.areaDesc}>
            <ha-icon icon="mdi:map-marker"></ha-icon>
            <span class="area-desc-text">${e.areaDesc}</span>
          </div>
        `:k}
        <div class="badges-row" style="padding: 0 12px 8px;">
          ${this._renderBadgesRow(e,t)}
        </div>

        ${this._renderProgressSection(e,t)}

        ${((n=this._config)==null?void 0:n.showDetails)===!1?k:(r=this._config)!=null&&r.expandDetails?O`
        ${this._renderDetailsContent(e,t)}
        `:O`
        <div class="alert-details-section">
          <div
            class="details-summary"
            @click=${()=>this._toggleDetails(e.id+`_details`)}
          >
            <span>${W(`card.read_details`,this._lang)}</span>
            <ha-icon
              icon="mdi:chevron-down"
              class="chevron ${this._expandedAlerts.get(e.id+`_details`)?`expanded`:``}"
            ></ha-icon>
          </div>
          ${this._expandedAlerts.get(e.id+`_details`)?this._renderDetailsContent(e,t):k}
        </div>
        `}
      </div>
    `}_renderFullAlert(e,t,n,r,i){let a=this._alertBoostClasses(e),o=this._alertDecoClasses(r),s=this._swipeCardClass(e),c=ds(this._config)&&this._config.tap_action.action!==`none`,l=r.isActive&&!r.hasEndTime?`--progress: 0%;`:`--progress: ${r.progressPct}%;`,u=this._swipeCardStyle(e,`${this._alertColorStyle(e)} ${l}`);return O`
      <div
        class="alert-card ${t} ${n} ${o} ${a} ${s} ${c?`tappable`:``}"
        style=${u}
        role=${c?`button`:k}
        tabindex=${c?`0`:k}
        @pointerdown=${t=>this._onSwipePointerDown(e,t)}
        @pointermove=${t=>this._onSwipePointerMove(e,t)}
        @pointerup=${t=>this._onSwipePointerUp(e,t)}
        @pointercancel=${t=>this._onSwipePointerCancel(e,t)}
        @click=${c?()=>this._onCardAction(e):k}
        @keydown=${c?t=>this._onCardActionKeydown(e,t):k}
      >
        ${this._renderPulseRing(e)}
        ${this._renderAlertBody(e,r,{expanded:i,inPopup:!1})}
      </div>
    `}_renderAlertBody(e,t,n){var r,i,a,o;let s=ds(this._config),c=((r=this._config)==null?void 0:r.showDetails)!==!1;return O`
      <div class="alert-header-row">
        <div class="icon-box">
          <ha-icon icon=${(i=e.providerIcon)==null?Un(e.iconHint||e.event):i}></ha-icon>
        </div>
        <div class="info-box">
          <div class="title-row">
            ${this._renderProviderHint(e)}
            <span class="alert-title">${e.event}</span>
          </div>
          ${this._renderHeadline(e)}
          ${e.areaDesc?O`
            <div class="area-desc" title=${e.areaDesc}>
              <ha-icon icon="mdi:map-marker"></ha-icon>
              <span class="area-desc-text">${e.areaDesc}</span>
            </div>
          `:k}
          <div class="badges-row">
            ${this._renderBadgesRow(e,t)}
          </div>
        </div>
        ${n.inPopup?this._renderDetailPopupClose():this._renderDismissButton(e)}
      </div>

      ${this._renderProgressSection(e,t)}

      ${n.inPopup?c?this._renderDetailsContent(e,t):k:s?c&&(a=this._config)!=null&&a.expandDetails?this._renderDetailsContent(e,t):k:c?(o=this._config)!=null&&o.expandDetails?O`
      ${this._renderDetailsContent(e,t)}
      `:O`
      <div class="alert-details-section">
        <div
          class="details-summary"
          @click=${()=>this._toggleDetails(e.id)}
        >
          <span>${W(`card.read_details`,this._lang)}</span>
          <ha-icon
            icon="mdi:chevron-down"
            class="chevron ${n.expanded?`expanded`:``}"
          ></ha-icon>
        </div>
        ${n.expanded?this._renderDetailsContent(e,t):k}
      </div>
      `:k}
    `}_renderProviderHint(e,t=!1){var n,r;if(((n=this._config)==null?void 0:n.showProvider)!==!0)return k;let i=[e.provider,...(r=e.alsoFrom)==null?[]:r].map(e=>ys[e]||e.toUpperCase()),a=i.join(` + `);return t&&i.length>1?O`<span class="provider-hint" title=${a}>${i[0]} +${i.length-1}</span>`:O`<span class="provider-hint">${a}</span>`}_renderHeadline(e){var t;let n=Br(e,((t=this._config)==null?void 0:t.deduplicateHeadlines)!==!1);return n?O`
      <div class="alert-headline" title=${e.headline}>
        ${n}
      </div>
    `:k}_renderBadgesRow(e,t){var n;let r=(n=e.severityBadgeLabel)==null?W(`badge.severity_`+e.severity,this._lang):n,i=e.certainty?W(`badge.certainty_`+e.certainty.toLowerCase(),this._lang):``;return O`
      <span class="badge severity-badge${e.severityInferred?` badge-inferred`:``}">${r}</span>
      ${e.certainty?O`
        <span class="badge certainty-badge${e.certaintyInferred?` badge-inferred`:``}">
          <ha-icon
            icon=${Gn(e.certainty)}
            style="--mdc-icon-size: ${this._scaledPx(14)}px; width: ${this._scaledPx(14)}px; height: ${this._scaledPx(14)}px;"
          ></ha-icon>
          ${i}
        </span>
      `:k}
      ${e.phase?O`
        <span class="badge phase-badge">${e.phase}</span>
      `:k}
      ${e.eventCode&&e.eventCode.trim().toLowerCase()!==e.event.trim().toLowerCase()?O`
        <span class="badge event-code-badge">${e.eventCode}</span>
      `:k}
      ${e.mergedCount&&e.mergedCount>1?O`<span class="badge zones-badge">${W(`card.zones_count`,this._lang,{count:e.mergedCount})}</span>`:k}
    `}_renderTextBlock(e,t){return t?O`
      <div class="text-block">
        <div class="text-label">${e}</div>
        <div class="text-body">${Ye(Vn(t))}</div>
      </div>
    `:k}_distanceFromHomeKm(e){var t;if(!e.point)return;let n=Sr(this.hass,(t=this._config)==null?void 0:t.myLocationEntity);if(n)return br(e.point[0],e.point[1],n[0],n[1])}_renderDetailsContent(e,t){var n,r,i,a,o,s,c;let l=((n=this._config)==null?void 0:n.reformatText)!==!1,u=vr(e.url),d=this._normalizeText(e.description),f=this._normalizeText(e.instruction);l&&(d=Vr(d),f=Vr(f));let p=this._lang,m=this._distanceFromHomeKm(e);return O`
      <div class="details-content" @click=${e=>e.stopPropagation()}>
        ${((r=this._config)==null?void 0:r.showMetadata)===!1?k:O`
        <div class="meta-grid">
          ${t.sentTs>100?O`
          <div class="meta-item">
            <span class="meta-label">${W(`detail.issued`,p)}</span>
            <span class="meta-value">${Lr(t.sentTs,this._locale,p)}</span>
          </div>
          `:k}
          <div class="meta-item">
            <span class="meta-label">${W(`detail.onset`,p)}</span>
            <span class="meta-value">${Lr(t.onsetTs,this._locale,p)}</span>
            <span class="meta-relative">${Rr(t.onsetTs,t.nowTs,p)}</span>
          </div>
          <div class="meta-item">
            <span class="meta-label">${t.isExpired?W(`progress.expired_label`,p):W(e.endsAtHazardEnd?`progress.end`:`detail.expires`,p)}</span>
            ${t.hasEndTime?O`<span class="meta-value">${Lr(t.endsTs,this._locale,p)}</span>
            <span class="meta-relative">${Rr(t.endsTs,t.nowTs,p)}</span>`:O`<span class="meta-value">${t.isActive?W(`progress.ongoing`,p):W(`progress.tbd`,p)}</span>`}
          </div>
          ${m===void 0?k:O`
            <div class="meta-item">
              <span class="meta-label">${W(`detail.distance`,p)}</span>
              <span class="meta-value">${Tr(m,wr((i=this.hass)==null||(i=i.config)==null||(i=i.unit_system)==null?void 0:i.length),p)}</span>
            </div>
          `}
          ${e.areaDesc?this._renderAreaRow(e,p):k}
        </div>
        `}

        ${((a=this._config)==null?void 0:a.showGeometry)===!0?this._renderGeometry(e):k}

        ${((o=this._config)==null?void 0:o.showDescription)===!1?k:this._renderTextBlock(W(`detail.description`,p),d)}
        ${((s=this._config)==null?void 0:s.showInstructions)===!1?k:this._renderTextBlock(W(`detail.instructions`,p),f)}

        ${u&&((c=this._config)==null?void 0:c.showSourceLink)!==!1?O`
          <div class="footer-link">
            <a href=${u} target="_blank" rel="noopener noreferrer">
              ${this._sourceLinkLabel(e)}
              <ha-icon icon="mdi:open-in-new" style="width:${this._scaledPx(14)}px;"></ha-icon>
            </a>
          </div>
        `:k}
      </div>
    `}_renderAreaRow(e,t){let n=Hr(e.areaDesc),r=e.id+`_area`,i=n.more>0&&(this._expandedAlerts.get(r)||!1);return O`
      <div class="meta-item" style="grid-column: 1 / -1;">
        <span class="meta-label">${W(`detail.area`,t)}</span>
        <span class="meta-value">${i?e.areaDesc:n.first}</span>
        ${n.more>0?O`
          <button
            type="button"
            class="area-toggle"
            aria-expanded=${i?`true`:`false`}
            @click=${()=>this._toggleDetails(r)}
          >${i?W(`detail.area_fewer`,t):W(`detail.area_more`,t,{count:n.more})}</button>
        `:k}
      </div>
    `}_geometryPoints(e){var t,n;let r=e.point,i=((t=this._config)==null?void 0:t.showMyLocation)===!0?Sr(this.hass,(n=this._config)==null?void 0:n.myLocationEntity):void 0,a=e.bbox;if(!a&&r){let e=i&&br(r[0],r[1],i[0],i[1])<=150;i&&!e&&(i=void 0),a=Jo(i?[r,i]:[r])}return{bbox:a,point:r,referencePoint:i}}_renderGeometry(e){var t,n;if(((t=this._config)==null?void 0:t.showGeometry)!==!0)return k;let{bbox:r,point:i,referencePoint:a}=this._geometryPoints(e);if(!r)return k;let o=e.geometryRef?this._geometryCache.get(e.geometryRef):void 0;if(((n=this._config)==null?void 0:n.geometryStyle)===`map`){var s;if((s=this._config)!=null&&s.geometryTileUrl||this._mapTilesToken!==null)return this._renderGeometryMap(e,r,o,i,a)}let{viewBox:c,shapePath:l,marker:u,referenceMarker:d}=Xo(r,o,i,a);return O`
      <svg
        class="alert-geometry${e.bbox?``:` point`}"
        viewBox=${c}
        preserveAspectRatio="xMidYMid meet"
        role="img"
        aria-label=${this._geometryLabel(e,d!==void 0)}
      >
        <rect class="geometry-frame" x="0" y="0" width="100%" height="100%"></rect>
        ${this._renderGeometryShape(e,c,l,!1)}
        ${this._renderGeometryMarkers(u,d,!1)}
      </svg>
    `}_renderGeometryShape(e,t,n,r){if(!n)return k;let i=$o(e.provider,e.id),a=`url(#${i})`,[,,o,s]=t.split(` `).map(Number),c={x:-o,y:-s,width:3*o,height:3*s};return xe`
      <defs>
        <mask id=${i} maskUnits="userSpaceOnUse" x=${c.x} y=${c.y} width=${c.width} height=${c.height}>
          <rect x=${c.x} y=${c.y} width=${c.width} height=${c.height} fill="#fff"></rect>
          <path d=${n} fill="#000" fill-rule="nonzero"></path>
        </mask>
      </defs>
      <path class="geometry-fill" d=${n} fill-rule="nonzero"></path>
      ${r?xe`<path class="geometry-shape-casing" d=${n} mask=${a}></path>`:k}
      <path class="geometry-shape" d=${n} mask=${a}></path>
    `}_renderGeometryMarkers(e,t,n){return O`
      ${t?xe`
        <path class="geometry-reference-ring" d=${Yo(t)}></path>
        <path class="geometry-reference-core" d=${Yo(t)}></path>
      `:k}
      ${e&&n?xe`<path class="geometry-marker-casing" d=${Yo(e)}></path>`:k}
      ${e?xe`<path class="geometry-marker" d=${Yo(e)}></path>`:k}
    `}_geometryLabel(e,t){let n=e.areaDesc||W(`detail.area`,this._lang);return t?W(`detail.geometry_with_location`,this._lang,{area:n}):n}_renderGeometryMap(e,t,n,r,i){var a,o,s,c,l;let u=(a=this._config)==null?void 0:a.geometryTileUrl,d=u||rs((o=this.hass)==null||(o=o.auth)==null||(o=o.data)==null?void 0:o.hassUrl,(s=this._mapTilesToken)==null?``:s),f=(c=(l=this._config)==null?void 0:l.geometryTileAttribution)==null?u?`© OpenStreetMap`:`© OpenStreetMap contributors`:c,p=!u&&this._themeMode===`dark`,{viewBox:m,aspect:h,tiles:g,shapePath:_,marker:v,referenceMarker:ee}=ls(t,n,{tileUrl:d,attribution:f,point:r,referencePoint:i}),y=this._geometryLabel(e,ee!==void 0);return O`
      <div class="alert-geometry-map" style="aspect-ratio: ${h};">
        <svg
          class="alert-geometry map${e.bbox?``:` point`}${p?` dark`:``}"
          viewBox=${m}
          preserveAspectRatio="xMidYMid meet"
          role="img"
          aria-label=${y}
        >
          <g class="geometry-tiles">
            ${g.map(e=>xe`<image
              href=${e.href}
              x=${e.x}
              y=${e.y}
              width=${e.size}
              height=${e.size}
            ></image>`)}
          </g>
          <rect class="geometry-frame" x="0" y="0" width="100%" height="100%"></rect>
          ${this._renderGeometryShape(e,m,_,!0)}
          ${this._renderGeometryMarkers(v,ee,!0)}
        </svg>
        <span class="geometry-attrib">${f}</span>
      </div>
    `}_renderProgressSection(e,t){let{isActive:n,progressPct:r,hasEndTime:i,onsetTs:a,endsTs:o,nowTs:s}=t,c=this._lang,l=t.isExpired?`left: 0; right: 0;`:n&&!i?`width: 100%; left: 0;`:`left: ${r}%; right: 0;`;return O`
      <div class="progress-section">
        <div class="progress-labels">
          <div class="label-left">
            <span class="label-sub">${W(n?`progress.start`:`progress.now`,c)}</span>
            <span>${Ir(n?a:s,this._locale,c,s)}</span>
          </div>
          <div class="label-center">
            ${i?t.isExpired?O`<span class="label-sub">${W(`progress.expired_label`,c)}</span><span>${zr(o,s)}</span>`:n?O`<span class="label-sub">${W(`progress.expires_in_label`,c)}</span><span>${zr(o,s)}</span>`:O`<span class="label-sub">${W(`progress.starts_in_label`,c)}</span><span>${zr(a,s)}</span>`:O`<span class="label-sub">${W(`progress.ongoing`,c)}</span>`}
          </div>
          <div class="label-right">
            <span class="label-sub">${W(`progress.end`,c)}</span>
            <span>${i?Ir(o,this._locale,c,s):W(`progress.tbd`,c)}</span>
          </div>
        </div>
        <div class="progress-track">
          <div class="progress-fill" style=${l}></div>
        </div>
      </div>
    `}};$.styles=ps,$._editorExpandedState=/* @__PURE__ */ new Map,$.TIMELINE_DEFAULT_ACTION={action:`details`},Z([We({attribute:!1})],$.prototype,`hass`,void 0),Z([We({attribute:!1})],$.prototype,`preview`,void 0),Z([We({attribute:!1})],$.prototype,`editMode`,void 0),Z([M()],$.prototype,`_config`,void 0),Z([M()],$.prototype,`_expandedAlerts`,void 0),Z([M()],$.prototype,`_forcePreview`,void 0),Z([M()],$.prototype,`_detailPopupAlertId`,void 0),Z([M()],$.prototype,`_dismissals`,void 0),Z([M()],$.prototype,`_swipeExiting`,void 0),Z([M()],$.prototype,`_geometryCache`,void 0),Z([M()],$.prototype,`_mapTilesToken`,void 0),Z([M()],$.prototype,`_timelineLanePx`,void 0),$=ms=Z([Ve(`weather-alerts-card`)],$);const Cs=window;Cs.customCards=Cs.customCards||[],Cs.customCards.push({type:`weather-alerts-card`,name:`Weather Alerts Card`,preview:!0,description:`Weather and hazard alerts from eleven integrations (NWS, ECCC, MeteoAlarm, DWD, MeteoSwiss, NINA, NSW RFS, INMET, BoM, PirateWeather, CAP Alerts), rendered one way: severity color, time progress, the agency's text, and a map where the feed has one.`});export{hs as GEOMETRY_MISS_COOLDOWN_MS,gs as GEOMETRY_MISS_MAX_ATTEMPTS,$ as WeatherAlertsCard,bo as resolveDeviceAlertEntities,Co as subscribeEntityRegistry};