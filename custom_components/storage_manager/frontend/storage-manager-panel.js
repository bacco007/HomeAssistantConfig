import{a as E}from"./chunk-O2XFH626.js";var re=globalThis,oe=re.ShadowRoot&&(re.ShadyCSS===void 0||re.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,Ee=Symbol(),qe=new WeakMap,G=class{constructor(e,t,s){if(this._$cssResult$=!0,s!==Ee)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=e,this.t=t}get styleSheet(){let e=this.o,t=this.t;if(oe&&e===void 0){let s=t!==void 0&&t.length===1;s&&(e=qe.get(t)),e===void 0&&((this.o=e=new CSSStyleSheet).replaceSync(this.cssText),s&&qe.set(t,e))}return e}toString(){return this.cssText}},Qe=_=>new G(typeof _=="string"?_:_+"",void 0,Ee),ze=(_,...e)=>{let t=_.length===1?_[0]:e.reduce((s,n,i)=>s+(r=>{if(r._$cssResult$===!0)return r.cssText;if(typeof r=="number")return r;throw Error("Value passed to 'css' function must be a 'css' function result: "+r+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(n)+_[i+1],_[0]);return new G(t,_,Ee)},Je=(_,e)=>{if(oe)_.adoptedStyleSheets=e.map(t=>t instanceof CSSStyleSheet?t:t.styleSheet);else for(let t of e){let s=document.createElement("style"),n=re.litNonce;n!==void 0&&s.setAttribute("nonce",n),s.textContent=t.cssText,_.appendChild(s)}},De=oe?_=>_:_=>_ instanceof CSSStyleSheet?(e=>{let t="";for(let s of e.cssRules)t+=s.cssText;return Qe(t)})(_):_;var{is:Ot,defineProperty:It,getOwnPropertyDescriptor:Ht,getOwnPropertyNames:jt,getOwnPropertySymbols:Vt,getPrototypeOf:Ut}=Object,le=globalThis,Xe=le.trustedTypes,Wt=Xe?Xe.emptyScript:"",Ft=le.reactiveElementPolyfillSupport,Y=(_,e)=>_,Te={toAttribute(_,e){switch(e){case Boolean:_=_?Wt:null;break;case Object:case Array:_=_==null?_:JSON.stringify(_)}return _},fromAttribute(_,e){let t=_;switch(e){case Boolean:t=_!==null;break;case Number:t=_===null?null:Number(_);break;case Object:case Array:try{t=JSON.parse(_)}catch{t=null}}return t}},tt=(_,e)=>!Ot(_,e),et={attribute:!0,type:String,converter:Te,reflect:!1,useDefault:!1,hasChanged:tt};Symbol.metadata??=Symbol("metadata"),le.litPropertyMetadata??=new WeakMap;var M=class extends HTMLElement{static addInitializer(e){this._$Ei(),(this.l??=[]).push(e)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(e,t=et){if(t.state&&(t.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(e)&&((t=Object.create(t)).wrapped=!0),this.elementProperties.set(e,t),!t.noAccessor){let s=Symbol(),n=this.getPropertyDescriptor(e,s,t);n!==void 0&&It(this.prototype,e,n)}}static getPropertyDescriptor(e,t,s){let{get:n,set:i}=Ht(this.prototype,e)??{get(){return this[t]},set(r){this[t]=r}};return{get:n,set(r){let o=n?.call(this);i?.call(this,r),this.requestUpdate(e,o,s)},configurable:!0,enumerable:!0}}static getPropertyOptions(e){return this.elementProperties.get(e)??et}static _$Ei(){if(this.hasOwnProperty(Y("elementProperties")))return;let e=Ut(this);e.finalize(),e.l!==void 0&&(this.l=[...e.l]),this.elementProperties=new Map(e.elementProperties)}static finalize(){if(this.hasOwnProperty(Y("finalized")))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(Y("properties"))){let t=this.properties,s=[...jt(t),...Vt(t)];for(let n of s)this.createProperty(n,t[n])}let e=this[Symbol.metadata];if(e!==null){let t=litPropertyMetadata.get(e);if(t!==void 0)for(let[s,n]of t)this.elementProperties.set(s,n)}this._$Eh=new Map;for(let[t,s]of this.elementProperties){let n=this._$Eu(t,s);n!==void 0&&this._$Eh.set(n,t)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(e){let t=[];if(Array.isArray(e)){let s=new Set(e.flat(1/0).reverse());for(let n of s)t.unshift(De(n))}else e!==void 0&&t.push(De(e));return t}static _$Eu(e,t){let s=t.attribute;return s===!1?void 0:typeof s=="string"?s:typeof e=="string"?e.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(e=>this.enableUpdating=e),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(e=>e(this))}addController(e){(this._$EO??=new Set).add(e),this.renderRoot!==void 0&&this.isConnected&&e.hostConnected?.()}removeController(e){this._$EO?.delete(e)}_$E_(){let e=new Map,t=this.constructor.elementProperties;for(let s of t.keys())this.hasOwnProperty(s)&&(e.set(s,this[s]),delete this[s]);e.size>0&&(this._$Ep=e)}createRenderRoot(){let e=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return Je(e,this.constructor.elementStyles),e}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(e=>e.hostConnected?.())}enableUpdating(e){}disconnectedCallback(){this._$EO?.forEach(e=>e.hostDisconnected?.())}attributeChangedCallback(e,t,s){this._$AK(e,s)}_$ET(e,t){let s=this.constructor.elementProperties.get(e),n=this.constructor._$Eu(e,s);if(n!==void 0&&s.reflect===!0){let i=(s.converter?.toAttribute!==void 0?s.converter:Te).toAttribute(t,s.type);this._$Em=e,i==null?this.removeAttribute(n):this.setAttribute(n,i),this._$Em=null}}_$AK(e,t){let s=this.constructor,n=s._$Eh.get(e);if(n!==void 0&&this._$Em!==n){let i=s.getPropertyOptions(n),r=typeof i.converter=="function"?{fromAttribute:i.converter}:i.converter?.fromAttribute!==void 0?i.converter:Te;this._$Em=n;let o=r.fromAttribute(t,i.type);this[n]=o??this._$Ej?.get(n)??o,this._$Em=null}}requestUpdate(e,t,s,n=!1,i){if(e!==void 0){let r=this.constructor;if(n===!1&&(i=this[e]),s??=r.getPropertyOptions(e),!((s.hasChanged??tt)(i,t)||s.useDefault&&s.reflect&&i===this._$Ej?.get(e)&&!this.hasAttribute(r._$Eu(e,s))))return;this.C(e,t,s)}this.isUpdatePending===!1&&(this._$ES=this._$EP())}C(e,t,{useDefault:s,reflect:n,wrapped:i},r){s&&!(this._$Ej??=new Map).has(e)&&(this._$Ej.set(e,r??t??this[e]),i!==!0||r!==void 0)||(this._$AL.has(e)||(this.hasUpdated||s||(t=void 0),this._$AL.set(e,t)),n===!0&&this._$Em!==e&&(this._$Eq??=new Set).add(e))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(t){Promise.reject(t)}let e=this.scheduleUpdate();return e!=null&&await e,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(let[n,i]of this._$Ep)this[n]=i;this._$Ep=void 0}let s=this.constructor.elementProperties;if(s.size>0)for(let[n,i]of s){let{wrapped:r}=i,o=this[n];r!==!0||this._$AL.has(n)||o===void 0||this.C(n,void 0,i,o)}}let e=!1,t=this._$AL;try{e=this.shouldUpdate(t),e?(this.willUpdate(t),this._$EO?.forEach(s=>s.hostUpdate?.()),this.update(t)):this._$EM()}catch(s){throw e=!1,this._$EM(),s}e&&this._$AE(t)}willUpdate(e){}_$AE(e){this._$EO?.forEach(t=>t.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(e)),this.updated(e)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(e){return!0}update(e){this._$Eq&&=this._$Eq.forEach(t=>this._$ET(t,this[t])),this._$EM()}updated(e){}firstUpdated(e){}};M.elementStyles=[],M.shadowRootOptions={mode:"open"},M[Y("elementProperties")]=new Map,M[Y("finalized")]=new Map,Ft?.({ReactiveElement:M}),(le.reactiveElementVersions??=[]).push("2.1.2");var Ne=globalThis,st=_=>_,de=Ne.trustedTypes,nt=de?de.createPolicy("lit-html",{createHTML:_=>_}):void 0,Me="$lit$",R=`lit$${Math.random().toFixed(9).slice(2)}$`,Re="?"+R,Kt=`<${Re}>`,O=document,Q=()=>O.createComment(""),J=_=>_===null||typeof _!="object"&&typeof _!="function",Pe=Array.isArray,dt=_=>Pe(_)||typeof _?.[Symbol.iterator]=="function",Le=`[ 	
\f\r]`,q=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,it=/-->/g,at=/>/g,B=RegExp(`>|${Le}(?:([^\\s"'>=/]+)(${Le}*=${Le}*(?:[^ 	
\f\r"'\`<>=]|("|')|))|$)`,"g"),rt=/'/g,ot=/"/g,ct=/^(?:script|style|textarea|title)$/i,Be=_=>(e,...t)=>({_$litType$:_,strings:e,values:t}),a=Be(1),D=Be(2),ps=Be(3),z=Symbol.for("lit-noChange"),d=Symbol.for("lit-nothing"),lt=new WeakMap,C=O.createTreeWalker(O,129);function ht(_,e){if(!Pe(_)||!_.hasOwnProperty("raw"))throw Error("invalid template strings array");return nt!==void 0?nt.createHTML(e):e}var _t=(_,e)=>{let t=_.length-1,s=[],n,i=e===2?"<svg>":e===3?"<math>":"",r=q;for(let o=0;o<t;o++){let l=_[o],h,c,u=-1,f=0;for(;f<l.length&&(r.lastIndex=f,c=r.exec(l),c!==null);)f=r.lastIndex,r===q?c[1]==="!--"?r=it:c[1]!==void 0?r=at:c[2]!==void 0?(ct.test(c[2])&&(n=RegExp("</"+c[2],"g")),r=B):c[3]!==void 0&&(r=B):r===B?c[0]===">"?(r=n??q,u=-1):c[1]===void 0?u=-2:(u=r.lastIndex-c[2].length,h=c[1],r=c[3]===void 0?B:c[3]==='"'?ot:rt):r===ot||r===rt?r=B:r===it||r===at?r=q:(r=B,n=void 0);let b=r===B&&_[o+1].startsWith("/>")?" ":"";i+=r===q?l+Kt:u>=0?(s.push(h),l.slice(0,u)+Me+l.slice(u)+R+b):l+R+(u===-2?o:b)}return[ht(_,i+(_[t]||"<?>")+(e===2?"</svg>":e===3?"</math>":"")),s]},X=class _{constructor({strings:e,_$litType$:t},s){let n;this.parts=[];let i=0,r=0,o=e.length-1,l=this.parts,[h,c]=_t(e,t);if(this.el=_.createElement(h,s),C.currentNode=this.el.content,t===2||t===3){let u=this.el.content.firstChild;u.replaceWith(...u.childNodes)}for(;(n=C.nextNode())!==null&&l.length<o;){if(n.nodeType===1){if(n.hasAttributes())for(let u of n.getAttributeNames())if(u.endsWith(Me)){let f=c[r++],b=n.getAttribute(u).split(R),m=/([.?@])?(.*)/.exec(f);l.push({type:1,index:i,name:m[2],strings:b,ctor:m[1]==="."?he:m[1]==="?"?_e:m[1]==="@"?ue:H}),n.removeAttribute(u)}else u.startsWith(R)&&(l.push({type:6,index:i}),n.removeAttribute(u));if(ct.test(n.tagName)){let u=n.textContent.split(R),f=u.length-1;if(f>0){n.textContent=de?de.emptyScript:"";for(let b=0;b<f;b++)n.append(u[b],Q()),C.nextNode(),l.push({type:2,index:++i});n.append(u[f],Q())}}}else if(n.nodeType===8)if(n.data===Re)l.push({type:2,index:i});else{let u=-1;for(;(u=n.data.indexOf(R,u+1))!==-1;)l.push({type:7,index:i}),u+=R.length-1}i++}}static createElement(e,t){let s=O.createElement("template");return s.innerHTML=e,s}};function I(_,e,t=_,s){if(e===z)return e;let n=s!==void 0?t._$Co?.[s]:t._$Cl,i=J(e)?void 0:e._$litDirective$;return n?.constructor!==i&&(n?._$AO?.(!1),i===void 0?n=void 0:(n=new i(_),n._$AT(_,t,s)),s!==void 0?(t._$Co??=[])[s]=n:t._$Cl=n),n!==void 0&&(e=I(_,n._$AS(_,e.values),n,s)),e}var ce=class{constructor(e,t){this._$AV=[],this._$AN=void 0,this._$AD=e,this._$AM=t}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(e){let{el:{content:t},parts:s}=this._$AD,n=(e?.creationScope??O).importNode(t,!0);C.currentNode=n;let i=C.nextNode(),r=0,o=0,l=s[0];for(;l!==void 0;){if(r===l.index){let h;l.type===2?h=new W(i,i.nextSibling,this,e):l.type===1?h=new l.ctor(i,l.name,l.strings,this,e):l.type===6&&(h=new pe(i,this,e)),this._$AV.push(h),l=s[++o]}r!==l?.index&&(i=C.nextNode(),r++)}return C.currentNode=O,n}p(e){let t=0;for(let s of this._$AV)s!==void 0&&(s.strings!==void 0?(s._$AI(e,s,t),t+=s.strings.length-2):s._$AI(e[t])),t++}},W=class _{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(e,t,s,n){this.type=2,this._$AH=d,this._$AN=void 0,this._$AA=e,this._$AB=t,this._$AM=s,this.options=n,this._$Cv=n?.isConnected??!0}get parentNode(){let e=this._$AA.parentNode,t=this._$AM;return t!==void 0&&e?.nodeType===11&&(e=t.parentNode),e}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(e,t=this){e=I(this,e,t),J(e)?e===d||e==null||e===""?(this._$AH!==d&&this._$AR(),this._$AH=d):e!==this._$AH&&e!==z&&this._(e):e._$litType$!==void 0?this.$(e):e.nodeType!==void 0?this.T(e):dt(e)?this.k(e):this._(e)}O(e){return this._$AA.parentNode.insertBefore(e,this._$AB)}T(e){this._$AH!==e&&(this._$AR(),this._$AH=this.O(e))}_(e){this._$AH!==d&&J(this._$AH)?this._$AA.nextSibling.data=e:this.T(O.createTextNode(e)),this._$AH=e}$(e){let{values:t,_$litType$:s}=e,n=typeof s=="number"?this._$AC(e):(s.el===void 0&&(s.el=X.createElement(ht(s.h,s.h[0]),this.options)),s);if(this._$AH?._$AD===n)this._$AH.p(t);else{let i=new ce(n,this),r=i.u(this.options);i.p(t),this.T(r),this._$AH=i}}_$AC(e){let t=lt.get(e.strings);return t===void 0&&lt.set(e.strings,t=new X(e)),t}k(e){Pe(this._$AH)||(this._$AH=[],this._$AR());let t=this._$AH,s,n=0;for(let i of e)n===t.length?t.push(s=new _(this.O(Q()),this.O(Q()),this,this.options)):s=t[n],s._$AI(i),n++;n<t.length&&(this._$AR(s&&s._$AB.nextSibling,n),t.length=n)}_$AR(e=this._$AA.nextSibling,t){for(this._$AP?.(!1,!0,t);e!==this._$AB;){let s=st(e).nextSibling;st(e).remove(),e=s}}setConnected(e){this._$AM===void 0&&(this._$Cv=e,this._$AP?.(e))}},H=class{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(e,t,s,n,i){this.type=1,this._$AH=d,this._$AN=void 0,this.element=e,this.name=t,this._$AM=n,this.options=i,s.length>2||s[0]!==""||s[1]!==""?(this._$AH=Array(s.length-1).fill(new String),this.strings=s):this._$AH=d}_$AI(e,t=this,s,n){let i=this.strings,r=!1;if(i===void 0)e=I(this,e,t,0),r=!J(e)||e!==this._$AH&&e!==z,r&&(this._$AH=e);else{let o=e,l,h;for(e=i[0],l=0;l<i.length-1;l++)h=I(this,o[s+l],t,l),h===z&&(h=this._$AH[l]),r||=!J(h)||h!==this._$AH[l],h===d?e=d:e!==d&&(e+=(h??"")+i[l+1]),this._$AH[l]=h}r&&!n&&this.j(e)}j(e){e===d?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,e??"")}},he=class extends H{constructor(){super(...arguments),this.type=3}j(e){this.element[this.name]=e===d?void 0:e}},_e=class extends H{constructor(){super(...arguments),this.type=4}j(e){this.element.toggleAttribute(this.name,!!e&&e!==d)}},ue=class extends H{constructor(e,t,s,n,i){super(e,t,s,n,i),this.type=5}_$AI(e,t=this){if((e=I(this,e,t,0)??d)===z)return;let s=this._$AH,n=e===d&&s!==d||e.capture!==s.capture||e.once!==s.once||e.passive!==s.passive,i=e!==d&&(s===d||n);n&&this.element.removeEventListener(this.name,this,s),i&&this.element.addEventListener(this.name,this,e),this._$AH=e}handleEvent(e){typeof this._$AH=="function"?this._$AH.call(this.options?.host??this.element,e):this._$AH.handleEvent(e)}},pe=class{constructor(e,t,s){this.element=e,this.type=6,this._$AN=void 0,this._$AM=t,this.options=s}get _$AU(){return this._$AM._$AU}_$AI(e){I(this,e)}},ut={M:Me,P:R,A:Re,C:1,L:_t,R:ce,D:dt,V:I,I:W,H,N:_e,U:ue,B:he,F:pe},Zt=Ne.litHtmlPolyfillSupport;Zt?.(X,W),(Ne.litHtmlVersions??=[]).push("3.3.3");var pt=(_,e,t)=>{let s=t?.renderBefore??e,n=s._$litPart$;if(n===void 0){let i=t?.renderBefore??null;s._$litPart$=n=new W(e.insertBefore(Q(),i),i,void 0,t??{})}return n._$AI(_),n};var Ce=globalThis,N=class extends M{constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){let e=super.createRenderRoot();return this.renderOptions.renderBefore??=e.firstChild,e}update(e){let t=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(e),this._$Do=pt(t,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return z}};N._$litElement$=!0,N.finalized=!0,Ce.litElementHydrateSupport?.({LitElement:N});var Gt=Ce.litElementPolyfillSupport;Gt?.({LitElement:N});(Ce.litElementVersions??=[]).push("4.2.2");var j={ATTRIBUTE:1,CHILD:2,PROPERTY:3,BOOLEAN_ATTRIBUTE:4,EVENT:5,ELEMENT:6},gt=_=>(...e)=>({_$litDirective$:_,values:e}),ge=class{constructor(e){}get _$AU(){return this._$AM._$AU}_$AT(e,t,s){this._$Ct=e,this._$AM=t,this._$Ci=s}_$AS(e,t){return this.update(e,t)}update(e,t){return this.render(...t)}};var{I:Ds}=ut;var mt=_=>_.strings===void 0;var Yt={},ft=(_,e=Yt)=>_._$AH=e;var F=gt(class extends ge{constructor(_){if(super(_),_.type!==j.PROPERTY&&_.type!==j.ATTRIBUTE&&_.type!==j.BOOLEAN_ATTRIBUTE)throw Error("The `live` directive is not allowed on child or event bindings");if(!mt(_))throw Error("`live` bindings can only contain a single expression")}render(_){return _}update(_,[e]){if(e===z||e===d)return e;let t=_.element,s=_.name;if(_.type===j.PROPERTY){if(e===t[s])return z}else if(_.type===j.BOOLEAN_ATTRIBUTE){if(!!e===t.hasAttribute(s))return z}else if(_.type===j.ATTRIBUTE&&t.getAttribute(s)===e+"")return z;return ft(_),e}});var bt=["B","KB","MB","GB","TB"],ee="\u2013";function yt(_){ee=_||"\u2013"}var Oe=_=>_==null||Number.isNaN(_);function p(_,e="en"){if(Oe(_))return ee;let t=Math.abs(_),s=0;for(;t>=1024&&s<bt.length-1;)t/=1024,s+=1;let n=t>=100||s===0?0:t>=10?1:2,i=new Intl.NumberFormat(e,{maximumFractionDigits:n}).format(t);return`${_<0?"\u2212":""}${i} ${bt[s]}`}function y(_,e="en"){return Oe(_)?ee:new Intl.NumberFormat(e).format(_)}function A(_,e="en"){return Oe(_)?ee:new Intl.NumberFormat(e,{style:"percent",maximumFractionDigits:0}).format(_)}function me(_,e,t="en"){if(!_)return e("never");let s=Math.round(Date.now()/1e3-_);if(s<60)return e("just_now");let n=new Intl.RelativeTimeFormat(t,{numeric:"auto"}),i=[[60,"second"],[60,"minute"],[24,"hour"],[7,"day"],[4.35,"week"],[12,"month"],[Number.POSITIVE_INFINITY,"year"]],r=s;for(let[o,l]of i){if(Math.abs(r)<o)return n.format(-Math.round(r),l);r/=o}return""}function k(_,e="en",t=!1){if(!_)return ee;let s=typeof _=="number"?new Date(_*1e3):new Date(_);return new Intl.DateTimeFormat(e,{dateStyle:"medium",timeStyle:t?"medium":"short"}).format(s)}var V=["#4f9bd9","#f0a04b","#5db36b","#d9667a","#9a7bd1","#3fb7b0","#c2b74a","#8d99a6"];function wt(_,e){let t=i=>{let r=[1,3,5].map(c=>parseInt(i.slice(c,c+2),16)/255),[o,l,h]=r.map(c=>c<=.03928?c/12.92:((c+.055)/1.055)**2.4);return .2126*o+.7152*l+.0722*h},[s,n]=[t(_),t(e)].sort((i,r)=>r-i);return(s+.05)/(n+.05)}function Ie(_){return wt(_,"#ffffff")>=wt(_,"#1f1f1f")?"#ffffff":"#1f1f1f"}function kt(_,e,t,s,n){let i=_.reduce((b,m)=>b+m.v,0);if(!i||!_.length)return[];let r=s*n/i,o=_.map(b=>({...b,a:b.v*r})),l=[],h={x:e,y:t,w:s,h:n},c=[],u=(b,m)=>{let g=b.reduce(($,S)=>$+S.a,0),v=Math.max(...b.map($=>$.a)),x=Math.min(...b.map($=>$.a));return Math.max(m*m*v/(g*g),g*g/(m*m*x))},f=b=>{let m=b.reduce((g,v)=>g+v.a,0);if(h.w>=h.h){let g=m/h.h,v=h.y;for(let x of b){let $=x.a/g;l.push({...x,x:h.x,y:v,w:g,h:$}),v+=$}h={x:h.x+g,y:h.y,w:h.w-g,h:h.h}}else{let g=m/h.w,v=h.x;for(let x of b){let $=x.a/g;l.push({...x,x:v,y:h.y,w:$,h:g}),v+=$}h={x:h.x,y:h.y+g,w:h.w,h:h.h-g}}};for(let b of o){let m=Math.min(h.w,h.h);!c.length||u([...c,b],m)<=u(c,m)?c.push(b):(f(c),c=[b])}return c.length&&f(c),l}function te(_,e,t){if(_==null)return e("value_unavailable");if(!_)return"\u2013";let s=86400/_;return s<60?e("rate_seconds",{n:Math.max(1,Math.round(s))}):s<3600?e("rate_minutes",{n:Math.round(s/60)}):e("rate_per_day",{n:y(_,t)})}function fe(_){let e=_?.error??_;return e===3||e?.code===3||/connection lost/i.test(String(e?.message||""))}function He(_){let e=_?.error??_;return e?.code==="unknown_command"||/not loaded/i.test(String(e?.message||""))}function be(_,e,t){if(t.type==="helper")return _("inactive_helper",{title:t.title,domain:t.domain});let s=e?.states?.[t.id]?.attributes?.friendly_name||t.id;return _(`inactive_${t.type}`,{name:s})}var qt=["default","7","3","1","drop","excluded"],se={7:7,3:3,1:1,drop:0,excluded:0},vt={sqlite:"SQLite",mysql:"MariaDB/MySQL",postgresql:"PostgreSQL"},P=150,Qt=["health","dead","switched_off","unused","events"],je="storage_manager.folds",$t=_=>class extends _{_tierLabel(e){let t=this.t,s=this._entities?.keep_days??this._overview?.data?.database?.keep_days;return e==="default"?t("tier_default",{days:s}):e==="excluded"?this._entities?.packages_available===!1?t("tier_excluded_needs_packages"):t("tier_excluded"):t(`tier_${e}`)}_reasonText(e,t){let s=this.t;if(!e)return"";let n=e.used||{},i={rate:te(t?.rows_24h,s,this.lang),share:A(e.facts?.attr_share||0,this.lang),attr_only:A(e.facts?.attr_only_share||0,this.lang),days:n.min_days||""};return s(`reason_${e.reason}`,i)}_noteChips(e){let t=this.t;if(!e)return d;let s=e.used||{},n=[];return e.protected&&n.push(a`<span class="tag ok">${t(`protected_${e.protected}`)}</span>`),(s.automations||s.scripts)&&n.push(a`<span class="tag" title=${t("note_automation_hint")}>${t("note_automation",{n:s.automations+s.scripts})}</span>`),s.min_days&&n.push(a`<span class="tag">${t("note_dashboard",{days:s.min_days})}</span>`),s.energy&&n.push(a`<span class="tag">${t("note_energy")}</span>`),e.facts?.state_class&&n.push(a`<span class="tag" title=${t("note_statistics_hint")}>${t("note_statistics")}</span>`),e.facts?.entity_category==="diagnostic"&&n.push(a`<span class="tag">${t("note_diagnostic")}</span>`),n}_integrationName(e){return this.hass?.localize?.(`component.${e}.title`)||this._entities?.integration_names?.[e]||e.replace(/_/g," ").replace(/^\w/,s=>s.toUpperCase())}_rowById(e){return this._entities?.rows.find(t=>t.entity_id===e)}_accept(e){let t=new Map(this._draft);for(let s of e){let n=this._rowById(s),i=n?.advice?.action;!n||!i||n.excluded_by_yaml||(i===this._original(n)?t.delete(s):t.set(s,{value:i,row:n}))}this._draft=t}async _dismiss(e,t=!1){try{await this._ws("dismiss",{entity_ids:e,undo:t}),await this._loadEntities()}catch(s){this._showToast(this._errorText(s))}}async _openDetail(e){this._detail={entity_id:e,loading:!0};try{this._detail=await this._ws("entity_detail",{entity_id:e})}catch(t){this._detail=void 0,this._showToast(this._errorText(t))}}_engineNote(e,t){let s=t?.dialect||e.dialect;if(!s||s==="sqlite")return d;let n=e.engine?.name||vt[s]||s,i=["MariaDB","MySQL","PostgreSQL"].includes(n);return a`<div class="banner ${i?"info":""}" style="margin-top:8px"><div class="txt">${this.t(i?"engine_sqlite_only":"engine_untested",{engine:n})}</div></div>`}_foldOpen(e,t=!1){if(!this._folds)try{this._folds=JSON.parse(window.localStorage.getItem(je)||"{}")||{}}catch{this._folds={}}return this._folds[e]??t}_setFold(e,t,s=!0){if(this._folds={...this._folds||{},[e]:t},!!s)try{let n=JSON.parse(window.localStorage.getItem(je)||"{}")||{};window.localStorage.setItem(je,JSON.stringify({...n,[e]:t}))}catch{}}_section(e,{title:t,meta:s=d,badge:n=d,actions:i=d,fold:r=!1,open:o=!1,state:l=""},h){let c=l?`${e}:${l}`:e,u=!r||this._foldOpen(c,o),f=`sec-${e}-title`,b=r?a`<h2 class="fold-title" id=${f}><button class="fold-toggle" aria-expanded=${u?"true":"false"}
            aria-controls=${u?`sec-${e}-body`:d} @click=${()=>this._setFold(c,!u)}>
            <span class="chev" aria-hidden="true">${u?"\u25BE":"\u25B8"}</span>${t}</button></h2>`:a`<h2 class="fold-title" id=${f}>${t}</h2>`;return a`<section class="card" id=${`sec-${e}`} tabindex="-1" aria-labelledby=${f}>
        <div class="fold-head">${b}${n}<span class="spacer"></span>${s}${i}</div>
        ${u?a`<div id=${`sec-${e}-body`}>${h()}</div>`:d}
      </section>`}_healthNotes(){return(this._health?.database?.checks||[]).filter(t=>t.status==="warning"||t.status==="error")}_jumpItems(e){let t=this.t,s=[],n=this._health?.database;if(n){let l=this._healthNotes().length;s.push({key:"health",label:t("jump_health"),note:l?t("jump_notes",{n:l}):null,bad:n.status==="error"})}e?.analysis_at&&s.push({key:"inbox",label:t("jump_inbox"),n:(e.inbox||[]).length});let i=this._dead;i&&(i.items.length||i.disabled.length)&&s.push({key:"dead",label:t("jump_dead"),n:i.items.length||null});let r=this._switched;r?.items.length&&s.push({key:"switched_off",label:t("jump_switched_off"),n:r.items.length});let o=this._unused;return o&&(o.items.length||o.off.length)&&s.push({key:"unused",label:t("jump_unused"),n:o.items.length||null}),(e?.event_types||[]).length&&s.push({key:"events",label:t("jump_events"),n:e.event_types.length}),e?.analysis_at&&s.push({key:"entities",label:t("jump_entities"),n:e.rows.length}),s}_renderJumpBar(e){let t=this._jumpItems(e);return t.length<2?d:a`<nav class="jumpbar" aria-label=${this.t("jump_label")} @scroll=${s=>this._edge(s.currentTarget)}>
        ${t.map(s=>a`<button class="chip" @click=${()=>this._goTo(s.key)}>${s.label}${s.n!=null?a` <span class="count">${y(s.n,this.lang)}</span>`:s.note?a` <span class="count ${s.bad?"bad":"warn"}">${s.note}</span>`:d}</button>`)}
      </nav>`}_edge(e){if(!e)return;let t=e.scrollLeft>2,s=e.scrollLeft+e.clientWidth<e.scrollWidth-2,n=t&&s?"both":t?"left":s?"right":null;n?e.setAttribute("data-more",n):e.removeAttribute("data-more")}_resetFilters(){this._search="",this._domain="",this._facets={},this._onlyOrphans=!1,this._onlyChanged=!1,this._onlyAdvice=!1,this._limit=P}async _goTo(e,{view:t,orphans:s,sort:n,facets:i,advice:r}={}){this._tab!=="database"&&this._setTab("database"),Qt.includes(e)&&this._setFold(e,!0,!1),t&&(this._resetFilters(),this._view=t,s&&(this._onlyOrphans=!0),r&&(this._onlyAdvice=!0),i&&(this._facets=i),n&&(this._sort=n));let o;for(let l=0;l<50&&(await this.updateComplete,o=this.renderRoot?.getElementById?.(`sec-${e}`),!o);l++)await new Promise(h=>setTimeout(h,100));o&&(o.scrollIntoView({behavior:"smooth",block:"start"}),o.focus({preventScroll:!0}),o.classList.remove("landed"),o.offsetWidth,o.classList.add("landed"))}_renderDatabase(){let e=this.t,t=this._overview,s=t.data.database,n=t.data.recorder,i=this._entities,r=s.analysis_running||this._working==="analyze";return a`
        ${s.schema&&!s.schema.ok?a`<div class="banner"><ha-icon icon="mdi:database-alert"></ha-icon>
              <div class="txt">${s.schema.error?e("schema_banner_error",{error:s.schema.error}):e("schema_banner",{version:s.schema.version??e("value_unavailable")})}</div></div>`:d}
        ${n.restart_required?a`<div class="banner"><ha-icon icon="mdi:restart-alert"></ha-icon>
              <div class="txt">${e("restart_banner",{n:n.pending_restart.length})}</div>
              <button class="btn primary" @click=${this._confirmRestart}>${e("restart")}</button></div>`:d}
        ${n.unwritten.length&&!n.packages.available?a`<div class="banner"><ha-icon icon="mdi:package-variant"></ha-icon>
              <div class="txt">${e("packages_banner")}</div>
              <button class="btn" @click=${()=>this._navigate("/config/repairs")}>${e("packages_open")}</button></div>`:d}
        ${n.core_entity_options==="writable"?a`<div class="banner info"><ha-icon icon="mdi:new-box"></ha-icon>
              <div class="txt">${e("core_options_banner")}</div></div>`:d}
        ${t.gui_recorder&&!t.gui_recorder_imported?a`<div class="banner info"><ha-icon icon="mdi:import"></ha-icon>
              <div class="txt">${e("gui_recorder_banner")}</div>
              <button class="btn" @click=${this._importGuiRecorder}>${e("gui_recorder_import")}</button></div>`:d}

        <div class="grid2">
          <div class="card">
            <div class="kpis">
              <button class="kpi link" title=${e("kpi_size_hint")} @click=${()=>this._goTo("entities",{view:"all",sort:"size",orphans:!1})}>
                <div class="v">${p(s.size,this.lang)}<span class="go" aria-hidden="true">›</span></div><div class="l">${e("db_size")}</div></button>
              <div class="kpi"><div class="v">${s.engine?.name||vt[s.dialect]||s.dialect||e("value_unavailable")}</div>
                <div class="l">${e("db_engine")}${s.engine?.version&&s.dialect!=="sqlite"?` ${s.engine.version}`:""}</div></div>
              <button class="kpi link" title=${e("kpi_keep_hint")} @click=${()=>this._setTab("settings")}>
                <div class="v">${e("days",{n:s.keep_days})}<span class="go" aria-hidden="true">›</span></div><div class="l">${e("db_keep")}</div></button>
              <div class="kpi"><div class="v">${r?a`<span class="spinner" style="width:18px;height:18px"></span>`:me(s.analysis_at,e,this.lang)}</div>
                <div class="l">${e("db_analysis")}</div></div>
            </div>
            ${s.obsolete?.states||s.obsolete?.events?a`<div class="row obsolete">
                  <span class="small">${e("obsolete",{n:y((s.obsolete.states||0)+(s.obsolete.events||0),this.lang),bytes:p(s.obsolete.bytes,this.lang),days:s.obsolete.keep_days})}</span>
                  <span class="spacer"></span>
                  <button class="btn" ?disabled=${!!this._working} @click=${()=>this._previewAndClean(["purge"])}>${e("obsolete_purge")}</button>
                </div>`:d}
            <div class="row" style="margin-top:12px">
              <span class="muted small">${i?.estimated_sizes===!1?e("db_calibrated"):i?.dialect==="mysql"&&i?.calibrated?e("db_estimated_innodb"):i?.scaled_to_file?e("db_scaled"):e("db_estimated")}
                ${n.yaml_filters?.uses_include?a` <b>${e("yaml_include_warning")}</b>`:d}</span>
              <span class="spacer"></span>
              <button class="btn" ?disabled=${r||!!this._working} @click=${this._analyze}>${e("analyze")}</button>
            </div>
            ${this._engineNote(s,i)}
            ${this._renderAnalysisProgress(s)}
          </div>
          ${this._renderEffect(i)}
        </div>
        ${this._renderPostDisable()}
        ${this._renderJumpBar(i)}
        ${this._window.renderResult()}
        ${this._renderDbHealth()}

        ${i?i.analysis_at?this._renderInbox(i):a`<div class="card"><p class="muted">${e("analysis_needed")}</p></div>`:a`<div class="card"><div class="center"><span class="spinner"></span></div></div>`}
        ${this._renderDead()} ${this._renderSwitchedOff()} ${this._renderUnused()} ${this._renderEvents(i)}
        ${i?.analysis_at?this._renderExplorer(i):d}
        ${this._renderDetailSheet()}
      `}_renderDetailSheet(){let e=this._detail,t=e?this._rowById(e.entity_id):void 0;return a`<sm-detail-sheet .host=${this} .hass=${this.hass} .detail=${e} .row=${t}
        .value=${t?this._effective(t):"default"} .busy=${this._working} .raw=${this._raw} .tpl=${this._tpl}
        .setUp=${e?this._overview?.data?.lean_templates?.[e.entity_id]:void 0}
        @close=${()=>this._detail=void 0}></sm-detail-sheet>`}_renderDead(){let e=this.t,t=this._dead;if(!t||!t.items.length&&!t.disabled.length)return d;let s=this._deadSel||new Set,n=t.items.filter(c=>c.selectable),i=t.items.filter(c=>!c.selectable),r=!!this._working,o=n.filter(c=>s.has(c.entity_id)),l=(c,u)=>{let f=new Set(s);u?f.add(c):f.delete(c),this._deadSel=f},h=c=>a`<span class="muted small">${c.entity_id} · ${e(`dead_kind_${c.kind}`)}
        · ${c.no_value_recorded?e("dead_never",{date:k(c.since,this.lang)}):e("dead_since",{date:k(c.since,this.lang)})}
        ${c.bytes?` \xB7 ${p(c.bytes,this.lang)}`:""}</span>`;return this._section("dead",{title:t.items.length?e("dead_title_n",{n:t.items.length}):e("dead_title"),meta:t.bytes?a`<span class="muted small">${p(t.bytes,this.lang)}</span>`:d,fold:!0},()=>a`
        <p class="muted small" style="margin-top:0">${e("dead_hint")}</p>
        ${n.length?a`<div class="dead-actions">
              <button class="linklike" ?disabled=${r} @click=${()=>this._deadSel=o.length===n.length?new Set:new Set(n.map(c=>c.entity_id))}>
                ${e(o.length===n.length?"dead_select_none":"dead_select_all")}</button>
              <span class="spacer"></span>
              <button class="btn" ?disabled=${r||!o.length} @click=${()=>this._confirmDisableDead(o)}>
                ${e("dead_disable",{n:o.length})}</button>
              <button class="btn danger" ?disabled=${r||!o.length}
                @click=${()=>this._previewAndClean(["dead"],{entity_ids:o.map(c=>c.entity_id)})}>
                ${e("dead_disable_delete")}</button>
            </div>
            <ul class="dead-list">${n.map(c=>a`<li><label class="check-line"><input type="checkbox" .checked=${F(s.has(c.entity_id))}
                ?disabled=${r} @change=${u=>l(c.entity_id,u.target.checked)} />
                <span>${c.name}<br />${h(c)}${c.inactive?.length?a`<br /><span class="small">${e("detail_inactive",{names:this._inactiveNames(c)})}</span>`:d}</span></label></li>`)}</ul>`:d}
        ${i.length?a`<h4>${e("dead_blocked_title",{n:i.length})}</h4>
              <p class="muted small" style="margin-top:0">${e("dead_blocked_hint")}</p>
              <ul class="group-members">${i.map(c=>a`<li><button class="linklike" @click=${()=>this._openDetail(c.entity_id)}>${c.name}</button><br />${h(c)}
                  <div class="small">${c.kind==="yaml"?e("dead_yaml_hint"):e("dead_used",{list:this._usageSummary(c.used)})}</div></li>`)}</ul>`:d}
        ${t.disabled.length?a`<h4>${e("dead_disabled_title",{n:t.disabled.length})}</h4>
              <ul class="group-members">${t.disabled.map(c=>a`<li>${c.name} <span class="muted small">${c.entity_id} · ${k(c.at,this.lang)}</span>
                  <button class="linklike" ?disabled=${r} @click=${()=>this._enableDead([c.entity_id])}>${e("dead_enable")}</button></li>`)}</ul>
              <p class="muted small">${e("dead_enable_hint")}</p>`:d}`)}_otherCards(e){let t=new Set([...(e.dashboards||[]).map(s=>s.dashboard),...e.statistics_cards||[]]);return(e.dashboard_cards||[]).filter(s=>!t.has(s))}_usageSummary(e){let t=this.t;if(!e)return"";let s=[],n=(i,r)=>r&&s.push(t(i,{n:r}));return n("dead_used_automations",(e.automations||[]).length),n("dead_used_scripts",(e.scripts||[]).length),n("dead_used_helpers",(e.helpers||[]).length),n("dead_used_dashboards",new Set([...e.dashboard_cards||[],...e.statistics_cards||[],...(e.dashboards||[]).map(i=>i.dashboard)]).size),n("dead_used_yaml",(e.yaml||[]).length),e.energy&&s.push(t("dead_used_energy")),s.join(", ")}_inactiveNames(e){return(e.inactive||[]).map(t=>be(this.t,this.hass,t)).join(", ")}_deadInactiveNotes(e){return e.filter(t=>t.inactive?.length).map(t=>this.t("dead_inactive_note",{name:t.name,names:this._inactiveNames(t)}))}_confirmDisableDead(e){let t=this.t,s=this._deadInactiveNotes(e);this._dialog={title:t("dead_disable_title"),body:a`<p>${t("dead_disable_body")}</p>
          <ul>${e.slice(0,30).map(n=>a`<li>${n.name} <span class="muted small">${n.entity_id}</span></li>`)}
            ${e.length>30?a`<li class="muted">${t("more_n",{n:e.length-30})}</li>`:d}</ul>
          ${s.map(n=>a`<p class="small">${n}</p>`)}`,confirm:t("dead_disable",{n:e.length}),typed:e.length>=25?e.length:0,action:()=>this._disableDead(e.map(n=>n.entity_id))}}async _disableDead(e){this._working="disable_dead";try{let t=await this._ws("disable_dead",{entity_ids:e});this._showToast(this.t("dead_disabled_done",{n:t.disabled.length})),this._deadSel=new Set,await Promise.all([this._loadDead(),this._loadOverview()])}catch(t){this._showToast(this._errorText(t))}finally{this._working=null}}async _enableDead(e){this._working="enable_dead";try{let t=await this._ws("enable_dead",{entity_ids:e});this._showToast(this.t("dead_enabled_done",{n:t.enabled.length})),await Promise.all([this._loadDead(),this._loadOverview()])}catch(t){this._showToast(this._errorText(t))}finally{this._working=null}}_renderSwitchedOff(){let e=this.t,t=this._switched;return t?.items.length?this._section("switched_off",{title:e("switched_off_title_n",{n:t.items.length}),meta:t.bytes?a`<span class="muted small">${p(t.bytes,this.lang)}</span>`:d,fold:!0},()=>a`
        <p class="muted small" style="margin-top:0">${e("switched_off_hint")}</p>
        ${t.items.map(s=>a`<div class="list-row">
            <div>${s.name} <span class="tag">${e(`switched_off_kind_${s.kind}`)}</span>
              <div class="muted small">${s.entity_id} · ${e(s.disabled?"switched_off_disabled":"switched_off_off",{date:k(s.since,this.lang)})}</div>
              ${s.inactive?.length?a`<div class="small">${e("detail_inactive",{names:this._inactiveNames(s)})}</div>`:d}
            </div>
            <div class="num">${s.bytes?p(s.bytes,this.lang):d}</div>
            <div><button class="btn" @click=${()=>this._navigate(s.path)}>${e("switched_off_open")}</button></div>
          </div>`)}
        <p class="muted small">${e("switched_off_after")}</p>`):d}_renderUnused(){let e=this.t,t=this._unused;if(!t||!t.items.length&&!t.off.length)return d;let s=["noise","time","excluded","disabled","stale_import"].map(i=>({kind:i,items:t.items.filter(r=>r.kind===i)})).filter(i=>i.items.length),n=!!this._working;return this._section("unused",{title:t.items.length?e("unused_title_n",{n:t.items.length}):e("unused_title"),meta:t.bytes?a`<span class="muted small">${p(t.bytes,this.lang)}</span>`:d,fold:!0},()=>a`
        <p class="muted small" style="margin-top:0">${e("unused_hint")}</p>
        ${s.map(i=>{let r=this._unusedOpen===i.kind,o=i.items.reduce((h,c)=>h+c.bytes,0),l=(i.kind==="noise"||i.kind==="time")&&!t.packages;return a`<div class="list-row">
            <div>
              <button class="linklike group-toggle" aria-expanded=${r?"true":"false"}
                @click=${()=>this._unusedOpen=r?null:i.kind}>
                <span class="chev">${r?"\u25BE":"\u25B8"}</span>${e(`unused_${i.kind}`,{n:i.items.length})}</button>
              <div class="muted small">${e(l?"unused_needs_packages":`unused_${i.kind}_hint`)}</div>
              ${r?a`<ul class="group-members">${i.items.slice(0,30).map(h=>a`<li>${h.name} <span class="muted small">${p(h.bytes,this.lang)}${h.last?` \xB7 ${e("unused_last",{date:k(h.last,this.lang)})}`:""}</span></li>`)}${i.items.length>30?a`<li class="muted">${e("more_n",{n:i.items.length-30})}</li>`:d}</ul>`:d}
            </div>
            <div class="num">${p(o,this.lang)}</div>
            <div><button class="btn" ?disabled=${n||l}
              @click=${()=>this._previewAndClean(["unused_statistics"],{statistic_ids:i.items.map(h=>h.statistic_id)})}>
              ${e(i.kind==="noise"||i.kind==="time"?"unused_switch_off":"unused_delete")}</button></div>
          </div>`})}
        ${t.off.length?a`<h4>${e("unused_off_title",{n:t.off.length})}</h4>
              <p class="muted small" style="margin-top:0">${e("unused_off_hint")}</p>
              <ul class="group-members">${t.off.map(i=>a`<li>${this.hass.states[i]?.attributes?.friendly_name||i}
                  <button class="linklike" ?disabled=${n} @click=${()=>this._statisticsOn([i])}>${e("unused_on")}</button></li>`)}</ul>`:d}`)}async _statisticsOn(e){this._working="statistics_on";try{let t=await this._ws("statistics_on",{entity_ids:e});this._showToast(this.t(t.packages_missing?"packages_banner":"unused_on_done")),await Promise.all([this._loadUnused(),this._loadOverview()])}catch(t){this._showToast(this._errorText(t))}finally{this._working=null}}_renderEvents(e){let t=this.t,s=e?.event_types||[];if(!s.length)return d;let n=this._overview?.data?.system_log,i=!!this._working,r=s.filter(l=>l.excluded&&l.deletable),o=s.reduce((l,h)=>l+(h.est_bytes||0),0);return this._section("events",{title:t("events_title_n",{n:s.length}),meta:o?a`<span class="muted small">${p(o,this.lang)}</span>`:d,fold:!0},()=>a`
        <p class="muted small" style="margin-top:0">${t("events_hint")}</p>
        ${n?.fire_event?a`<div class="banner" style="margin:8px 0"><div class="txt">${t("system_log_fire_event",{rows:y(n.rows,this.lang)})}</div></div>`:d}
        ${s.slice(0,12).map(l=>a`<div class="list-row">
            <div><code>${l.event_type}</code>
              ${l.excluded?a` <span class="tag">${t("events_excluded")}</span>`:l.deletable?a` <span class="tag warn" title=${t("events_still_recorded_hint")}>${t("events_still_recorded")}</span>`:d}
              ${l.logbook?a` <span class="tag">${t("events_logbook")}</span>`:d}</div>
            <div class="num">${y(l.rows,this.lang)}${l.est_bytes?a`<br /><span class="muted small">${p(l.est_bytes,this.lang)}</span>`:d}</div>
            <div>${l.deletable?a`<button class="btn" ?disabled=${i} @click=${()=>this._previewAndClean(["events"],{event_types:[l.event_type]})}>${t("events_delete")}</button>`:d}</div>
          </div>`)}
        ${r.length>1?a`<div class="row" style="margin-top:8px"><button class="btn" ?disabled=${i}
              @click=${()=>this._previewAndClean(["events"],{event_types:r.map(l=>l.event_type)})}>${t("events_delete_excluded",{n:r.length})}</button></div>`:d}`)}_renderInbox(e){let t=this.t,s=e.inbox||[],n=r=>r.entity_ids||[r.entity_id],i=s.flatMap(n).filter(r=>!this._draft.has(r));return this._section("inbox",{title:t("inbox_title"),meta:s.length?a`<span class="muted small">${t("inbox_summary",{n:s.length,bytes:p(e.inbox_saving,this.lang)})}</span>`:d},()=>a`
        ${s.length===0?a`<p class="muted">${t("inbox_empty")}</p>`:a`
              <p class="muted small" style="margin-top:-4px">${t("inbox_hint")}
                <button class="linklike" @click=${()=>this._setTab("settings")}>${t("kinds_link")}</button></p>
              ${s.map(r=>this._renderInboxItem(r))}
              <div class="row" style="margin-top:12px">
                ${e.dismissed_count?a`<button class="btn" @click=${()=>this._dismiss([],!0)}>${t("inbox_show_dismissed",{n:e.dismissed_count})}</button>`:d}
                <span class="spacer"></span>
                <button class="btn primary" ?disabled=${!i.length}
                  @click=${()=>this._accept(i)}>${t("inbox_accept_all",{n:i.length})}</button>
              </div>`}
        ${!s.length&&e.dismissed_count?a`<button class="btn" @click=${()=>this._dismiss([],!0)}>${t("inbox_show_dismissed",{n:e.dismissed_count})}</button>`:d}`)}_renderKinds(e){let t=this.t;if(!e)return a`<div class="card"><h2>${t("kinds_title")}</h2><div class="center"><span class="spinner"></span></div></div>`;let s=e.kinds||[],n=s.filter(i=>i.value).length;return a`<div class="card">
        <h2>${t("kinds_title")}
          <span class="spacer"></span>
          ${n?a`<span class="tag">${t("kinds_changed",{n})}</span>`:d}
        </h2>
        <p class="muted small" style="margin-top:0">${t("kinds_hint")}</p>
        <p class="muted small">${t("kinds_auto_hint")}</p>
        ${s.length?s.map(i=>this._renderKind(i)):a`<p class="muted">${t("analysis_needed")}</p>`}
      </div>`}_renderSettingsTab(){let e=this.t,t=this._entities;return a`
        ${this._renderKinds(t)}
        ${this._renderSettings(t)}
        ${this._renderInclude()}
        ${this._renderStatsRetention()}
        <div class="card">
          <h2>${e("more_options_title")}</h2>
          <p class="muted small" style="margin-top:0">${e("more_options_hint")}</p>
          <button class="btn" @click=${()=>this._navigate("/config/integrations/integration/storage_manager")}>${e("options")}</button>
        </div>`}_renderInclude(){let e=this.t,t=this._includePlan,s=!!this._working,n=i=>y(i,this.lang);return a`<div class="card" id="include">
        <h2 class="wrap">${e("include_title")}</h2>
        <p class="muted small" style="margin-top:0">${e("include_hint")}</p>
        ${t?a`
            ${t.uses_include?a`<p class="small warn-text">${e("include_already")}</p>`:d}
            ${t.conflicts&&Object.keys(t.conflicts).length?a`<p class="small warn-text">${e("include_conflict",{list:[...t.conflicts.domains||[],...t.conflicts.entity_globs||[]].join(", ")})}</p>`:d}
            <p><b>${e("include_summary",{n:n(t.include),total:n(t.recorded)})}</b></p>
            <p class="small">${e(t.by_reason.unknown?"include_reasons":"include_reasons_known",{used:n(t.by_reason.used),statistics:n(t.by_reason.statistics),unknown:n(t.by_reason.unknown)})}${t.by_reason.copy?` ${e("include_copies",{n:n(t.by_reason.copy)})}`:""}</p>
            <label class="check-line small"><input type="checkbox" .checked=${F(t.keep_statistics)} ?disabled=${s}
              @change=${i=>this._loadInclude(i.target.checked)} />${e("include_keep_statistics")}</label>
            <p>${t.dropped?e("include_dropped",{n:n(t.dropped),rows:n(t.dropped_rows_24h),share:A(t.dropped_share,this.lang),bytes:p(t.dropped_bytes,this.lang)}):e("include_nothing")}</p>
            ${t.biggest.length?a`<h4>${e("include_biggest")}</h4>
                  <div class="include-list">${t.biggest.map(i=>a`<div class="include-row">
                    <button class="linklike" @click=${()=>this._openDetail(i.entity_id)}>${i.name}</button>
                    <code class="muted small">${i.entity_id}</code>
                    <span class="num small">${e("include_per_day",{n:n(i.rows_24h)})}</span>
                  </div>`)}</div>
                  ${t.dropped>t.biggest.length?a`<p class="muted small">${e("include_more",{n:n(t.dropped-t.biggest.length)})}</p>`:d}`:d}
            ${t.include&&!(t.conflicts&&Object.keys(t.conflicts).length)?a`<h4>${e("include_before")}</h4>
                  <ul class="small include-notes">
                    <li>${e("include_note_new")}</li>
                    <li>${e("include_note_history")}</li>
                    <li>${e("include_note_exclude")}</li>
                    <li>${e("include_note_unknown")}</li>
                    <li>${e("include_note_where")}</li>
                  </ul>
                  <details class="include-yaml"><summary class="small">${e("include_yaml",{n:n(t.include)})}</summary>
                    <pre>${t.yaml}</pre>
                  </details>
                  <div class="dead-actions">
                    <button class="btn" ?disabled=${s} @click=${()=>this._loadInclude(t.keep_statistics)}>${e("include_recalc")}</button>
                    <span class="spacer"></span>
                    <button class="btn primary" @click=${()=>this._copy(t.yaml)}>${e("include_copy")}</button>
                  </div>`:d}`:a`<button class="btn" ?disabled=${s} @click=${()=>this._loadInclude(!0)}>${e("include_calc")}</button>
              ${this._working==="include_plan"?a`<span class="muted small"> ${e("include_working")}</span>`:d}`}
      </div>`}_renderStatsRetention(){let e=this.t,t=this._statsRet;if(!t)return d;let s=this._statsDraft||{},n=!!this._working,i=c=>c==null?e("stats_ret_forever"):c===12?e("stats_ret_year"):c%12===0?e("stats_ret_years",{n:c/12}):e("stats_ret_months",{n:c}),r=c=>a`<select .value=${String(s[c]??"")} ?disabled=${n}
          aria-label=${e(c==="energy"?"stats_ret_energy":"stats_ret_other")}
          @change=${u=>{this._statsDraft={...s,[c]:u.target.value===""?null:Number(u.target.value)},this._loadStatsPlan()}}>
          <option value="" ?selected=${s[c]==null}>${i(null)}</option>
          ${t.options.map(u=>a`<option value=${u} ?selected=${s[c]===u}>${i(u)}</option>`)}
        </select>`,o=this._statsPlan,l=s.stats!==t.stats_months||s.energy!==t.energy_months,h=c=>{let u=o?.groups?.[c];return!u||u.months==null?e("stats_ret_kept"):u.rows?e("stats_ret_frees",{n:y(u.statistics,this.lang),rows:y(u.rows,this.lang),bytes:p(u.bytes,this.lang),date:u.oldest?k(u.oldest,this.lang):""}):e("stats_ret_nothing_older")};return a`<div class="card">
        <h2 class="wrap">${e("stats_ret_title")}</h2>
        <p class="muted small" style="margin-top:0">${e("stats_ret_hint")}</p>
        <div class="list-row kind-row">
          <div><div>${e("stats_ret_other")}</div><div class="muted small">${h("other")}</div></div>
          ${r("stats")}
        </div>
        <div class="list-row kind-row">
          <div><div>${e("stats_ret_energy")}</div><div class="muted small">${h("energy")}</div></div>
          ${r("energy")}
        </div>
        <p class="small ${t.active?"":"muted"}">${t.active?e("stats_ret_active"):s.stats==null&&s.energy==null?e("stats_ret_off"):e("stats_ret_pending")}</p>
        <div class="dead-actions">
          <span class="spacer"></span>
          <button class="btn" ?disabled=${n||!l} @click=${()=>this._saveStatsRetention(!1)}>${e("settings_save")}</button>
          <button class="btn danger" ?disabled=${n||s.stats==null&&s.energy==null} @click=${()=>this._saveStatsRetention(!0)}>${e("stats_ret_apply")}</button>
        </div>
      </div>`}_renderKind(e){let t=this.t,s=["7","3","1","drop",...e.statistics_only?[]:["excluded"],"off"],n=i=>i==="off"?t("kind_off"):this._tierLabel(i);return a`<div class="list-row kind-row">
        <div>
          <div>${t(`kind_${e.kind}`)}</div>
          <div class="muted small">${t(`kind_${e.kind}_desc`)}</div>
          <div class="muted small">${e.entities?t(e.saving?"kind_stats":"kind_stats_nosave",{n:y(e.entities,this.lang),bytes:p(e.bytes,this.lang),saving:p(e.saving,this.lang)}):t("kind_none")}${this._kindRecs(e.kind)?a` <button class="linklike small" @click=${()=>this._goTo("entities",{view:"all",facets:{kind:e.kind},advice:!0})}>${t("kind_recs",{n:y(this._kindRecs(e.kind),this.lang)})} ›</button>`:d}</div>
          <label class="small kind-auto">
            <input type="checkbox" .checked=${!!e.auto&&e.value!=="off"}
              ?disabled=${!!this._working||e.value==="off"}
              @change=${i=>this._setKindAuto(e.kind,i.target.checked)} />
            ${e.auto&&e.value!=="off"?t("kind_auto_since",{date:k(e.auto,this.lang)}):t("kind_auto")}
          </label>
        </div>
        <div></div>
        <div>
          <select aria-label=${t(`kind_${e.kind}`)} ?disabled=${!!this._working}
            @change=${i=>this._setKind(e.kind,i.target.value||null)}>
            <option value="" ?selected=${!e.value}>${t("kind_default",{tier:n(e.default)})}</option>
            ${s.map(i=>a`<option value=${i} ?selected=${e.value===i}>${n(i)}</option>`)}
          </select>
        </div>
      </div>`}_kindRecs(e){return(this._entities?.rows||[]).filter(t=>t.advice?.action&&t.advice.kind===e).length}_setKind(e,t){return this._sendKinds({rules:{[e]:t}})}_setKindAuto(e,t){return this._sendKinds({auto:{[e]:t}})}async _sendKinds(e){this._working="kinds";try{await this._ws("kind_rules",e),await Promise.all([this._loadEntities(),this._loadOverview()]),this._showToast(this.t("kinds_saved"))}catch(t){this._showToast(this._errorText(t))}finally{this._working=null}}_toggleGroup(e){let t=new Set(this._openGroups||[]);t.has(e)?t.delete(e):t.add(e),this._openGroups=t}_renderInboxItem(e){let t=this.t,s=this._rowById(e.entity_id),n=e.entity_ids||[e.entity_id],i=n.every(l=>this._draft.get(l)?.value===e.action),r=this._openGroups?.has(`inbox:${e.group}`),o=e.entity_ids?a`<button class="linklike t" @click=${()=>this._toggleGroup(`inbox:${e.group}`)}>
            ${t("inbox_group_title",{integration:this._integrationName(e.integration),n:e.count})}</button>`:a`<button class="linklike t" @click=${()=>this._openDetail(e.entity_id)}>${e.name}</button>`;return a`<div class="rec ${e.conflict?"conflict":""}">
        <div class="ico"><ha-icon icon=${e.conflict?"mdi:alert-outline":e.entity_ids?"mdi:format-list-group":"mdi:lightbulb-on-outline"}></ha-icon></div>
        <div>
          ${o}
          <div class="muted small">${e.entity_ids?t(`group_reason_${e.reason}`,{n:e.count}):this._reasonText(e,s)}</div>
          ${e.hint?a`<div class="small hint">${t(`hint_${e.hint}`)}</div>`:d}
          <div class="chips">
            <span class="tag ${e.conflict?"warn":"ok"}">→ ${this._tierLabel(e.action)}</span>
            ${this._noteChips({...e,protected:null})}
          </div>
          ${e.entity_ids&&r?a`<ul class="group-members">${e.entity_ids.map(l=>a`<li><button class="linklike" @click=${()=>this._openDetail(l)}>${this._rowById(l)?.name||l}</button></li>`)}</ul>`:d}
        </div>
        <div class="act row">
          ${e.saving?a`<span class="amount">${p(e.saving,this.lang)}</span>`:d}
          ${i?a`<span class="tag ok">${t("inbox_in_draft")}</span>`:a`<button class="btn" @click=${()=>this._dismiss(n)}>${t("inbox_dismiss")}</button>
                <button class="btn primary" @click=${()=>this._accept(n)}>${t("inbox_accept")}</button>`}
        </div>
      </div>`}_renderEffect(e){let t=this.t,s=(e?.size_history||[]).filter(l=>l[1]>0||l[2]>0),n=s.filter(l=>l[3]===1&&l[2]>0),i=(e?.changes||[]).map(l=>new Date(l).getTime()/1e3),r=n.length>=2?n.map(l=>[l[0],l[2]]):s.map(l=>[l[0],l[1]]),o=t("effect_waiting");if(r.length>=2&&i.length){let l=i.find(u=>u>=r[0][0])??i[i.length-1],h=[...r].reverse().find(u=>u[0]<=l)||r[0],c=r[r.length-1];if(c[0]>h[0]&&h[1]>0){let u=(c[1]-h[1])/h[1];o=t(n.length>=2?"effect_since_change_data":"effect_since_change",{delta:`${u<=0?"\u2212":"+"}${A(Math.abs(u),this.lang)}`,bytes:p(Math.abs(c[1]-h[1]),this.lang),date:k(h[0],this.lang)})}}else r.length>=2&&(o=t("effect_no_changes"));return a`<div class="card">
        <h2>${t("effect_title")}</h2>
        ${s.length>=2?this._sizeChart(s,i):a`<p class="muted small">${t("effect_need_samples")}</p>`}
        <p class="small" style="margin:8px 0 0">${o}</p>
        ${this._window.renderBar()}
        ${s.length>=2&&n.length<2?a`<p class="muted small" style="margin:4px 0 0">${t("effect_data_soon")}</p>`:d}
      </div>`}_sizeChart(e,t){let s=e.find(w=>w[3]===1&&w[2]>0),i=e.filter(w=>w[3]===1&&w[2]>0).length>=2?e.filter(w=>w[0]>=s[0]):e,r=320,o=96,l=44,h=i.map(w=>w[0]),c=i.map(w=>[w[0],w[1]]).filter(w=>w[1]>0),u=i.filter(w=>w[3]===1&&w[2]>0).map(w=>[w[0],w[2]]),f=[...c,...u].map(w=>w[1]),b=Math.min(...h),m=Math.max(...h,b+1),g=Math.min(...f),v=Math.max(...f),x=Math.max((v-g)*.1,v*.01,1),$=Math.max(g-x,0),S=v+x,L=w=>l+(w-b)/(m-b)*(r-l),ie=w=>o-(w-$)/(S-$)*o,U=w=>w.map((Z,Ae)=>`${Ae?"L":"M"}${L(Z[0]).toFixed(1)},${ie(Z[1]).toFixed(1)}`).join(" "),Bt=w=>{let Z=w.currentTarget.getBoundingClientRect(),Ae=(w.clientX-Z.left)/Z.width*r;return b+(Math.min(Math.max(Ae,l),r)-l)/(r-l)*(m-b)},Ct=w=>Math.min(Math.max(w,b),m),Ye=this._window.selection(),Se=this._window.pointer(Bt),ae=Ye?Ye.map(Ct):null;return a`<svg class="chart window" viewBox="0 0 ${r} ${o+30}" role="img" aria-label=${this.t("effect_title")}
        @pointerdown=${Se.down} @pointermove=${Se.move} @pointerup=${Se.up}>
        ${ae?D`<rect x=${L(Math.min(...ae))} y="0" width=${Math.max(Math.abs(L(ae[1])-L(ae[0])),1)} height=${o} fill="var(--primary-color)" opacity="0.15"></rect>`:d}
        ${D`<line x1=${l} x2=${r} y1="0" y2="0" stroke="var(--divider-color)"></line>
          <line x1=${l} x2=${r} y1=${o} y2=${o} stroke="var(--divider-color)"></line>
          <text x=${l-4} y="8" font-size="9" text-anchor="end" fill="var(--secondary-text-color)">${p(S,this.lang)}</text>
          <text x=${l-4} y=${o} font-size="9" text-anchor="end" fill="var(--secondary-text-color)">${p($,this.lang)}</text>
          ${t.filter(w=>w>=b&&w<=m).map(w=>D`<line x1=${L(w)} x2=${L(w)} y1="0" y2=${o} stroke="var(--warning-color, #ffa600)" stroke-dasharray="3 3"></line>`)}
          ${c.length>=2?D`<path d=${U(c)} fill="none" stroke="var(--secondary-text-color)" stroke-width="1.25" stroke-dasharray="4 3"></path>`:d}
          ${u.length>=2?D`<path d=${U(u)} fill="none" stroke="var(--sm-c1)" stroke-width="2"></path>`:d}
          <text x=${l} y=${o+12} font-size="10" fill="var(--secondary-text-color)">${k(b,this.lang)}</text>
          <text x=${r} y=${o+12} font-size="10" text-anchor="end" fill="var(--secondary-text-color)">${k(m,this.lang)}</text>
          ${u.length>=2?D`<line x1=${l} x2=${l+14} y1=${o+24} y2=${o+24} stroke="var(--sm-c1)" stroke-width="2"></line>
            <text x=${l+18} y=${o+27} font-size="10" fill="var(--secondary-text-color)">${this.t("effect_legend_data")}</text>`:d}
          <line x1=${l+110} x2=${l+124} y1=${o+24} y2=${o+24} stroke="var(--secondary-text-color)" stroke-dasharray="4 3"></line>
          <text x=${l+128} y=${o+27} font-size="10" fill="var(--secondary-text-color)">${this.t("effect_legend_file")}</text>
          <line x1=${l+200} x2=${l+210} y1=${o+24} y2=${o+24} stroke="var(--warning-color, #ffa600)" stroke-dasharray="3 3"></line>
          <text x=${l+214} y=${o+27} font-size="10" fill="var(--secondary-text-color)">${this.t("effect_legend_change")}</text>`}
      </svg>`}_renderExplorer(e){let t=this.t,s=this._view||"top";return a`<section class="card" id="sec-entities" tabindex="-1" aria-labelledby="sec-entities-title">
        <div class="fold-head"><h2 class="fold-title" id="sec-entities-title">${t("entities_title")}</h2></div>
        <div class="row" style="margin-bottom:12px">
          <div class="segmented" role="tablist">
            ${["top","groups","all"].map(n=>a`<button role="tab" aria-selected=${n===s?"true":"false"}
                @click=${()=>{this._view=n,this._limit=P}}>${t(`view_${n}`)}</button>`)}
          </div>
          <span class="spacer"></span>
          <span class="muted small">${t("view_total",{n:y(e.rows.length,this.lang),bytes:p(e.total_bytes,this.lang)})}</span>
        </div>
        ${s==="groups"?this._renderGroups(e):s==="all"?this._renderAll(e):this._renderTop(e)}
      </section>`}_renderTop(e){let t=this.t,s=e.rows.filter(h=>h.top||this._draft.has(h.entity_id)),n=s.filter(h=>!h.orphan),i=e.rows.filter(h=>h.orphan),r=i.reduce((h,c)=>h+(c.est_state_bytes??c.est_bytes??0),0),o=n.reduce((h,c)=>Math.max(h,c.est_bytes),1),l=e.total_bytes?1-e.rest_bytes/e.total_bytes:0;return a`
        <p class="muted small" style="margin-top:0">${t("top_hint",{n:s.length,share:A(l,this.lang)})}</p>
        ${i.length?a`<div class="list-row orphan-line">
              <div>${t("top_orphans",{n:y(i.length,this.lang)})}
                <div class="muted small">${t("top_orphans_hint")}</div></div>
              <div class="num"><b>${p(r,this.lang)}</b></div>
              <div class="row">
                <button class="btn" @click=${()=>this._goTo("entities",{view:"all",orphans:!0})}>${t("rec_show_list")}</button>
                <button class="btn danger" ?disabled=${!!this._working}
                  @click=${()=>this._previewAndClean(["orphans"])}>${t("orphan_delete")}</button>
              </div>
            </div>`:d}
        ${this._table(n,o)}
        ${e.rest_count?a`<div class="restline">
              <span>${t("top_rest",{n:y(e.rest_count,this.lang),bytes:p(e.rest_bytes,this.lang),share:A(e.total_bytes?e.rest_bytes/e.total_bytes:0,this.lang)})}</span>
              <button class="btn" @click=${()=>this._view="all"}>${t("top_show_all")}</button>
            </div>`:d}`}_groups(e){let t=new Map;for(let s of e.rows){let n=s.integration||s.domain;t.has(n)||t.set(n,{key:n,rows:[],bytes:0,advice:[],saving:0});let i=t.get(n);i.rows.push(s),i.bytes+=s.est_bytes,s.advice?.action&&(i.advice.push(s.entity_id),i.saving+=s.advice.saving||0)}return[...t.values()].sort((s,n)=>n.bytes-s.bytes)}_renderGroups(e){let t=this.t,s=this._groups(e),n=this._openGroups||new Set,i=e.total_bytes||1;return a`${this._treemap(s,i)}${s.map(r=>{let o=n.has(r.key),l=r.rows.reduce((h,c)=>Math.max(h,c.est_bytes),1);return a`<div class="group">
          <div class="group-head">
            <button class="linklike group-toggle" aria-expanded=${o?"true":"false"} @click=${()=>{let h=new Set(n);o?h.delete(r.key):h.add(r.key),this._openGroups=h}}>
              <span class="chev">${o?"\u25BE":"\u25B8"}</span>
              <span><b>${this._integrationName(r.key)}</b> <span class="muted small">${t("group_count",{n:r.rows.length})}</span></span>
            </button>
            <span class="spacer"></span>
            ${r.advice.length?a`<button class="btn" @click=${()=>this._accept(r.advice)}>${t("group_accept",{n:r.advice.length,bytes:p(r.saving,this.lang)})}</button>`:d}
            <button class="linklike small" @click=${()=>this._drillIntegration(r.key)}>${t("group_list")}</button>
            <span class="num"><b>${p(r.bytes,this.lang)}</b></span>
          </div>
          <div class="bar"><div style="width:${Math.max(r.bytes/i*100,.5)}%;background:var(--sm-c1)"></div></div>
          ${o?this._table(r.rows.slice(0,P),l):d}
        </div>`})}`}_drillIntegration(e){this._goTo("entities",{view:"all",facets:{integration:e||""}})}_treemap(e,t){let s=e.filter(l=>l.bytes>0).slice(0,24);if(s.length<2)return d;let n=600,i=220,r=kt(s.map(l=>({g:l,v:l.bytes})),0,0,n,i),o=(l,h)=>{(l.key==="Enter"||l.key===" ")&&(l.preventDefault(),this._drillIntegration(h.key))};return a`<svg class="treemap" viewBox="0 0 ${n} ${i}" role="group" aria-label=${this.t("treemap_label")}>
        ${r.map((l,h)=>D`<g class="tm" tabindex="0" role="button"
          aria-label=${`${this._integrationName(l.g.key)}: ${p(l.g.bytes,this.lang)} (${A(l.g.bytes/t,this.lang)})`}
          @click=${()=>this._drillIntegration(l.g.key)} @keydown=${c=>o(c,l.g)}>
          <rect x=${l.x+1} y=${l.y+1} width=${Math.max(l.w-2,0)} height=${Math.max(l.h-2,0)} rx="4"
            fill=${V[h%V.length]}><title>${this._integrationName(l.g.key)}: ${p(l.g.bytes,this.lang)} (${A(l.g.bytes/t,this.lang)})</title></rect>
          ${l.w>60&&l.h>28?D`<text x=${l.x+7} y=${l.y+17} class="tm-label" fill=${Ie(V[h%V.length])}>${this._integrationName(l.g.key)}</text>
                <text x=${l.x+7} y=${l.y+31} class="tm-sub" fill=${Ie(V[h%V.length])}>${p(l.g.bytes,this.lang)}</text>`:d}
        </g>`)}
      </svg>
      <p class="muted small" style="margin-top:4px">${this.t("treemap_hint")}</p>`}_filteredRows(e){let t=(this._search||"").trim().toLowerCase(),s=e.filter(n=>{if(this._domain&&n.domain!==this._domain||this._onlyOrphans&&!n.orphan||this._onlyChanged&&!this._draft.has(n.entity_id)&&n.tier==="default"&&!n.excluded||this._onlyAdvice&&!n.advice?.action)return!1;let i=this._facets||{};if(i.integration&&(n.integration||n.domain)!==i.integration||i.kind&&n.advice?.kind!==i.kind||i.device&&(n.device||"")!==i.device||(i.used==="disabled"?!(n.disabled&&n.used==="yes"):i.used&&n.used!==i.used)||i.defined&&n.defined_in!==i.defined)return!1;if(i.age){let r=Date.now()/1e3-Number(i.age)*86400;if(n.newest&&n.newest>=r||!n.newest&&!n.rows)return!1}return t?[n.entity_id,n.name,n.integration,n.area,n.device].some(r=>(r||"").toLowerCase().includes(t)):!0});return this._sort==="rate"?s=[...s].sort((n,i)=>i.rows_24h-n.rows_24h):this._sort==="name"&&(s=[...s].sort((n,i)=>(n.name||"").localeCompare(i.name||"",this.lang))),s}_renderFacets(e,t){return a`<sm-facets .host=${this} .rows=${e.rows} .matches=${t} .facets=${this._facets} .selected=${this._selected} .open=${this._facetsOpen}
        @open-change=${s=>this._facetsOpen=s.detail}
        @facets-change=${s=>{this._facets=s.detail,this._limit=P}}
        @select-matching=${()=>this._selected=new Set([...this._selected,...t.map(s=>s.entity_id)])}></sm-facets>`}_renderAll(e){let t=this.t,s=[...new Set(e.rows.map(o=>o.domain))].sort(),n=this._filteredRows(e.rows),i=n.reduce((o,l)=>Math.max(o,l.est_bytes),1),r=n.slice(0,this._limit);return a`
        <div class="filters">
          <input type="search" placeholder=${t("search")} .value=${this._search}
            @input=${o=>{this._search=o.target.value,this._limit=P}} />
          <select @change=${o=>{this._domain=o.target.value,this._limit=P}} aria-label=${t("all_domains")}>
            <option value="">${t("all_domains")}</option>
            ${s.map(o=>a`<option value=${o} ?selected=${o===this._domain}>${o}</option>`)}
          </select>
          <select @change=${o=>this._sort=o.target.value} aria-label=${t("sort_label")}>
            ${["size","rate","name"].map(o=>a`<option value=${o} ?selected=${o===this._sort}>${t(`sort_${o}`)}</option>`)}
          </select>
          <button class="chip" aria-pressed=${this._onlyAdvice?"true":"false"}
            @click=${()=>this._onlyAdvice=!this._onlyAdvice}>${t("filter_advice")}</button>
          <button class="chip" aria-pressed=${this._onlyChanged?"true":"false"}
            @click=${()=>this._onlyChanged=!this._onlyChanged}>${t("filter_changed")}</button>
          <button class="chip" aria-pressed=${this._onlyOrphans?"true":"false"}
            @click=${()=>this._onlyOrphans=!this._onlyOrphans}>${t("filter_orphans")}</button>
        </div>
        ${e.disabled_used&&(this._facets||{}).used!=="disabled"?a`<div class="banner" style="margin-bottom:8px">
              <div class="txt">⚠ ${t("disabled_used_banner",{n:y(e.disabled_used,this.lang)})}</div>
              <button class="btn" @click=${()=>{this._facets={used:"disabled"},this._facetsOpen=!0,this._limit=P}}>${t("disabled_used_show")}</button>
            </div>`:d}
        ${this._renderFacets(e,n)}
        ${this._selected.size?a`<div class="banner info" style="margin-bottom:8px">
              <div class="txt">${t("selected",{n:this._selected.size})}</div>
              ${this._tierSelect(null,o=>this._setValue(e.rows.filter(l=>this._selected.has(l.entity_id)),o),t("set_for_selection"))}
              <button class="btn" @click=${()=>this._selected=new Set}>${t("clear_selection")}</button>
            </div>`:d}
        ${this._table(r,i,!0)}
        ${n.length>this._limit?a`<div class="row" style="justify-content:center;margin-top:12px">
              <button class="btn" @click=${()=>this._limit+=P}>${t("show_more",{n:Math.min(P,n.length-this._limit)})}</button></div>`:d}`}_table(e,t,s=!1){let n=this.t,i=s&&e.length>0&&e.every(r=>this._selected.has(r.entity_id));return a`<table class="responsive ${s?"":"noselect"}">
        <thead><tr>
          ${s?a`<th style="width:28px"><input type="checkbox" .checked=${i} aria-label=${n("select_all_label")}
                @change=${r=>{let o=new Set(this._selected);e.forEach(l=>r.target.checked?o.add(l.entity_id):o.delete(l.entity_id)),this._selected=o}} /></th>`:d}
          <th>${n("col_entity")}</th>
          <th class="num">${n("col_size")}</th>
          <th class="num">${n("col_rate")}</th>
          <th>${n("col_retention")}</th>
        </tr></thead>
        <tbody>${e.map(r=>this._row(r,t,s))}</tbody>
      </table>`}_row(e,t,s){let n=this.t,i=this._draft.has(e.entity_id),r=[e.entity_id,e.integration,e.area].filter(Boolean).join(" \xB7 "),o=e.advice,l=o?.action&&this._effective(e)!==o.action;return a`<tr class=${i?"changed":""}>
        ${s?a`<td class="c-check"><input type="checkbox" .checked=${this._selected.has(e.entity_id)} aria-label=${e.entity_id}
              @change=${h=>{let c=new Set(this._selected);h.target.checked?c.add(e.entity_id):c.delete(e.entity_id),this._selected=c}} /></td>`:d}
        <td class="c-ent ent">
          <div class="n"><button class="linklike" @click=${()=>this._openDetail(e.entity_id)}>${e.name}</button>
            ${e.orphan?a`<span class="tag bad">${n("orphan")}</span>`:d}
            ${e.disabled?a`<span class="tag ${e.used==="yes"?"warn":""}" title=${e.used==="yes"?n("disabled_used_hint"):""}>${n("tag_disabled")}</span>`:d}
            ${e.excluded_by_yaml?a`<span class="tag">${n("excluded_by_yaml")}</span>`:d}
            ${e.excluded&&!e.recorded?a`<span class="tag ok">${n("tier_excluded")}</span>`:d}
          </div>
          <div class="i">${r}</div>
          <div class="chips">
            ${l?a`<button class="tag ${o.conflict?"warn":"ok"} tagbtn" title=${this._reasonText(o,e)}
                  @click=${()=>this._accept([e.entity_id])}>${o.conflict?"\u26A0 ":""}${n("suggested",{tier:this._tierLabel(o.action)})}</button>`:d}
            ${this._noteChips(o)}
          </div>
        </td>
        <td class="c-size num">${p(e.est_bytes,this.lang)}
          <div class="sizebar" style="width:${Math.max(e.est_bytes/t*100,1)}%"></div></td>
        <td class="c-rate num">${te(e.rows_24h,n,this.lang)}</td>
        <td class="c-tier">${e.orphan?a`<button class="btn danger" ?disabled=${!!this._working}
              @click=${()=>this._previewAndClean(["orphans"],{entity_ids:[e.entity_id]})}>${n("orphan_delete")}</button>`:this._tierSelect(e,h=>this._setValue([e],h))}</td>
      </tr>`}_tierSelect(e,t,s){let n=this.t,i=e?this._effective(e):"";return a`<select aria-label=${n("col_retention")} ?disabled=${e?.excluded_by_yaml} .value=${F(i)}
        @change=${r=>{t(r.target.value),e||(r.target.value="")}}>
        ${s?a`<option value="" selected disabled>${s}</option>`:d}
        ${qt.map(r=>a`<option value=${r} ?selected=${r===i}>${this._tierLabel(r)}</option>`)}
      </select>`}_settingsState(e){return this._settingsDraft||(this._settingsDraft={filters:JSON.parse(JSON.stringify(e.filters||{})),settings:{...e.settings||{}}}),this._settingsDraft}_renderSettings(e){let t=this.t,s=this._overview.data.recorder,n=s.exclusion_orphans||{entities:[],domains:[],entity_globs:[]},i=n.entities.length+n.domains.length+n.entity_globs.length;return a`<div class="card">
        <h2>${t("settings_title")}
          <span class="spacer"></span>
          ${i?a`<span class="tag warn">${t("orphans_badge",{n:i})}</span>`:d}
        </h2>
        <p class="muted small" style="margin-top:0">${t("settings_hint")}</p>
        ${this._settingsBody(s,e,n,i)}
      </div>`}_settingsBody(e,t,s,n){let i=this.t,r=this._settingsState(e),o=e.locked_settings||{},l=e.effective_settings||{},h=()=>this._settingsDraft={...r},c=(g,v,x,$)=>{let S=g in o,L=S?o[g]:r.settings[g]??"";return a`<label class="field">
          <span>${i(`setting_${g}`)}</span>
          <span class="row">
            <input type="number" name=${g} min=${v} max=${x} .value=${String(L)} placeholder=${String(l[g]??"")}
              ?disabled=${S}
              @change=${ie=>{let U=ie.target.value===""?null:Number(ie.target.value);r.settings={...r.settings,[g]:U},h(),g==="purge_keep_days"&&U&&this._loadWhatif([U])}} />
            <span class="muted small">${$}</span>
          </span>
          <span class="muted small">${i(S?"setting_locked":`setting_${g}_hint`)}</span>
        </label>`},u=g=>{let v=g in o,x=v?o[g]:r.settings[g]??l[g];return a`<label class="field toggle">
          <input type="checkbox" .checked=${!!x} ?disabled=${v}
            @change=${$=>{r.settings={...r.settings,[g]:$.target.checked},h()}} />
          <span><span>${i(`setting_${g}`)}</span><br />
            <span class="muted small">${i(v?"setting_locked":`setting_${g}_hint`)}</span></span>
        </label>`},f=[...new Set((t?.rows||[]).map(g=>g.domain))].sort(),b=(t?.events||[]).map(g=>g.event_type),m=(g,v)=>{let x=r.filters[g]||[],$=`sm-${g}`;return a`<div class="field">
          <span>${i(`filter_${g}`)}</span>
          <div class="chips">
            ${x.map(S=>a`<span class="tag">${S}
              <button class="tagx" aria-label=${i("remove")} @click=${()=>{r.filters={...r.filters,[g]:x.filter(L=>L!==S)},h()}}>✕</button></span>`)}
          </div>
          <span class="row">
            <input type="text" list=${$} placeholder=${i(`filter_${g}_placeholder`)}
              @keydown=${S=>{S.key!=="Enter"||!S.target.value.trim()||(r.filters={...r.filters,[g]:[...new Set([...x,S.target.value.trim()])]},S.target.value="",h())}} />
            <datalist id=${$}>${v.map(S=>a`<option value=${S}></option>`)}</datalist>
          </span>
          <span class="muted small">${i(`filter_${g}_hint`)}</span>
        </div>`};return a`
        <p class="muted small" style="margin-top:0">${i("settings_restart_hint")}</p>
        <h4 class="sub">${i("settings_global")}</h4>
        <div class="fields">
          ${c("purge_keep_days",1,3650,i("unit_days"))}
          ${this._renderWhatif(r,o,l)}
          ${c("commit_interval",0,30,i("unit_seconds"))}
          ${u("auto_purge")}
          ${u("auto_repack")}
        </div>
        <h4 class="sub">${i("settings_filters")}</h4>
        <div class="fields">
          ${m("domains",f)}
          ${m("entity_globs",[])}
          ${m("event_types",b)}
        </div>
        ${n?a`<div class="banner" style="margin-top:12px">
              <div class="txt">${i("orphans_text",{n})}
                <div class="muted small">${[...s.entities,...s.domains,...s.entity_globs].slice(0,8).join(", ")}</div></div>
              <button class="btn" @click=${this._removeExclusionOrphans}>${i("orphans_remove")}</button>
            </div>`:d}
        <div class="row" style="margin-top:16px">
          <span class="spacer"></span>
          <button class="btn" @click=${()=>this._settingsDraft=void 0}>${i("discard")}</button>
          <button class="btn primary settings-save" ?disabled=${!!this._working} @click=${()=>this._saveSettings()}>${i("settings_save")}</button>
        </div>`}async _loadWhatif(e=[]){let t=[...new Set([3,5,7,14,30,...e])].sort((s,n)=>s-n);try{let s=await this._ws("retention_whatif",{days:t});this._whatif={...this._whatif||{},...Object.fromEntries(s.results.map(n=>[n.days,n]))}}catch{this._whatif=this._whatif||{}}}_renderWhatif(e,t,s){let n=this.t;if(!this._whatif)return this._whatif={},this._loadWhatif(),d;let i=Number(s.purge_keep_days),r="purge_keep_days"in t?i:Number(e.settings.purge_keep_days??i),o=c=>c.bytes<=0?`\u2212${p(-c.bytes,this.lang)}`:`+${p(c.bytes,this.lang)}`,l=Object.values(this._whatif).filter(c=>c.days!==i&&c.days!==r).sort((c,u)=>c.days-u.days),h=r!==i?this._whatif[r]:null;return a`<div class="field whatif">
        <span>${n("whatif_title")}</span>
        ${h?a`<b>${n(h.bytes<=0?"whatif_less":"whatif_more",{days:r,bytes:p(Math.abs(h.bytes),this.lang)})}</b>`:d}
        <span class="chips">${l.map(c=>a`<button class="tag tagbtn" ?disabled=${"purge_keep_days"in t}
          title=${n("whatif_pick")} @click=${()=>this._pickKeepDays(e,c.days)}>${n("days",{n:c.days})}: ${o(c)}</button>`)}</span>
        <span class="muted small">${n("whatif_hint",{days:i})}</span>
      </div>`}_pickKeepDays(e,t){e.settings={...e.settings,purge_keep_days:t},this._settingsDraft={...e}}async _saveSettings(e=!1){let t=this._settingsDraft;if(!t)return;let s=this.t,n=this._overview.data.recorder.locked_settings||{},i=Object.fromEntries(Object.entries(t.settings).filter(([l,h])=>!(l in n)&&h!==""&&h!==void 0)),r=Number((this._overview.data.recorder.effective_settings||{}).purge_keep_days),o=Number(i.purge_keep_days);if(e!==!0&&o&&r&&o<r){let l=this._whatif?.[o];if(!l)try{l=(await this._ws("retention_whatif",{days:[o]})).results.find(h=>h.days===o)}catch{l=void 0}this._dialog={title:s("confirm_title"),body:a`<p>${s("keep_shorter",{from:r,to:o})}</p>
            ${l&&l.bytes<0?a`<p><b>${s("keep_shorter_bytes",{bytes:p(-l.bytes,this.lang)})}</b></p>`:d}
            <p>${s("keep_shorter_no_undo")}</p>`,confirm:s("settings_save"),danger:!0,action:()=>this._saveSettings(!0)};return}this._working="settings";try{let l=await this._ws("settings",{filters:t.filters,settings:i});this._showToast(l.packages_missing?this.t("packages_banner"):this.t("settings_saved")),this._settingsDraft=void 0,this._whatif=void 0,await Promise.all([this._loadOverview(),this._loadEntities()])}catch(l){this._showToast(this._errorText(l))}finally{this._working=null}}async _removeExclusionOrphans(){try{let e=await this._ws("remove_exclusion_orphans");this._showToast(this.t("orphans_removed",{n:e.removed})),this._settingsDraft=void 0,await Promise.all([this._loadOverview(),this._loadEntities()])}catch(e){this._showToast(this._errorText(e))}}async _leanSetup(e){this._working="lean_template";try{let t=await this._ws("lean_template_setup",{entity_id:e.entity_id,attributes:[...e.attrs],language:this.hass.language});this._tpl=null;let s=t.reloaded?t.restart_required?"tpl_direct_done":"tpl_direct_done_now":"tpl_direct_done_restart";this._showToast(this.t(s,{ids:t.entity_ids.join(", ")})),await this._loadOverview()}catch(t){this._showToast(this._errorText(t))}finally{this._working=null}}async _leanRemove(e){this._working="lean_template";try{await this._ws("lean_template_remove",{entity_id:e}),this._showToast(this.t("tpl_removed")),await this._loadOverview()}catch(t){this._showToast(this._errorText(t))}finally{this._working=null}}_switchText(e){let t=this.t;return e.type==="dashboard"?t("detail_dashboard",{title:e.dashboard,card:e.card,days:e.days}):e.type==="statistics_card"?t("tpl_switch_statistics",{title:e.dashboard}):e.type==="helper"?t("detail_helper",{title:e.title,domain:e.domain}):t("note_energy")}async _copy(e){try{await navigator.clipboard.writeText(e),this._showToast(this.t("tpl_copied"))}catch{this._showToast(this.t("tpl_copy_failed"))}}};var xt={ok:"mdi:check-circle",warning:"mdi:alert",error:"mdi:alert-circle",info:"mdi:information-outline",unknown:"mdi:help-circle-outline"},Jt=["backup_unavailable","backup_no_location","backup_failed","backup_not_verified"],St={error:0,warning:1,info:2,unknown:3,ok:4},Ve=new Set(["error","warning"]),Xt={schedule:["backup_set_schedule","/config/backup/settings"],database_included:["backup_open_settings","/config/backup/settings"],offsite:["backup_add_location","/config/backup/locations"],encryption:["backup_open_locations","/config/backup/locations"],agents:["backup_open_locations","/config/backup/locations"]},At=_=>class extends _{async _loadHealth(e=!1){try{this._health=await this._ws("health",{force:e})}catch(t){this._showToast(this._errorText(t))}}async _attest(e,t){try{this._health=await this._ws("attest",{key:e,done:t})}catch(s){this._showToast(this._errorText(s))}}async _checkIntegrity(){this._working="safety_integrity";try{let e=await this._ws("check_integrity");this._showToast(this.t(`integrity_${e.result}`)),await Promise.all([this._loadOverview(),this._loadHealth(!0)])}catch(e){this._showToast(this._errorText(e))}finally{this._working=null}}async _stopAnalysis(){try{await this._ws("stop_analysis")}catch(e){this._showToast(this._errorText(e))}}_busyText(e){if(!e)return"";let[t,s]=String(e).split(":"),n=this.t(`busy_${t}`),i=n===`busy_${t}`?t:n;return s!==void 0?`${i} ${s} %`:i}_renderAnalysisProgress(e){let t=e.analysis_progress;if(!e.analysis_running||!t)return d;let s=this.t,n=Math.round((t.share||0)*100);return a`<div class="progress-row">
        <div class="progress" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow=${n}>
          <div style="width:${n}%"></div>
        </div>
        <span class="muted small">${s(`phase_${t.phase}`)} · ${n} %</span>
        <button class="btn" @click=${this._stopAnalysis}>${s("stop")}</button>
      </div>`}_repackPlanText(e){let t=this.t;if(!e)return t("repack_desc");let s={need:p(e.need,this.lang),free:p(e.disk_free,this.lang),ram:p(e.options?.memory?.need_ram,this.lang),ram_free:e.ram_free===null||e.ram_free===void 0?"?":p(e.ram_free,this.lang),mem_need:p(e.options?.memory?.need,this.lang),gain:p(e.free_pages_bytes,this.lang),live:p(e.live_bytes,this.lang),missing:p(e.missing_bytes,this.lang),reduce:p(e.reduce_bytes,this.lang)};return e.free_pages_bytes?e.method?t(`repack_plan_${e.method}`,s):t("repack_plan_none",s):t(e.can_convert?"repack_convert_only":"repack_nothing")}_safetyItems(e){if(!e)return d;let t=this.t,s=[],n=e.space,i={need:p(n.need,this.lang),free:p(n.free,this.lang),work:p(n.work,this.lang),backup:p(n.backup,this.lang)},r=n.backup?` ${t(n.backup_source==="previous"?"safety_space_split_previous":"safety_space_split_file",i)}`:"";n.server?s.push(a`<li class=${n.ok?"":"bad"}>${t(n.need?n.ok?"safety_space_ok":"safety_space_low":"safety_space_server_only",i)}${n.need?a` ${t("safety_space_server")}`:d}</li>`):s.push(a`<li class=${n.ok?"":"bad"}>${t(n.ok?"safety_space_ok":"safety_space_low",i)}${r}</li>`),e.integrity!=="unsupported"&&s.push(a`<li>${t(`safety_integrity_${e.integrity}`)}</li>`);let o=e.backup;return s.push(a`<li class=${o.action==="unavailable"?"bad":""}>${t(`safety_backup_${o.action}`,{name:o.name||"",date:o.date?k(o.date,this.lang):"",agents:(o.agents||[]).map(l=>this._agentName(l)).join(", "),undo:p(n.undo||0,this.lang)})}${o.action==="undo"&&o.fallback?t("safety_backup_undo_fallback"):""}</li>`),a`<h4>${t("safety_title")}</h4><ul class="safety">${s}</ul>`}_handleBlocked(e,t){let s=this.t,n=Jt.includes(e.reason);this._dialog={title:s("blocked_title"),body:a`<p>${s(`blocked_${e.reason}`,{detail:e.detail||"",need:p(Number(e.detail)||0,this.lang)})}</p>
          ${e.detail&&e.reason!=="no_space"?a`<p class="muted small"><code>${e.detail}</code></p>`:d}
          ${n?a`<p class="muted small">${s("blocked_without_backup_hint")}</p>`:d}`,confirm:s(n?"continue_without_backup":"ok"),danger:n,action:n?()=>t():()=>{}}}_checkRow(e,t=d){let s=this.t,n={...e.values||{}};for(let i of["bytes","need","free","typical","per_day","before_per_day"])typeof n[i]=="number"&&(n[i]=p(n[i],this.lang));n.at&&(n.at=k(n.at,this.lang)),n.date&&(n.date=k(n.date,this.lang)),Array.isArray(n.agents)&&(n.agents=n.agents.map(i=>this._agentName(i)).join(", ")),typeof n.share=="number"&&(n.share=`${Math.round(n.share*100)} %`),typeof n.count=="number"&&(n.count=y(n.count,this.lang));for(let[i,r]of Object.entries(n))r==null&&(n[i]=s("value_unavailable"));return a`<div class="check ${e.status}">
        <ha-icon icon=${xt[e.status]||xt.unknown}></ha-icon>
        <div class="txt">
          <div>${s(`check_${e.key}`)}</div>
          <div class="muted small">${s(`check_${e.key}_${e.status}`,n)}</div>
          ${e.key==="writers"&&Array.isArray(e.values?.writers)?a`<ul class="group-members writers">${e.values.writers.map(i=>a`<li><span>${this._rowById?.(i.entity_id)?.name||i.entity_id}
                  <span class="muted small">${i.before===null||i.before===void 0?s("writer_new",{now:y(i.per_day,this.lang)}):s("writer_rate",{before:y(i.before,this.lang),now:y(i.per_day,this.lang)})}</span></span>
                  <button class="btn" @click=${()=>this._openDetail?.(i.entity_id)}>${s("writer_handle")}</button></li>`)}</ul>`:d}
        </div>
        ${t}
      </div>`}_sortedChecks(e,t){let s=[...t].sort((o,l)=>(St[o.status]??3)-(St[l.status]??3)),n=s.filter(o=>Ve.has(o.status)),i=s.filter(o=>!Ve.has(o.status));if(!n.length||!i.length)return s.map(o=>this._checkRow(o,this._checkAction(o)));let r=this._okOpen===e;return a`${n.map(o=>this._checkRow(o,this._checkAction(o)))}
        <button class="linklike small checks-more" aria-expanded=${r?"true":"false"}
          @click=${()=>this._okOpen=r?null:e}>
          <span class="chev">${r?"\u25BE":"\u25B8"}</span>${this.t("checks_more",{n:i.length})}</button>
        ${r?i.map(o=>this._checkRow(o,this._checkAction(o))):d}`}_confirmBackupNow(){let e=this.t;this._dialog={title:e("backup_now"),body:a`<p>${e("backup_now_body")}</p>`,confirm:e("backup_now"),action:async()=>{try{await this.hass.callService("backup","create_automatic",{}),this._showToast(e("backup_now_started"))}catch(t){this._showToast(this._errorText(t))}}}}_healthCard(e){let t=this.t,s=this._health?.[e];return s?a`<div class="card">
        <div class="row">
          <h2 style="margin:0">${t(`health_${e}`)}</h2>
          <span class="tag ${s.status==="ok"?"ok":s.status==="error"?"bad":"warn"}">${t(`status_${s.status}`)}</span>
          <span class="spacer"></span>
          ${e==="backups"?a`<button class="btn" @click=${()=>this._navigate("/config/backup/settings")}>${t("backup_settings")}</button>`:d}
          <button class="btn" ?disabled=${!!this._working} @click=${()=>this._loadHealth(!0)}>${t("check_again")}</button>
        </div>
        ${this._sortedChecks(e,s.checks)}
      </div>`:a`<div class="card"><h2>${t(`health_${e}`)}</h2><div class="center"><span class="spinner"></span></div></div>`}_renderDbHealth(){let e=this.t,t=this._health?.database;return t?this._section("health",{title:e("health_database"),badge:a`<span class="tag ${t.status==="ok"?"ok":t.status==="error"?"bad":"warn"}">${e(`status_${t.status}`)}</span>`,actions:a`<button class="btn" ?disabled=${!!this._working} @click=${()=>this._loadHealth(!0)}>${e("check_again")}</button>`,fold:!0,open:t.status!=="ok",state:this._healthNotes().map(s=>`${s.key}=${s.status}`).sort().join(",")},()=>t.checks.map(s=>this._checkRow(s,this._checkAction(s)))):d}async _ackWriters(){try{await this._ws("ack_writers"),this._showToast(this.t("writers_acked")),await this._loadHealth(!0)}catch(e){this._showToast(this._errorText(e))}}_checkAction(e){let t=this.t;if(e.key==="integrity")return a`<button class="btn" ?disabled=${!!this._working} @click=${this._checkIntegrity}>${t("integrity_run")}</button>`;if(e.key==="emergency_kit"||e.key==="restore_test"){let n=e.status==="ok";return a`<button class="btn" @click=${()=>this._attest(e.key,!n)}>${t(n?"attest_undo":`attest_${e.key}`)}</button>`}if(e.key==="writers"&&e.status==="warning")return a`<button class="btn" ?disabled=${!!this._working} @click=${this._ackWriters}>${t("writers_ack")}</button>`;if(e.key==="statistics"&&e.status==="warning")return a`<button class="btn" @click=${()=>this._navigate("/developer-tools/statistics")}>${t("open")}</button>`;if(e.key==="growth"&&e.status==="warning")return a`<button class="btn" @click=${()=>this._showWriters()}>${t("growth_causes")}</button>`;if(!Ve.has(e.status))return d;if(e.key==="newest"||e.key==="last_attempt")return a`<button class="btn" ?disabled=${!!this._working} @click=${()=>this._confirmBackupNow()}>${t("backup_now")}</button>`;let s=Xt[e.key];return s?a`<button class="btn" @click=${()=>this._navigate(s[1])}>${t(s[0])}</button>`:d}};var Et=ze`
  :host {
    display: block;
    height: 100%;
    background: var(--primary-background-color);
    color: var(--primary-text-color);
    font-family: var(--ha-font-family-body, var(--paper-font-body1_-_font-family, Roboto, sans-serif));
    --sm-radius: var(--ha-card-border-radius, 12px);
    --sm-gap: 16px;
    --sm-c1: var(--primary-color, #03a9f4);
    --sm-c2: #7e57c2;
    --sm-c3: #26a69a;
    --sm-c4: #ffa726;
    --sm-c5: #ec407a;
    --sm-c6: #8d6e63;
    --sm-c7: #78909c;
    --sm-free: var(--divider-color, rgba(127, 127, 127, 0.2));
    /* a light box behind buttons: lighter than the divider, so text keeps its contrast */
    --sm-box: color-mix(in srgb, var(--sm-free) 45%, transparent);
    /* the theme's primary colour is often below 4.5:1 as text on cards;
       mixed toward the text colour it passes in light and dark themes */
    --sm-accent-text: color-mix(in srgb, var(--primary-color, #03a9f4) 65%, var(--primary-text-color, #212121));
    /* white text on the fill: 72 % keeps 4.5:1 even for the light default #03a9f4 */
    --sm-accent-fill: color-mix(in srgb, var(--primary-color, #03a9f4) 72%, #000);
  }
  /* the components draw only their content: no box of their own, so an empty
     one adds no gap in a grid and the layout stays as it was without them */
  sm-dialog,
  sm-detail-sheet,
  sm-facets,
  sm-folder-explorer {
    display: contents;
  }
  header {
    position: sticky;
    top: 0;
    z-index: 4;
    background: var(--app-header-background-color, var(--primary-color));
    color: var(--app-header-text-color, var(--text-primary-color, #fff));
    border-bottom: var(--app-header-border-bottom, none);
  }
  .toolbar {
    display: flex;
    align-items: center;
    height: var(--header-height, 56px);
    padding: 0 12px;
    gap: 8px;
  }
  .toolbar .title {
    flex: 1;
    font-size: 20px;
    font-weight: 400;
    margin-left: 4px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .icon-btn {
    background: none;
    border: none;
    color: inherit;
    width: 40px;
    height: 40px;
    border-radius: 50%;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    justify-content: center;
  }
  .icon-btn:hover { background: rgba(127, 127, 127, 0.15); }
  .icon-btn[disabled] { opacity: 0.4; cursor: default; }
  nav.tabs {
    display: flex;
    gap: 4px;
    padding: 0 8px;
    overflow-x: auto;
    scrollbar-width: none;
  }
  nav.tabs button {
    background: none;
    border: none;
    color: inherit;
    opacity: 0.75;
    padding: 12px 16px;
    font: inherit;
    font-size: 14px;
    font-weight: 500;
    letter-spacing: 0.02em;
    border-bottom: 2px solid transparent;
    cursor: pointer;
    white-space: nowrap;
  }
  nav.tabs button[aria-selected="true"] {
    opacity: 1;
    border-bottom-color: currentColor;
  }
  /* more tabs beyond the edge: the row fades out there, so it is clearly scrollable */
  nav.tabs[data-more="right"] { mask-image: linear-gradient(to right, #000 calc(100% - 40px), transparent); }
  nav.tabs[data-more="left"] { mask-image: linear-gradient(to left, #000 calc(100% - 40px), transparent); }
  nav.tabs[data-more="both"] {
    mask-image: linear-gradient(to right, transparent, #000 40px, #000 calc(100% - 40px), transparent);
  }
  @media (max-width: 560px) {
    nav.tabs button { padding: 12px 12px; }
  }
  main {
    max-width: 1400px;
    margin: 0;
    padding: var(--sm-gap);
    padding-bottom: 96px;
    display: grid;
    gap: var(--sm-gap);
  }
  .grid2 {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: var(--sm-gap);
  }
  @media (max-width: 860px) {
    .grid2 { grid-template-columns: 1fr; }
  }
  .card {
    background: var(--card-background-color, var(--ha-card-background, #fff));
    border-radius: var(--sm-radius);
    border: var(--ha-card-border-width, 1px) solid var(--ha-card-border-color, var(--divider-color, #e0e0e0));
    box-shadow: var(--ha-card-box-shadow, none);
    padding: 16px;
    min-width: 0;
  }
  .card h2 {
    margin: 0 0 12px;
    font-size: 16px;
    font-weight: 500;
    display: flex;
    align-items: center;
    gap: 8px;
  }
  .card h2 .spacer { flex: 1; }
  .muted { color: var(--secondary-text-color); }
  .small { font-size: 12px; }
  .hero {
    display: grid;
    grid-template-columns: auto 1fr;
    gap: 20px;
    align-items: center;
  }
  @media (max-width: 560px) {
    .hero { grid-template-columns: 1fr; }
  }
  .hero .big {
    font-size: 40px;
    font-weight: 300;
    line-height: 1.1;
  }
  .stack {
    display: flex;
    height: 14px;
    border-radius: 7px;
    overflow: hidden;
    background: var(--sm-free);
    margin: 8px 0;
  }
  .stack > div { height: 100%; min-width: 2px; }
  .legend {
    display: flex;
    flex-wrap: wrap;
    gap: 6px 14px;
    font-size: 12px;
    color: var(--secondary-text-color);
  }
  .legend span { display: inline-flex; align-items: center; gap: 6px; }
  .dot { width: 10px; height: 10px; border-radius: 50%; display: inline-block; flex: none; }
  .rec {
    display: grid;
    grid-template-columns: 40px 1fr auto;
    gap: 12px;
    align-items: center;
    padding: 12px 0;
    border-top: 1px solid var(--divider-color);
  }
  .rec:first-of-type { border-top: none; }
  .rec .ico {
    width: 40px;
    height: 40px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    background: color-mix(in srgb, var(--sm-c1) 14%, transparent);
    color: var(--sm-c1);
  }
  .rec .t { font-weight: 500; }
  .rec .amount { font-weight: 500; white-space: nowrap; }
  @media (max-width: 560px) {
    .rec { grid-template-columns: 40px 1fr; }
    .rec .act { grid-column: 2; justify-self: start; flex-wrap: nowrap; gap: 6px; }
    .rec .act .btn { padding: 0 12px; }
  }
  .btn {
    font: inherit;
    font-size: 14px;
    font-weight: 500;
    border-radius: 18px;
    padding: 0 16px;
    height: 36px;
    border: 1px solid var(--divider-color);
    background: transparent;
    color: var(--sm-accent-text);
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    white-space: nowrap;
  }
  .btn.primary {
    background: var(--sm-accent-fill);
    border-color: var(--sm-accent-fill);
    color: #fff;
  }
  /* the theme's red alone has 4.3:1 on white; mixed toward the text colour it
     passes 4.5:1 in light and dark themes, and white text on the darker red too */
  .btn.danger { color: color-mix(in srgb, var(--error-color, #db4437) 78%, var(--primary-text-color, #212121)); }
  .btn.primary.danger {
    background: color-mix(in srgb, var(--error-color, #db4437) 82%, #000);
    border-color: color-mix(in srgb, var(--error-color, #db4437) 82%, #000);
    color: #fff;
  }
  .btn[disabled] { opacity: 0.45; cursor: default; }
  .row { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .row .spacer { flex: 1; }
  .kpis {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 12px;
  }
  .kpi .v { font-size: 22px; font-weight: 400; }
  button.kpi {
    font: inherit;
    color: inherit;
    text-align: left;
    background: none;
    border: none;
    border-radius: 8px;
    padding: 4px 6px;
    margin: -4px -6px;
    cursor: pointer;
  }
  button.kpi:hover { background: rgba(127, 127, 127, 0.1); }
  button.kpi:hover .v { color: var(--sm-accent-text); }
  /* jump bar and folding sections of the Database tab */
  .jumpbar {
    display: flex;
    gap: 8px;
    overflow-x: auto;
    padding: 2px 0 4px;
    scrollbar-width: thin;
  }
  .jumpbar .chip { flex: none; display: inline-flex; align-items: center; gap: 6px; }
  .jumpbar .count {
    font-size: 12px;
    padding: 0 6px;
    border-radius: 10px;
    background: var(--sm-free);
    color: var(--primary-text-color);
  }
  .jumpbar .count.warn { background: color-mix(in srgb, var(--warning-color, #ffa600) 30%, transparent); }
  .jumpbar .count.bad { background: color-mix(in srgb, var(--error-color, #db4437) 28%, transparent); }
  /* wide screens: all parts at a glance; phones: one row that fades where more is */
  @media (min-width: 600px) {
    .jumpbar { flex-wrap: wrap; overflow: visible; }
  }
  .jumpbar[data-more="right"] { mask-image: linear-gradient(to right, #000 calc(100% - 40px), transparent); }
  .jumpbar[data-more="left"] { mask-image: linear-gradient(to left, #000 calc(100% - 40px), transparent); }
  .jumpbar[data-more="both"] {
    mask-image: linear-gradient(to right, transparent, #000 40px, #000 calc(100% - 40px), transparent);
  }
  @keyframes landed {
    from { box-shadow: 0 0 0 3px color-mix(in srgb, var(--primary-color) 55%, transparent); }
    to { box-shadow: 0 0 0 3px transparent; }
  }
  section.card.landed { animation: landed 1.6s ease-out; }
  button.kpi .go { margin-left: 6px; color: var(--sm-accent-text); font-weight: 500; }
  section.card { scroll-margin-top: calc(var(--header-height, 56px) + 72px); }
  section.card:focus { outline: none; }
  section.card:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; }
  .fold-head { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; margin-bottom: 8px; }
  .fold-head .spacer { flex: 1; }
  h2.fold-title { margin: 0; }
  .fold-toggle {
    font: inherit;
    color: inherit;
    background: none;
    border: none;
    padding: 4px 0;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    text-align: left;
  }
  .fold-toggle .chev { width: 1em; color: var(--secondary-text-color); }
  .fold-toggle:hover { color: var(--sm-accent-text); }
  section.card > .fold-head:last-child { margin-bottom: 0; }
  /* fingers need bigger targets than a mouse pointer */
  @media (pointer: coarse) {
    .btn, .chip, select, input[type="search"] { min-height: 44px; }
    .chip { border-radius: 22px; }
    .fold-toggle, .group-toggle, .dead-actions .linklike, ul.group-members .linklike, nav.tabs button,
    .segmented button, .window-form input { min-height: 44px; }
    /* links inside text and tables keep their line; their hit area grows invisibly */
    .linklike { position: relative; }
    .linklike::after { content: ""; position: absolute; inset: -14px -6px; }
    input[type="checkbox"] { width: 22px; height: 22px; }
    .check-line { min-height: 44px; align-items: center; }
  }
  .kpi .l { font-size: 12px; color: var(--secondary-text-color); }
  .banner {
    display: flex;
    gap: 12px;
    align-items: center;
    padding: 12px 16px;
    border-radius: var(--sm-radius);
    background: color-mix(in srgb, var(--warning-color, #ffa600) 14%, var(--card-background-color, #fff));
    border: 1px solid color-mix(in srgb, var(--warning-color, #ffa600) 40%, transparent);
  }
  .banner.info {
    background: color-mix(in srgb, var(--info-color, #039be5) 12%, var(--card-background-color, #fff));
    border-color: color-mix(in srgb, var(--info-color, #039be5) 35%, transparent);
  }
  .banner .txt { flex: 1; }
  .filters {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    align-items: center;
    margin-bottom: 8px;
  }
  input[type="search"], select {
    font: inherit;
    font-size: 14px;
    height: 36px;
    padding: 0 10px;
    border-radius: 8px;
    border: 1px solid var(--divider-color);
    background: var(--card-background-color, #fff);
    color: var(--primary-text-color);
  }
  input[type="search"] { flex: 1; min-width: 160px; }
  .chip {
    font: inherit;
    font-size: 13px;
    height: 32px;
    padding: 0 12px;
    border-radius: 16px;
    border: 1px solid var(--divider-color);
    background: transparent;
    color: var(--primary-text-color);
    cursor: pointer;
  }
  .chip[aria-pressed="true"] {
    background: color-mix(in srgb, var(--primary-color) 16%, transparent);
    border-color: var(--primary-color);
    color: var(--sm-accent-text);
  }
  table { width: 100%; border-collapse: collapse; font-size: 14px; }
  th {
    text-align: left;
    font-weight: 500;
    font-size: 12px;
    color: var(--secondary-text-color);
    padding: 8px 6px;
    border-bottom: 1px solid var(--divider-color);
    white-space: nowrap;
  }
  td { padding: 8px 6px; border-bottom: 1px solid var(--divider-color); vertical-align: middle; }
  tr.changed td { background: color-mix(in srgb, var(--primary-color) 7%, transparent); }
  td.num, th.num { text-align: right; white-space: nowrap; font-variant-numeric: tabular-nums; }
  .ent .n { font-weight: 500; overflow-wrap: anywhere; }
  .ent .i { font-size: 12px; color: var(--secondary-text-color); overflow-wrap: anywhere; }
  .sizebar { height: 4px; border-radius: 2px; background: var(--sm-c1); margin: 4px 0 0 auto; opacity: 0.7; }
  .tag {
    display: inline-block;
    font-size: 12px;
    padding: 1px 8px;
    border-radius: 10px;
    background: var(--sm-free);
    color: var(--primary-text-color);
    margin-left: 4px;
    white-space: nowrap;
  }
  .tag.warn { background: color-mix(in srgb, var(--warning-color, #ffa600) 22%, transparent); color: var(--primary-text-color); }
  .tag.ok { background: color-mix(in srgb, var(--success-color, #43a047) 22%, transparent); color: var(--primary-text-color); }
  .tag.live { background: color-mix(in srgb, var(--info-color, #039be5) 18%, transparent); color: var(--primary-text-color); }
  .source-line { margin: 6px 0 16px; }
  section.card.emergency {
    border: 2px solid color-mix(in srgb, var(--error-color, #db4437) 70%, transparent);
  }
  section.card.emergency h2 ha-icon { color: var(--error-color, #db4437); }
  ol.emergency-steps { padding-left: 0; list-style: none; display: grid; gap: 16px; margin: 12px 0; }
  ol.emergency-steps > li { display: grid; gap: 6px; justify-items: start; }
  ol.emergency-steps .t { font-weight: 500; }
  .window-form { display: flex; flex-wrap: wrap; gap: 8px 12px; align-items: end; margin-top: 8px; }
  .window-form label { display: grid; gap: 4px; font-size: 12px; color: var(--secondary-text-color); }
  .window-form input {
    font: inherit;
    font-size: 14px;
    height: 36px;
    padding: 0 8px;
    border-radius: 8px;
    border: 1px solid var(--divider-color);
    background: var(--card-background-color, #fff);
    color: var(--primary-text-color);
  }
  svg.treemap g.tm:focus { outline: none; }
  svg.treemap g.tm:focus-visible rect { stroke: var(--primary-text-color); stroke-width: 3; }
  .tag.bad { background: color-mix(in srgb, var(--error-color, #db4437) 20%, transparent); color: var(--primary-text-color); }
  @media (max-width: 700px) {
    table.responsive thead { display: none; }
    table.responsive tr {
      display: grid;
      grid-template-columns: 28px 1fr auto;
      gap: 4px 8px;
      padding: 10px 0;
      border-bottom: 1px solid var(--divider-color);
    }
    table.responsive td { border: none; padding: 0; }
    table.responsive td.c-check { grid-row: span 3; }
    table.responsive td.c-ent { grid-column: 2 / 4; }
    table.responsive td.c-size { grid-column: 2 / 4; text-align: left; }
    table.responsive .sizebar { margin-left: 0; }
    table.responsive td.c-rate, table.responsive td.c-rows { display: none; }
    table.responsive td.c-tier { grid-column: 2 / 4; }
    table.responsive td.c-tier select { width: 100%; }
    table.responsive.noselect tr { grid-template-columns: 1fr auto; }
    table.responsive.noselect td.c-ent, table.responsive.noselect td.c-tier { grid-column: 1 / 3; }
    table.responsive.noselect td.c-size { grid-column: 1 / 3; }
  }
  .draftbar {
    position: fixed;
    left: 50%;
    transform: translateX(-50%);
    bottom: 16px;
    z-index: 6;
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px 12px 10px 20px;
    border-radius: 28px;
    background: var(--card-background-color, #fff);
    box-shadow: 0 4px 18px rgba(0, 0, 0, 0.25);
    border: 1px solid var(--divider-color);
    max-width: calc(100vw - 32px);
    flex-wrap: wrap;
  }
  .draftbar .txt { font-weight: 500; }
  .toast {
    position: fixed;
    left: 50%;
    transform: translateX(-50%);
    bottom: 84px;
    z-index: 7;
    background: var(--primary-text-color);
    color: var(--card-background-color, #fff);
    padding: 10px 18px;
    border-radius: 8px;
    font-size: 14px;
    max-width: calc(100vw - 48px);
  }
  .scrim {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.45);
    z-index: 10;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 16px;
  }
  .dialog {
    background: var(--card-background-color, #fff);
    color: var(--primary-text-color);
    border-radius: 24px;
    padding: 24px;
    width: min(520px, 100%);
    max-height: 80vh;
    overflow: auto;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
  }
  .dialog h3 { margin: 0 0 12px; font-size: 20px; font-weight: 400; }
  .dialog ul { padding-left: 18px; margin: 8px 0; }
  .dialog li { margin: 4px 0; overflow-wrap: anywhere; }
  .dialog .actions { display: flex; justify-content: flex-end; gap: 8px; margin-top: 20px; }
  .list-row {
    display: grid;
    grid-template-columns: minmax(0, 1fr) auto auto;
    gap: 12px;
    align-items: center;
    padding: 10px 0;
    border-top: 1px solid var(--divider-color);
  }
  .list-row:first-of-type { border-top: none; }
  .bar {
    height: 6px;
    border-radius: 3px;
    background: var(--sm-free);
    overflow: hidden;
    margin-top: 6px;
  }
  .bar > div { height: 100%; }
  .center { text-align: center; padding: 48px 16px; }
  .spinner {
    width: 28px;
    height: 28px;
    border: 3px solid var(--divider-color);
    border-top-color: var(--primary-color);
    border-radius: 50%;
    animation: spin 0.9s linear infinite;
    display: inline-block;
  }
  @keyframes spin { to { transform: rotate(360deg); } }
  ha-icon { --mdc-icon-size: 22px; }

  .linklike {
    background: none;
    border: none;
    padding: 0;
    font: inherit;
    color: inherit;
    text-align: left;
    cursor: pointer;
  }
  .linklike:hover { color: var(--sm-accent-text); text-decoration: underline; }
  .chips { display: flex; flex-wrap: wrap; gap: 4px; margin-top: 4px; }
  .chips .tag { margin-left: 0; }
  .tagbtn { border: none; cursor: pointer; font: inherit; font-size: 12px; }
  .rec.conflict .ico {
    background: color-mix(in srgb, var(--warning-color, #ffa600) 18%, transparent);
    color: var(--warning-color, #ffa600);
  }
  svg.chart.window { cursor: crosshair; touch-action: pan-y; user-select: none; }
  .list-row code { overflow-wrap: anywhere; }
  .facet-bar { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; margin: 4px 0 8px; }
  .facet-bar .spacer { flex: 1; }
  details.inspector > summary { cursor: pointer; list-style: revert; }
  details.inspector > summary h4 { display: inline; }
  .table-scroll { overflow-x: auto; }
  .window-bar { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; margin-top: 8px; }
  .window-bar .spacer { flex: 1; }
  .raw-list { display: flex; flex-direction: column; gap: 4px; margin: 8px 0; }
  .raw-row { display: grid; grid-template-columns: auto 1fr; gap: 2px 12px; padding: 4px 0; border-bottom: 1px solid var(--divider-color); }
  .raw-row details { grid-column: 1 / -1; }
  .raw-row pre { max-height: 240px; overflow: auto; font-size: 12px; background: var(--secondary-background-color); padding: 8px; border-radius: 6px; margin: 4px 0; }
  .raw-table { width: 100%; border-collapse: collapse; font-size: 13px; margin: 8px 0; }
  .raw-table th, .raw-table td { padding: 3px 6px; border-bottom: 1px solid var(--divider-color); text-align: left; }
  .raw-table .num { text-align: right; font-variant-numeric: tabular-nums; }
  .facets { margin-top: -4px; }
  .facets select { max-width: 180px; }
  svg.treemap { width: 100%; height: auto; display: block; margin-bottom: 4px; }
  svg.treemap .tm { cursor: pointer; }
  svg.treemap .tm:hover rect { opacity: 0.85; }
  svg.treemap .tm-label { font-size: 12px; font-weight: 600; pointer-events: none; }
  svg.treemap .tm-sub { font-size: 12px; pointer-events: none; }
  ul.changes { max-height: 220px; overflow: auto; margin: 4px 0 8px; padding-left: 18px; font-size: 14px; }
  .segmented {
    display: inline-flex;
    border: 1px solid var(--divider-color);
    border-radius: 18px;
    overflow: hidden;
  }
  .segmented button {
    font: inherit;
    font-size: 13px;
    background: transparent;
    color: var(--primary-text-color);
    border: none;
    padding: 0 14px;
    height: 32px;
    cursor: pointer;
  }
  .segmented button + button { border-left: 1px solid var(--divider-color); }
  .segmented button[aria-selected="true"] {
    background: color-mix(in srgb, var(--primary-color) 16%, transparent);
    color: var(--sm-accent-text);
    font-weight: 500;
  }
  .restline {
    display: flex;
    align-items: center;
    gap: 12px;
    flex-wrap: wrap;
    padding: 12px;
    margin-top: 8px;
    border-radius: 8px;
    background: var(--sm-box);
    font-size: 13px;
    color: var(--secondary-text-color);
  }
  .restline span { flex: 1; }
  .group { padding: 10px 0; border-top: 1px solid var(--divider-color); }
  .group:first-of-type { border-top: none; }
  .group-head { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
  .group-toggle { display: inline-flex; gap: 6px; align-items: baseline; }
  .chev { width: 12px; display: inline-block; color: var(--secondary-text-color); }
  .chart { width: 100%; height: auto; display: block; }
  .sheet-scrim { justify-content: flex-end; align-items: stretch; padding: 0; }
  .sheet {
    background: var(--card-background-color, #fff);
    color: var(--primary-text-color);
    width: min(480px, 100%);
    height: 100%;
    overflow: auto;
    padding: 20px 24px 32px;
    box-shadow: -8px 0 32px rgba(0, 0, 0, 0.25);
    box-sizing: border-box;
  }
  @media (max-width: 600px) {
    .sheet-scrim { align-items: flex-end; }
    .sheet { height: 88vh; border-radius: 20px 20px 0 0; padding: 16px 16px 32px; }
  }
  .sheet-head { display: flex; align-items: flex-start; gap: 12px; margin-bottom: 16px; }
  .sheet-head > div { flex: 1; min-width: 0; overflow-wrap: anywhere; }
  .sheet-head h3 { margin: 0; font-size: 20px; font-weight: 400; }
  .sheet h4 { margin: 18px 0 8px; font-size: 13px; font-weight: 500; color: var(--secondary-text-color); text-transform: uppercase; letter-spacing: 0.04em; }
  .sheet h4 .tag { text-transform: none; letter-spacing: normal; font-weight: 400; vertical-align: 1px; }
  .spark { display: flex; align-items: flex-end; gap: 3px; height: 64px; }
  .spark > div { flex: 1; background: var(--sm-c1); opacity: 0.55; border-radius: 2px 2px 0 0; min-height: 0; }
  .spark > div.today { opacity: 1; }
  .spark.hours { height: 48px; gap: 2px; }
  .hours-axis { display: flex; justify-content: space-between; margin-top: 2px; }
  .attr { display: flex; align-items: center; gap: 8px; padding: 4px 0; border-bottom: 1px solid var(--divider-color); }
  .usage { padding-left: 18px; margin: 4px 0; }
  .usage li { margin: 4px 0; }
  table.noselect td.c-ent { padding-left: 0; }
  .sheet select { width: 100%; }
  .attr .spacer { flex: 1; }
  .obsolete { margin-top: 12px; padding: 8px 12px; border-radius: 8px; background: var(--sm-box); }
  h4.sub { margin: 16px 0 8px; font-size: 13px; font-weight: 500; color: var(--secondary-text-color); text-transform: uppercase; letter-spacing: 0.04em; }
  .fields { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; }
  .field { display: flex; flex-direction: column; gap: 4px; font-size: 14px; }
  .field.toggle { flex-direction: row; align-items: flex-start; gap: 10px; }
  .field input[type="number"], .field input[type="text"] {
    font: inherit; font-size: 14px; height: 36px; padding: 0 10px; border-radius: 8px;
    border: 1px solid var(--divider-color); background: var(--card-background-color, #fff);
    color: var(--primary-text-color); width: 100%; box-sizing: border-box;
  }
  .field input[type="number"] { width: 110px; }
  .field input[type="checkbox"] { width: 18px; height: 18px; margin-top: 2px; }
  .field input:disabled { opacity: 0.55; }
  .group-head .spacer { flex: 1; }
  .tagx { border: none; background: none; cursor: pointer; padding: 0 0 0 4px; font-size: 10px; color: inherit; }
  .check { display: flex; align-items: center; gap: 12px; padding: 10px 0; border-bottom: 1px solid var(--divider-color); }
  .check:last-child { border-bottom: none; }
  .check .txt { flex: 1; min-width: 0; }
  .check ha-icon { flex: none; --mdc-icon-size: 22px; }
  .check.ok ha-icon { color: var(--success-color, #43a047); }
  .check.warning ha-icon { color: var(--warning-color, #ffa600); }
  .check.error ha-icon { color: var(--error-color, #db4437); }
  .check.info ha-icon, .check.unknown ha-icon { color: var(--secondary-text-color); }
  .check .btn { flex: none; }
  /* on a phone the action goes under the text, which keeps its width */
  @media (max-width: 600px) {
    .check { flex-wrap: wrap; }
    .check .txt { flex-basis: calc(100% - 34px); }
    .check > .btn { margin-left: 34px; }
  }
  ul.writers li { display: flex; flex-wrap: wrap; gap: 4px 12px; align-items: center; justify-content: space-between; }
  .progress-row { display: flex; align-items: center; gap: 12px; margin-top: 12px; flex-wrap: wrap; }
  .progress { flex: 1; min-width: 120px; height: 6px; border-radius: 3px; background: var(--divider-color); overflow: hidden; }
  .progress > div { height: 100%; background: var(--primary-color); transition: width 0.4s ease; }
  ul.safety { margin: 4px 0 8px; padding-left: 20px; }
  ul.safety li.bad { color: var(--error-color, #db4437); }
  .check-line { display: flex; gap: 10px; align-items: flex-start; margin-top: 12px; cursor: pointer; }
  .check-line input { width: 18px; height: 18px; margin-top: 2px; }
  .btn:disabled { opacity: 0.5; cursor: default; }
  .hint { color: var(--secondary-text-color); margin-top: 2px; }
  .hint::before { content: "💡 "; }
  .field.whatif { grid-column: 1 / -1; }
  h2.wrap { flex-wrap: wrap; row-gap: 2px; }
  @media (max-width: 600px) {
    h2.wrap .spacer { flex-basis: 100%; height: 0; }
  }
  .field.whatif .chips { margin-top: 4px; }
  .kind-auto { display: flex; gap: 6px; align-items: center; margin-top: 4px; }
  @media (max-width: 600px) {
    .list-row.kind-row { grid-template-columns: 1fr; gap: 6px; }
    .list-row.kind-row > div:nth-child(2) { display: none; }
    .list-row.kind-row select { width: 100%; }
  }
  .dead-actions { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin: 8px 0; }
  ul.dead-list { list-style: none; margin: 0; padding: 0; max-height: 360px; overflow: auto; }
  ul.dead-list .check-line { margin-top: 8px; }
  .tpl-attrs { margin: 4px 0 10px; }
  .tpl-attrs .check-line { margin-top: 6px; }
  .include-notes { padding-left: 18px; margin: 4px 0 8px; }
  .include-row { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr) 7.5em; gap: 8px; align-items: baseline; padding: 4px 0; border-bottom: 1px solid var(--divider-color, #e0e0e0); }
  .include-row .linklike { text-align: left; overflow-wrap: anywhere; }
  .include-row code { overflow-wrap: anywhere; }
  .include-row .num { text-align: right; }
  @media (max-width: 600px) { .include-row { grid-template-columns: minmax(0, 1fr) 7.5em; } .include-row code { grid-column: 1 / -1; grid-row: 2; } }
  .include-notes li { margin: 3px 0; }
  .include-yaml pre { max-height: 240px; overflow: auto; background: var(--secondary-background-color, #f5f5f5); padding: 8px; border-radius: 6px; font-size: 12px; }
  .tpl-direct { margin-top: 12px; padding-top: 10px; border-top: 1px solid var(--divider-color, #e0e0e0); }
  .tpl-out pre {
    background: var(--secondary-background-color, #f5f5f5); padding: 10px; border-radius: 8px;
    overflow: auto; font-size: 12px; line-height: 1.4; max-height: 320px; white-space: pre;
  }
  .tpl-steps { padding-left: 20px; }
  .tpl-steps li { margin: 4px 0; }
  .warn-text { color: var(--warning-color, #c77700); }
  .explorer-roots { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 8px; }
  .crumbs { margin: 8px 0 2px; overflow-wrap: anywhere; }
  .explorer { display: flex; gap: 16px; align-items: flex-start; flex-wrap: wrap; }
  .explorer-list { flex: 1; min-width: 240px; }
  .explorer-row { display: grid; grid-template-columns: 10px minmax(0, 1fr) 30% 80px; gap: 8px; align-items: center; padding: 3px 0; }
  .explorer-row .linklike { text-align: left; overflow-wrap: anywhere; }
  .explorer-row .bar { height: 6px; background: var(--divider-color, #e0e0e0); border-radius: 3px; overflow: hidden; }
  .explorer-row .bar span { display: block; height: 100%; background: var(--primary-color, #03a9f4); }
  .dot { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }
  .scan-progress { gap: 12px; flex-wrap: wrap; margin: 8px 0; }
  .addon-row { display: grid; grid-template-columns: minmax(0, 1fr) 30% 80px; gap: 2px 8px; align-items: center; padding: 6px 0; border-bottom: 1px solid var(--divider-color, #e0e0e0); }
  .addon-row:last-child { border-bottom: 0; }
  .addon-row .addon-name { overflow-wrap: anywhere; }
  .addon-row .bar { height: 6px; background: var(--divider-color, #e0e0e0); border-radius: 3px; overflow: hidden; }
  .addon-row .bar span { display: block; height: 100%; background: var(--sm-c2, var(--primary-color, #03a9f4)); }
  .addon-row .num { text-align: right; }
  .addon-row .addon-split { grid-column: 1 / -1; }
  svg.donut circle { transition: opacity 0.2s; }
  svg.donut circle:hover { opacity: 0.8; }
  .donut-total { font-size: 14px; fill: var(--primary-text-color); }
  label.typed { display: block; margin: 12px 0 4px; }
  label.typed input { display: block; margin-top: 6px; padding: 8px; font-size: 16px; width: 8em;
    border: 1px solid var(--divider-color, #ccc); border-radius: 6px; background: var(--card-background-color); color: var(--primary-text-color); }
  ul.group-members { margin: 6px 0 0; padding-left: 18px; max-height: 220px; overflow: auto; font-size: 13px; }
`;var T=class extends N{createRenderRoot(){return this}get t(){return this.host.t}get lang(){return this.host.lang}};E(T,"properties",{host:{attribute:!1}});var ye=class extends T{willUpdate(e){e.has("dialog")&&(this._typed="")}_close(){this.dispatchEvent(new CustomEvent("close"))}render(){let e=this.dialog;if(!e)return d;let t=this.t;return a`<div class="scrim" @click=${s=>s.target===s.currentTarget&&this._close()}>
      <div class="dialog" role="dialog" aria-modal="true" aria-labelledby="dialog-title">
        <h3 id="dialog-title">${e.title}</h3>
        ${typeof e.body=="function"?e.body():e.body}
        ${e.typed?a`<label class="typed">${t("typed_confirm",{n:e.typed})}
              <input type="text" inputmode="numeric" .value=${this._typed||""}
                @input=${s=>this._typed=s.target.value.trim()} /></label>`:d}
        <div class="actions">
          <button class="btn" @click=${()=>this._close()}>${t("cancel")}</button>
          <button class=${e.danger?"btn primary danger":"btn primary"}
            ?disabled=${!!e.disabled||e.typed&&this._typed!==String(e.typed)}
            @click=${()=>{this._close(),e.action()}}>${e.confirm}</button>
        </div>
      </div>
    </div>`}};E(ye,"properties",{dialog:{attribute:!1},_typed:{state:!0}});customElements.get("sm-dialog")||customElements.define("sm-dialog",ye);var we=class extends T{render(){let e=this.detail;if(!e)return d;let t=this.t,s=()=>this.dispatchEvent(new CustomEvent("close")),n=this.row,i=e.loading?a`<div class="center"><span class="spinner"></span></div>`:this._detailBody(e,n);return a`<div class="scrim sheet-scrim" @click=${r=>r.target===r.currentTarget&&s()}>
      <aside class="sheet" role="dialog" aria-modal="true" aria-label=${n?.name||e.entity_id}>
        <div class="sheet-head">
          <div>
            <h3>${n?.name||e.entity_id}</h3>
            <div class="muted small">${e.entity_id}</div>
          </div>
          <button class="icon-btn" aria-label=${t("cancel")} @click=${s}>✕</button>
        </div>
        ${i}
      </aside>
    </div>`}_inactiveName(e){return be(this.t,this.hass,e)}_renderHours(e){let t=this.t,s=e.hourly||[];if(!s.reduce((h,c)=>h+c,0))return d;let i=Math.max(...s,1),r=h=>`${String(h).padStart(2,"0")}:00`,o=e.busiest_hour,l=o!=null?t("detail_busiest",{from:r(o),to:r((o+1)%24),share:A(e.busiest_share,this.lang)}):t(e.busiest_none==="few_rows"?"detail_busiest_few":"detail_busiest_none");return a`<h4>${t("detail_hours",{n:e.days})} <span class="tag live" title=${t("detail_live_hint")}>${t("detail_live")}</span></h4>
      <div class="spark hours" role="img" aria-label=${`${t("detail_hours",{n:e.days})}. ${l}`}>
        ${s.map((h,c)=>a`<div title=${`${r(c)}: ${y(h,this.lang)}`}
          style="height:${Math.max(h/i*100,h?3:0)}%" class=${c===o?"today":""}></div>`)}
      </div>
      <div class="hours-axis muted small" aria-hidden="true"><span>00</span><span>06</span><span>12</span><span>18</span><span>24</span></div>
      <p class="small" style="margin-top:4px">${l}</p>`}_detailBody(e,t){let s=this.t,n=e.info||{},i=e.advice,r=e.usage||{},o=Math.max(...e.daily,1),l=this.value,h=(r.automations||[]).map(u=>this.hass.states[u]?.attributes?.friendly_name||u),c=(r.scripts||[]).map(u=>this.hass.states[u]?.attributes?.friendly_name||u);return a`
      <div class="kpis">
        <div class="kpi"><div class="v">${p(n.est_bytes,this.lang)}</div><div class="l">${s("col_size")}</div></div>
        <div class="kpi"><div class="v">${y(n.rows,this.lang)}</div><div class="l">${s("col_rows")}</div></div>
        <div class="kpi"><div class="v">${te(n.rows_24h,s,this.lang)}</div><div class="l">${s("detail_rate")}</div></div>
      </div>
      <p class="muted small source-line">${e.analysis_at?s("detail_from_analysis",{when:me(e.analysis_at,s,this.lang)}):s("detail_no_analysis")} ${s("detail_live_hint")}</p>

      <h4>${s("detail_daily",{n:e.days})} <span class="tag live" title=${s("detail_live_hint")}>${s("detail_live")}</span></h4>
      <div class="spark" role="img" aria-label=${s("detail_daily",{n:e.days})}>
        ${e.daily.map((u,f)=>a`<div title=${`${y(u,this.lang)}`} style="height:${Math.max(u/o*100,u?3:0)}%"
          class=${f===e.daily.length-1?"today":""}></div>`)}
      </div>
      ${this._renderHours(e)}

      ${e.sample_rows?a`<p class="small">${s("detail_attr_only",{n:y(e.sample_attr_only,this.lang),total:y(e.sample_rows,this.lang)})}</p>`:d}
      ${(e.drivers||[]).length?a`<h4>${s("detail_drivers")} <span class="tag live" title=${s("detail_live_hint")}>${s("detail_live")}</span></h4>
            ${e.drivers.map(u=>a`<div class="attr"><code>${u.name}</code>
                ${u.driver?a`<span class="tag warn">${s("detail_driver")}</span>`:d}
                <span class="spacer"></span>
                <span class="muted small">${s("detail_driver_values",{share:A(u.share,this.lang),rate:A(u.change_rate,this.lang),bytes:p(u.bytes,this.lang)})}</span></div>`)}
            <p class="muted small">${s("detail_drivers_hint")}</p>`:d}
      ${e.attributes.length?a`<h4>${s("detail_attributes",{n:y(e.attribute_variants,this.lang)})} <span class="tag live" title=${s("detail_live_hint")}>${s("detail_live")}</span></h4>
            ${e.attributes.map(u=>a`<div class="attr"><code>${u.name}</code><span class="spacer"></span><span class="muted small">${p(u.bytes,this.lang)}</span></div>`)}
            <p class="muted small">${s("detail_attributes_hint")}</p>`:d}

      <h4>${s("detail_usage")}</h4>
      <ul class="usage">
        ${h.length?a`<li>${s("detail_automations")}: ${h.join(", ")}</li>`:d}
        ${c.length?a`<li>${s("detail_scripts")}: ${c.join(", ")}</li>`:d}
        ${(r.helpers||[]).map(u=>a`<li>${s("detail_helper",{title:u.title,domain:u.domain})}
          ${["statistics","history_stats","filter"].includes(u.domain)?a`<span class="tag ok">${s("protected_history_reader")}</span>`:d}</li>`)}
        ${(r.dashboards||[]).map(u=>a`<li>${s("detail_dashboard",{title:u.dashboard,card:u.card,days:u.days})}</li>`)}
        ${r.energy?a`<li>${s("note_energy")}</li>`:d}
        ${(r.statistics_cards||[]).length?a`<li>${s("detail_statistics_cards",{titles:r.statistics_cards.join(", ")})}</li>`:d}
        ${(r.yaml||[]).length?a`<li>${s("detail_yaml")}: ${r.yaml.map(u=>`${u.file}:${u.line}`).join(", ")}</li>`:d}
        ${this.host._otherCards(r).length?a`<li>${s("detail_dashboard_cards",{titles:this.host._otherCards(r).join(", ")})}</li>`:d}
        ${(r.dynamic||[]).length?a`<li class="muted">${s("detail_dynamic",{files:r.dynamic.join(", ")})}</li>`:d}
        ${(r.inactive||[]).length?a`<li class="muted">${s("detail_inactive",{names:r.inactive.map(u=>this._inactiveName(u)).join(", ")})}</li>`:d}
        ${!h.length&&!c.length&&!(r.helpers||[]).length&&!(r.dashboards||[]).length&&!r.energy&&!(r.statistics_cards||[]).length&&!(r.yaml||[]).length&&!(r.dashboard_cards||[]).length?a`<li class="muted">${s("detail_unused")}</li>`:d}
      </ul>
      <p class="muted small">${s("detail_usage_limits")}</p>

      ${i?.action?a`<div class="banner ${i.conflict?"":"info"}" style="margin:12px 0">
            <div class="txt"><b>${s("suggested",{tier:this.host._tierLabel(i.action)})}</b><br />${this.host._reasonText(i,t)}
              ${i.saving?a`<br /><span class="muted small">${s("detail_saving",{bytes:p(i.saving,this.lang)})}</span>`:d}</div>
            <button class="btn primary" @click=${()=>this.host._accept([e.entity_id])}>${s("inbox_accept")}</button>
          </div>`:d}

      ${this._renderTemplate(e,i)}

      <h4>${s("col_retention")}</h4>
      ${t?this.host._tierSelect(t,u=>this.host._setValue([t],u)):d}
      <p class="small">${s(`impact_${l}`,{days:se[l]??e.keep_days})}</p>
      ${this._renderInspector(e.entity_id)}
    `}async _loadRaw(e,t,s=!1){let n=this.raw?.entity_id===e&&this.raw.kind===t?this.raw:null;this.host._raw={entity_id:e,kind:t,rows:s&&n?n.rows:[],next:null,loading:!0};try{let i=await this.host._ws("raw_rows",{entity_id:e,kind:t,...s&&n?.next?{before:n.next}:{},limit:50});this.host._raw={entity_id:e,kind:t,rows:[...s&&n?n.rows:[],...i.rows],next:i.next,loading:!1}}catch(i){this.host._raw=void 0,this.host._showToast(this.host._errorText(i))}}_renderInspector(e){let t=this.t,s=this.raw?.entity_id===e?this.raw:null,i=(this.host._rowById(e)?.stat_rows||0)>0?["states","statistics","statistics_short_term"]:["states"],r=o=>o==null?"\u2013":typeof o=="number"?y(Math.round(o*1e3)/1e3,this.lang):o;return a`<details class="inspector" @toggle=${o=>{o.target.open&&!s&&this._loadRaw(e,"states")}}>
      <summary><h4>${t("raw_title")}</h4></summary>
      <p class="muted small" style="margin-top:0">${t("raw_hint")}</p>
      ${i.length>1?a`<div class="segmented" role="tablist">${i.map(o=>a`<button role="tab" aria-selected=${s?.kind===o?"true":"false"}
              @click=${()=>this._loadRaw(e,o)}>${t(`raw_${o}`)}</button>`)}</div>`:d}
      ${s?a`${s.rows.length===0&&!s.loading?a`<p class="muted small">${t("raw_empty")}</p>`:d}
            ${s.kind==="states"?a`<div class="raw-list">${s.rows.map(o=>a`<div class="raw-row">
                    <span class="muted small">${k(o.ts,this.lang,!0)}</span>
                    <b>${o.state??"\u2013"}</b>
                    ${o.attributes?a`<details><summary class="small muted">${t("raw_attributes",{bytes:p(o.attributes.length,this.lang)})}</summary><pre>${this._prettyJson(o.attributes)}</pre></details>`:d}
                  </div>`)}</div>`:a`<div class="table-scroll"><table class="raw-table"><thead><tr><th>${t("raw_start")}</th><th class="num">mean</th><th class="num">min</th><th class="num">max</th><th class="num">state</th><th class="num">sum</th></tr></thead>
                  <tbody>${s.rows.map(o=>a`<tr><td>${k(o.ts,this.lang)}</td><td class="num">${r(o.mean)}</td><td class="num">${r(o.min)}</td><td class="num">${r(o.max)}</td><td class="num">${r(o.state)}</td><td class="num">${r(o.sum)}</td></tr>`)}</tbody></table></div>`}
            ${s.loading?a`<div class="center"><span class="spinner"></span></div>`:d}
            ${s.next&&!s.loading?a`<button class="btn" @click=${()=>this._loadRaw(e,s.kind,!0)}>${t("raw_more")}</button>`:d}`:d}
    </details>`}_prettyJson(e){try{return JSON.stringify(JSON.parse(e),null,2)}catch{return e}}_templateFits(e,t){return["attributes","attribute_updates"].includes(t?.reason)||(e.drivers||[]).some(s=>s.driver)?!0:e.sample_rows>=20&&e.sample_attr_only/e.sample_rows>=.5}_renderTemplate(e,t){let s=this.t,n=this.setUp;if(n)return this._renderLeanSetUp(e.entity_id,n);if(!this._templateFits(e,t))return d;let i=this.hass.states[e.entity_id];if(!i)return d;let r=this.tpl?.entity_id===e.entity_id?this.tpl:{entity_id:e.entity_id,attrs:new Set},o=Object.keys(i.attributes).filter(c=>!["friendly_name","unit_of_measurement","device_class","state_class","icon","entity_picture","attribution","supported_features"].includes(c)),l=(c,u)=>{let f=new Set(r.attrs);u?f.add(c):f.delete(c),this.host._tpl={...r,attrs:f,result:void 0}},h=r.result;return a`<h4>${s("tpl_title")}</h4>
      <p class="small" style="margin-top:0">${s("tpl_hint")}</p>
      ${o.length?a`<details class="tpl-attrs"><summary class="small">${s("tpl_attrs",{n:r.attrs.size})}</summary>
            ${o.slice(0,40).map(c=>a`<label class="check-line small"><input type="checkbox"
              .checked=${F(r.attrs.has(c))} ?disabled=${!r.attrs.has(c)&&r.attrs.size>=10}
              @change=${u=>l(c,u.target.checked)} /><code>${c}</code></label>`)}
          </details>`:d}
      <button class="btn" ?disabled=${r.loading} @click=${()=>this._buildTemplate(r)}>${s("tpl_build")}</button>
      ${h?a`<div class="tpl-out">
            <pre>${h.yaml}</pre>
            <button class="btn" @click=${()=>this.host._copy(h.yaml)}>${s("tpl_copy")}</button>
            <ol class="small tpl-steps">
              <li>${s(h.packages?"tpl_step_add_packages":"tpl_step_add")}</li>
              <li>${s("tpl_step_reload")}</li>
              <li>${s("tpl_step_new",{ids:h.entity_ids.join(", ")})}</li>
              ${h.switch.length?a`<li>${s("tpl_step_switch")}<ul>${h.switch.map(c=>a`<li>${this.host._switchText(c)}</li>`)}</ul></li>`:d}
              <li>${s("tpl_step_drop")}</li>
            </ol>
            ${h.taken.length?a`<p class="small warn-text">${s("tpl_taken",{ids:h.taken.join(", ")})}</p>`:d}
            ${h.packages?a`<div class="tpl-direct">
                  <p class="small">${s("tpl_direct_hint")}</p>
                  <button class="btn primary" ?disabled=${!!this.busy} @click=${()=>this._confirmLeanSetup(r,h)}>${s("tpl_direct")}</button>
                </div>`:a`<p class="small muted">${s("tpl_direct_no_packages")}</p>`}
          </div>`:d}`}_renderLeanSetUp(e,t){let s=this.t;return a`<h4>${s("tpl_title")}</h4>
      <div class="tpl-out">
        <p class="small" style="margin-top:0">${s("tpl_set_up",{date:k(t.created,this.lang),ids:t.entity_ids.join(", ")})}</p>
        <p class="small muted">${s("tpl_set_up_hint")}</p>
        <button class="btn" ?disabled=${!!this.busy} @click=${()=>this._confirmLeanRemove(e,t)}>${s("tpl_remove")}</button>
      </div>`}_confirmLeanSetup(e,t){let s=this.t;this.host._dialog={title:s("tpl_direct"),body:a`<p>${s("tpl_direct_confirm")}</p>
        <ul>
          <li>${s("tpl_direct_new",{ids:t.entity_ids.join(", ")})}</li>
          <li>${s("tpl_direct_original",{id:e.entity_id})}</li>
          <li>${s("tpl_direct_keep")}</li>
          ${t.switch.length?a`<li>${s("tpl_step_switch")}<ul>${t.switch.map(n=>a`<li>${this.host._switchText(n)}</li>`)}</ul></li>`:d}
        </ul>
        <details><summary class="small">${s("tpl_direct_yaml")}</summary><pre class="small">${t.yaml}</pre></details>`,confirm:s("tpl_direct"),action:()=>this.host._leanSetup(e)}}_confirmLeanRemove(e,t){let s=this.t;this.host._dialog={title:s("tpl_remove"),body:a`<p>${s(t.excluded_by_us?"tpl_remove_confirm":"tpl_remove_confirm_kept",{ids:t.entity_ids.join(", "),id:e})}</p>`,confirm:s("tpl_remove"),danger:!0,action:()=>this.host._leanRemove(e)}}async _buildTemplate(e){this.host._tpl={...e,loading:!0};try{let t=await this.host._ws("attribute_template",{entity_id:e.entity_id,attributes:[...e.attrs],language:this.hass.language});this.host._tpl={...e,loading:!1,result:t}}catch(t){this.host._tpl={...e,loading:!1},this.host._showToast(this.host._errorText(t))}}};E(we,"properties",{detail:{attribute:!1},row:{attribute:!1},value:{attribute:!1},busy:{attribute:!1},setUp:{attribute:!1},hass:{attribute:!1},raw:{attribute:!1},tpl:{attribute:!1}});customElements.define("sm-detail-sheet",we);var ke=class extends T{_set(e){this.dispatchEvent(new CustomEvent("facets-change",{detail:e}))}render(){let e=this.t,t=this.rows||[],s=this.matches||[],n=this.selected||new Set,i=this.facets||{},r=(m,g)=>this._set({...i,[m]:g}),o=m=>m.integration||m.domain,l=[...new Set(t.map(o))].sort(),h=[...new Set(t.filter(m=>!i.integration||o(m)===i.integration).map(m=>m.device).filter(Boolean))].sort((m,g)=>m.localeCompare(g,this.lang)),c=[...new Set(t.map(m=>m.advice?.kind).filter(Boolean))].sort(),u=Object.values(i).filter(Boolean).length,f=this.open||u>0,b=(m,g,v)=>a`<select aria-label=${g} @change=${x=>r(m,x.target.value)}>
        <option value="" ?selected=${!i[m]}>${g}</option>
        ${v.map(([x,$])=>a`<option value=${x} ?selected=${i[m]===x}>${$}</option>`)}
      </select>`;return a`
      ${f?a`<div class="filters facets">
            ${b("integration",e("facet_integration"),l.map(m=>[m,this.host._integrationName(m)]))}
            ${b("device",e("facet_device"),h.map(m=>[m,m]))}
            ${b("used",e("facet_used"),["yes","no","dynamic","disabled"].map(m=>[m,e(`facet_used_${m}`)]))}
            ${b("defined",e("facet_defined"),["ui","yaml","yaml_no_id","gone"].map(m=>[m,e(`facet_defined_${m}`)]))}
            ${b("age",e("facet_age"),[["7",e("facet_age_7")],["30",e("facet_age_30")],["180",e("facet_age_180")]])}
            ${c.length?b("kind",e("facet_kind"),c.map(m=>[m,e(`kind_${m}`)])):d}
          </div>`:d}
      <div class="facet-bar small">
        <span class="muted">${e("facet_matches",{n:y(s.length,this.lang)})}</span>
        ${s.length&&s.length!==t.length&&!s.every(m=>n.has(m.entity_id))?a`<button class="linklike" @click=${()=>this.dispatchEvent(new CustomEvent("select-matching"))}>${e("select_matching",{n:y(s.length,this.lang)})}</button>`:d}
        <span class="spacer"></span>
        ${u?a`<button class="linklike" @click=${()=>this._set({})}>${e("facet_clear",{n:u})}</button>`:a`<button class="linklike" aria-expanded=${f?"true":"false"} @click=${()=>this.dispatchEvent(new CustomEvent("open-change",{detail:!f}))}>${e(f?"facet_less":"facet_more")}</button>`}
      </div>`}};E(ke,"properties",{rows:{attribute:!1},matches:{attribute:!1},facets:{attribute:!1},selected:{attribute:!1},open:{attribute:!1}});customElements.define("sm-facets",ke);var ve=class{constructor(e){this.host=e,this.value=void 0,this.drag=null,this.custom=!1,e.addController(this)}hostConnected(){}_set(e){Object.assign(this,e),this.host.requestUpdate()}async load(e,t){this._set({value:{start:e,end:t,loading:!0}});try{this._set({value:{...await this.host._ws("writers",{start:e,end:t}),loading:!1}})}catch(s){this._set({value:void 0}),this.host._showToast(this.host._errorText(s))}}close(){this._set({value:void 0})}selection(){return this.drag||(this.value?[this.value.start,this.value.end]:null)}pointer(e){return{down:t=>{t.currentTarget.setPointerCapture?.(t.pointerId);let s=e(t);this._set({drag:[s,s]})},move:t=>{this.drag&&this._set({drag:[this.drag[0],e(t)]})},up:()=>{let t=this.drag;this._set({drag:null}),t&&Math.abs(t[1]-t[0])>60&&this.load(Math.min(...t),Math.max(...t))}}}renderBar(){let e=this.host.t,t=Date.now()/1e3,s=[["24h",86400],["7d",7*86400]];return a`<div class="window-bar">
        <span class="muted small">${e("window_hint")}</span>
        <span class="spacer"></span>
        ${s.map(([n,i])=>a`<button class="chip" @click=${()=>this.load(t-i,t)}>${e(`window_${n}`)}</button>`)}
        <button class="chip" aria-expanded=${this.custom?"true":"false"}
          @click=${()=>this._set({custom:!this.custom})}>${e("window_custom")}</button>
      </div>
      ${this.custom?this._renderForm(t):d}`}_renderForm(e){let t=this.host.t,s=i=>{let r=new Date(i*1e3),o=l=>String(l).padStart(2,"0");return`${r.getFullYear()}-${o(r.getMonth()+1)}-${o(r.getDate())}T${o(r.getHours())}:${o(r.getMinutes())}`};return a`<form class="window-form" @submit=${i=>{i.preventDefault();let r=new FormData(i.target),o=Date.parse(String(r.get("from")))/1e3,l=Date.parse(String(r.get("to")))/1e3;if(!(o<l)){this.host._showToast(t("window_order"));return}this.load(o,l)}}>
      <label>${t("window_from")}<input type="datetime-local" name="from" required .value=${s(this.value?.start??e-86400)} /></label>
      <label>${t("window_to")}<input type="datetime-local" name="to" required .value=${s(this.value?.end??e)} /></label>
      <button class="btn" type="submit">${t("window_show")}</button>
    </form>`}renderResult(){let{t:e,lang:t}=this.host,s=this.value;if(!s)return d;let n=(i,r,o,l)=>a`<div class="list-row">
        <div>${i}${r?a`<div class="muted small">${r}</div>`:d}</div>
        <div class="num small">${e("window_rows",{n:y(o,t)})}</div>
        <div class="num"><b>${l?p(l,t):"\u2013"}</b></div></div>`;return a`<div class="card window-result" id="sec-window" tabindex="-1">
      <div class="row">
        <h2 style="margin:0">${e("window_title",{from:k(s.start,t),to:k(s.end,t)})}</h2>
        <span class="spacer"></span>
        <button class="btn" @click=${()=>this.close()}>${e("window_close")}</button>
      </div>
      ${s.loading?a`<div class="center"><span class="spinner"></span></div>`:a`
          ${s.complete_from&&s.start<s.complete_from?a`<p class="muted small">${e("window_partial",{date:k(s.complete_from,t)})}</p>`:d}
          ${s.states.length===0&&s.events.length===0?a`<p class="muted">${e("window_none")}</p>`:d}
          ${s.states.length?a`<h4>${e("window_entities")}</h4>`:d}
          ${s.states.map(i=>n(a`<button class="linklike" @click=${()=>this.host._openDetail(i.entity_id)}>${i.name}</button>`,i.entity_id,i.rows,i.bytes))}
          ${s.events.length?a`<h4>${e("window_events")}</h4>`:d}
          ${s.events.map(i=>n(a`<code>${i.event_type}</code>`,null,i.rows,i.bytes))}`}
    </div>`}};var zt=["#03a9f4","#ff9800","#4caf50","#e91e63","#9c27b0","#00bcd4","#8bc34a","#ffc107"],$e=class extends T{reload(){return this._loadFolders()}disconnectedCallback(){super.disconnectedCallback(),clearInterval(this._scanPoll),this._scanPoll=void 0}async _loadFolders(){try{this.host._folders=await this.host._ws("folder_roots")}catch{this.host._folders=null}let e=this.host._folders;e?.scanning&&!this._scanPoll&&this.isConnected?this._scanPoll=setInterval(()=>this._loadFolders(),1e3):!e?.scanning&&this._scanPoll&&this.busy!=="folder_scan"&&(clearInterval(this._scanPoll),this._scanPoll=void 0)}async _scanFolder(e){this.host._working="folder_scan",clearInterval(this._scanPoll),this._scanPoll=setInterval(()=>this._loadFolders(),1e3);try{this.host._folder=await this.host._ws("folder_scan",{root:e})}catch(t){this.host._showToast(this.host._errorText(t))}finally{clearInterval(this._scanPoll),this._scanPoll=void 0,this.host._working=null,await this._loadFolders()}}async _cancelScan(){try{await this.host._ws("folder_scan_cancel")}catch(e){this.host._showToast(this.host._errorText(e))}}async _browseFolder(e){try{this.host._folder=await this.host._ws("folder_browse",{root:this.folder.root,path:e})}catch(t){this.host._showToast(this.host._errorText(t))}}render(){let e=this.t,t=this.folders?.roots||[];if(!t.length)return d;let s=this.folder,n=!!this.busy;return a`<div class="card" id="explorer">
      <h2 class="wrap">${e("explorer_title")}</h2>
      <p class="muted small" style="margin-top:0">${e("explorer_hint")}</p>
      <div class="explorer-roots">${t.map(i=>a`<button class=${s?.root===i.path?"btn primary":"btn"} ?disabled=${n}
          @click=${()=>i.scanned_at&&s?.root!==i.path?this.host._ws("folder_browse",{root:i.path,path:i.path}).then(r=>this.host._folder=r):this._scanFolder(i.path)}>
          ${this._rootLabel(i.path)}${i.size!=null?a` · ${p(i.size,this.lang)}`:d}</button>`)}</div>
      ${this.busy==="folder_scan"||this.folders?.scanning?a`<div class="row scan-progress">
            <span class="muted" role="status">${e("explorer_scanning")}</span>
            ${this.folders?.progress?.items?a`<span class="muted" aria-hidden="true">${e("explorer_scanning_n",{n:y(this.folders.progress.items,this.lang),path:this._rootLabel(this.folders.progress.root)})}</span>`:d}
            <button class="btn" @click=${()=>this._cancelScan()}>${e("explorer_cancel")}</button>
          </div>`:d}
      ${s?this._renderFolder(s):d}
    </div>`}_rootLabel(e){return(this.folders?.roots||[]).find(s=>s.path===e)?.config?this.t("explorer_config"):e}_renderFolder(e){let t=this.t,s=e.size||0,n=e.children.slice(0,8).filter(l=>l.size>0),i=n.reduce((l,h)=>l+h.size,0),r=s-i,o=[...n.map(l=>({label:l.name,size:l.size,path:l.path})),...r>0?[{label:t("explorer_rest"),size:r}]:[]];return a`
      <div class="crumbs">${e.crumbs.map((l,h)=>{let c=h===0?this._rootLabel(l.path):l.name;return a`${h?a`<span class="muted"> / </span>`:d}${h===e.crumbs.length-1?a`<b>${c}</b>`:a`<button class="linklike" @click=${()=>this._browseFolder(l.path)}>${c}</button>`}`})}</div>
      <p class="muted small">${t("explorer_summary",{size:p(s,this.lang),files:y(e.files,this.lang),date:k(e.scanned_at,this.lang)})}
        ${e.partial?a` <span class="warn-text">${t(e.cancelled?"explorer_cancelled":"explorer_partial",{n:y(e.items,this.lang)})}</span>`:d}
        ${e.warnings?a` · ${t("explorer_warnings",{n:e.warnings})}`:d}
        <button class="linklike" ?disabled=${!!this.busy} @click=${()=>this._scanFolder(e.root)}>${t("explorer_rescan")}</button></p>
      <div class="explorer">
        ${this._donut(o,s)}
        <div class="explorer-list">
          ${e.children.length===0&&!e.own?a`<p class="muted">${t("explorer_empty")}</p>`:d}
          ${e.children.map((l,h)=>a`<div class="explorer-row">
              <span class="dot" style=${`background:${h<8?zt[h]:"var(--divider-color)"}`}></span>
              <button class="linklike" @click=${()=>this._browseFolder(l.path)}>${l.name}/</button>
              <span class="bar"><span style=${`width:${s?Math.max(l.size/s*100,.5):0}%`}></span></span>
              <span class="num">${p(l.size,this.lang)}</span>
            </div>`)}
          ${e.rest.count?a`<div class="muted small">${t("explorer_more",{n:e.rest.count,size:p(e.rest.size,this.lang)})}</div>`:d}
          ${e.own?a`<div class="explorer-row"><span class="dot" style="background:var(--divider-color)"></span><span>${t("explorer_own")}</span><span></span><span class="num">${p(e.own,this.lang)}</span></div>`:d}
        </div>
      </div>
      ${e.largest.length?a`<h4>${t("explorer_largest")}</h4>${e.largest.map(l=>a`<div class="list-row"><div style="overflow-wrap:anywhere"><code>${l.path}</code></div><div></div><div class="num">${p(l.size,this.lang)}</div></div>`)}`:d}`}_donut(e,t){if(!t)return d;let s=60,n=2*Math.PI*s,i=0,r=e.map((o,l)=>{let h=o.size/t*n,c=D`<circle r=${s} cx="80" cy="80" fill="none" stroke-width="28"
        stroke=${o.path?zt[l]:"var(--divider-color)"}
        stroke-dasharray=${`${h} ${n-h}`} stroke-dashoffset=${-i}
        transform="rotate(-90 80 80)" style=${o.path?"cursor:pointer":""}
        @click=${()=>o.path&&this._browseFolder(o.path)}><title>${o.label}: ${p(o.size,this.lang)}</title></circle>`;return i+=h,c});return a`<svg class="donut" viewBox="0 0 160 160" width="160" height="160" role="img">
      ${r}
      <text x="80" y="84" text-anchor="middle" class="donut-total">${p(t,this.lang)}</text>
    </svg>`}};E($e,"properties",{busy:{attribute:!1},folders:{attribute:!1},folder:{attribute:!1}});customElements.get("sm-folder-explorer")||customElements.define("sm-folder-explorer",$e);var es={title:"Storage Manager",tab_overview:"\xDCbersicht",tab_database:"Datenbank",tab_backups:"Backups",tab_files:"Dateien",refresh:"Aktualisieren",loading:"Lade \u2026",free:"frei",of:"von",used:"belegt",disk:"Speicher",growth_none:"Kein messbares Wachstum in den letzten 7 Tagen.",growth_unknown:"Prognose ab ca. 12 Stunden Messdaten.",growth_full:"W\xE4chst um {growth}/Tag \u2013 voll in etwa {days} Tagen.",growth_ok:"W\xE4chst um {growth}/Tag.",reclaim_title:"Gr\xF6\xDFte Einsparpotenziale",reclaim_total:"Freigebbar: {bytes}, davon {safe} sofort mit \u201ESicher aufr\xE4umen\u201C",reclaim_total_nosafe:"Freigebbar: {bytes}",reclaim_none:"Gerade nichts Nennenswertes freizugeben. Gut gepflegt!",value_unavailable:"k. A.",reclaim_unknown:"Noch nicht bekannt: {parts}.",reclaim_pending:"Unter dem, was bisher bekannt ist, gibt es nichts aufzur\xE4umen; der Rest folgt, sobald er gemessen ist.",part_backups:"lokale Backups (die Backup-Integration ist nicht geladen)",part_files:"Caches und alte Logs (noch nicht durchsucht)",part_orphans:"Verlauf gel\xF6schter Entit\xE4ten (braucht eine Analyse)",part_repack:"freie Seiten in der Datenbank (braucht eine Analyse)",safe_cleanup:"Sicher aufr\xE4umen",preview:"Vorschau",free_now:"Jetzt freigeben",open:"\xD6ffnen",rec_backups:"Lokale Backups au\xDFerhalb der Rotation",rec_backups_desc:"{count} lokale Kopien liegen auch extern und fallen aus deinem Aufbewahrungsschema.",rec_backups_rotation_off:"Backup-Rotation ist aus",rec_backups_rotation_off_desc:"{count} lokale Kopien w\xE4ren laut Schema entbehrlich. Rotation in den Optionen aktivieren.",rec_backups_offsite:"Backups nur lokal",rec_backups_offsite_desc:"{count} Backups existieren nur auf diesem Ger\xE4t \u2013 richte ein externes Backup-Ziel ein.",rec_files:"Caches und alte Logs",rec_files_desc:"Dateien, die Home Assistant bei Bedarf neu erzeugt.",rec_orphans:"Verlauf gel\xF6schter Entit\xE4ten",rec_orphans_desc:"{count} Entit\xE4ten existieren nicht mehr, ihr Verlauf liegt noch in der Datenbank.",rec_statistics:"Statistiken gel\xF6schter Entit\xE4ten",rec_statistics_desc:"{count} Langzeitstatistiken ohne zugeh\xF6rige Entit\xE4t.",rec_repack:"Datenbank neu packen",rec_repack_desc:"Freie Seiten in der Datenbankdatei werden an das Dateisystem zur\xFCckgegeben.",rec_top_entities:"{count} Entit\xE4ten = {share} der Datenbank",rec_top_entities_desc:"Hier lohnt sich eine k\xFCrzere Aufbewahrung am meisten.",breakdown_title:"Speicher-Aufteilung",breakdown_unavailable:"Die Aufteilung nach Bereichen liefert nur der Supervisor (Home Assistant OS / Supervised).",cat_system:"System",cat_homeassistant:"Home Assistant",cat_apps_data:"Add-on-Daten",addons_title:"Add-ons",addons_total:"{bytes} in {n} Add-ons",addons_hint:"Daten- und Konfigurationsordner jedes Add-ons, laut Supervisor. Das Image des Add-ons z\xE4hlt der Supervisor zum System und nicht hier.",addons_unmeasured:"Der Supervisor hat keine Gr\xF6\xDFen pro Add-on geliefert. Die Liste zeigt nur, welche Add-ons installiert sind.",addons_split:"Daten {data} \xB7 Konfiguration {config}",addons_stopped:"Gestoppte Add-ons belegen {bytes}. Brauchst du eins davon nicht mehr, gibt die Deinstallation den Platz frei.",addons_state_stopped:"gestoppt",addons_state_other:"{state}",addons_leftovers:"Ordner ohne installiertes Add-on",addons_leftovers_hint:"Diese Ordner geh\xF6ren zu keinem installierten Add-on, meist zu einem entfernten. Storage Manager l\xF6scht sie nicht. Pr\xFCf, ob du sie noch brauchst.",addons_all:"Alle Add-ons ({n})",cat_apps_config:"Add-on-Konfiguration",cat_media:"Medien",cat_share:"Share",cat_backup:"Backups",cat_ssl:"SSL",cat_free:"Frei",history_title:"Verlauf",history_empty:"Noch nichts aufger\xE4umt.",history_total:"Insgesamt freigegeben: {bytes}",action_cleanup:"Aufr\xE4umen",action_purge_entities:"Verlauf bereinigt",action_retention:"Aufbewahrung nach Stufen",action_statistics_age:"Langzeitstatistik nach Alter",db_size:"Datenbank",db_engine:"Engine",db_keep:"Globale Aufbewahrung",days:"{n} Tage",db_analysis:"Analyse",db_analysis_never:"noch nie",db_analysis_running:"Analyse l\xE4uft \u2026",analyze:"Analysieren",db_estimated:"Gr\xF6\xDFen sind Sch\xE4tzungen aus Zeilen und Attributen.",db_calibrated:"Gr\xF6\xDFen sind anhand der echten Tabellengr\xF6\xDFen kalibriert.",search:"Suchen \u2026",all_domains:"Alle Domains",filter_changed:"Nur ge\xE4ndert",filter_orphans:"Nur verwaiste",sort_size:"Gr\xF6\xDFe",sort_rate:"Eintr\xE4ge/24 h",sort_name:"Name",col_entity:"Entit\xE4t",col_size:"Gr\xF6\xDFe",col_rate:"24 h",col_rows:"Eintr\xE4ge",col_retention:"Aufbewahrung",tier_default:"Standard ({days} Tage)",tier_7:"7 Tage",tier_3:"3 Tage",tier_1:"1 Tag",tier_drop:"Nur letzte Stunde",tier_excluded:"Nicht aufzeichnen",tier_excluded_needs_packages:"Nicht aufzeichnen (Packages n\xF6tig)",excluded_by_yaml:"Per YAML ausgeschlossen",orphan:"verwaist",show_more:"{n} weitere anzeigen",selected:"{n} ausgew\xE4hlt",set_for_selection:"Aufbewahrung f\xFCr Auswahl",clear_selection:"Auswahl aufheben",draft:"{n} \xC4nderungen",draft_one:"1 \xC4nderung",draft_estimate:"ca. {bytes} frei nach dem Anwenden",discard:"Verwerfen",apply:"Anwenden",applied:"\xC4nderungen angewendet.",restart_banner:"Ge\xE4nderte Ausschl\xFCsse ({n}) wirken erst nach einem Neustart.",restart:"Neu starten",restart_confirm:"Home Assistant jetzt neu starten?",packages_banner:"\u201ENicht aufzeichnen\u201C braucht einen Packages-Ordner. Die Reparaturmeldung zeigt die Zeile, die du in die configuration.yaml eintr\xE4gst.",packages_open:"Reparaturen \xF6ffnen",gui_recorder_banner:"GUI Recorder ist installiert. Seine Ausschl\xFCsse lassen sich \xFCbernehmen.",gui_recorder_import:"\xDCbernehmen",gui_recorder_done:"{n} Ausschl\xFCsse \xFCbernommen. Entferne danach den Eintrag \u201Erecorder: !include gui_recorder.yaml\u201C und deinstalliere GUI Recorder.",yaml_filters:"Vorhandene YAML-Filter bleiben unver\xE4ndert und werden respektiert.",yaml_include_warning:"Dein Recorder nutzt eine Include-Liste. Nur dort aufgef\xFChrte Entit\xE4ten werden aufgezeichnet.",events_title:"H\xE4ufigste Ereignisse",analysis_needed:"F\xFCr Gr\xF6\xDFen pro Entit\xE4t bitte zuerst analysieren.",bk_local:"Lokal",bk_count:"{n} Backups",bk_rotation_on:"Rotation aktiv",bk_rotation_off:"Rotation aus (in den Optionen aktivieren)",bk_schedule:"Behalte {d} t\xE4gliche, {w} w\xF6chentliche, {m} monatliche",bk_offsite_required:"Lokale Kopien werden nur gel\xF6scht, wenn das Backup auch extern liegt.",bk_unavailable:"Die Backup-Integration ist nicht geladen.",bk_none:"Keine lokalen Backups.",bk_apply:"Rotation jetzt anwenden",bk_reason_newest:"Neuestes",bk_reason_daily:"T\xE4glich",bk_reason_weekly:"W\xF6chentlich",bk_reason_monthly:"Monatlich",bk_reason_only_local:"Nur lokal vorhanden",bk_reason_unknown_date:"Datum unbekannt",bk_reason_rotated:"Lokal l\xF6schen",col_backup:"Backup",col_locations:"Orte",col_action:"Plan",files_hogs:"Aufr\xE4umbare Dateien",files_none:"Keine bekannten Platzfresser gefunden.",files_large:"Gro\xDFe Dateien im Konfigurationsordner",files_large_hint:"Nur zur Info \u2013 diese Dateien werden nie automatisch gel\xF6scht.",safety_safe:"sicher",safety_review:"pr\xFCfen",hog_esphome_build:"ESPHome-Build-Cache",hog_tts_cache:"Sprachausgabe-Cache (TTS)",hog_rotated_logs:"Alte Logdateien",hog_corrupt_databases:"Besch\xE4digte Datenbank-Kopien",hog_zigbee2mqtt_logs:"Zigbee2MQTT-Logs",hog_core_dumps:"Absturzabbilder",typed_confirm:"Das betrifft {n} Entit\xE4ten. Zum Best\xE4tigen die Zahl {n} eintippen:",apply_summary:"{n} \xC4nderungen anwenden:",apply_summary_one:"1 \xC4nderung anwenden:",apply_more:"und {n} weitere",plan_expired:"Die Vorschau ist abgelaufen. Bitte noch einmal \xF6ffnen; gel\xF6scht wurde nichts.",err_plan_expired:"Die Vorschau ist abgelaufen. Bitte noch einmal \xF6ffnen; gel\xF6scht wurde nichts.",err_schema_unknown:"Diese Recorder-Datenbank hat ein Schema, das Storage Manager nicht kennt. Funktionen mit eigenen Abfragen sind abgeschaltet, bis ein Update kommt.",blocked_schema_unknown:"Der Recorder-Datenbank fehlt, was Storage Manager zum L\xF6schen braucht ({detail}). Bis zu einem Update von Storage Manager wird hier nichts gel\xF6scht.",schema_banner:"Die Recorder-Datenbank (Schema {version}) passt nicht zu dieser Version von Storage Manager. Analyse, Aufr\xE4umen in der Datenbank und die Grenze f\xFCr die Langzeitstatistik sind abgeschaltet; ge\xE4ndert wurde nichts.",schema_banner_error:"Das Schema der Recorder-Datenbank lie\xDF sich nicht pr\xFCfen ({error}). Storage Manager versucht es bei jeder Aktualisierung erneut; bis dahin sind Analyse, Aufr\xE4umen in der Datenbank und die Grenze f\xFCr die Langzeitstatistik abgeschaltet.",apply_deletes:"Sofort gek\xFCrzt bei {n} Entit\xE4ten: etwa {bytes}.",apply_deletes_one:"Sofort gek\xFCrzt bei 1 Entit\xE4t: etwa {bytes}.",apply_no_delete:"Es wird nichts gel\xF6scht, nur die Einstellungen \xE4ndern sich.",apply_many:"Die \xC4nderungen betreffen {n} Entit\xE4ten.",action_interrupted:"Unterbrochen (Neustart)",stats_ret_title:"Langzeitstatistik aufbewahren",stats_ret_hint:"Home Assistant beh\xE4lt die st\xFCndliche Langzeitstatistik f\xFCr immer. Hier legst du fest, ab welchem Alter sie gel\xF6scht wird, f\xFCr das Energie-Dashboard getrennt. Statistik-Karten und das Energie-Dashboard zeigen danach keine \xE4lteren Zeitr\xE4ume mehr. Der Verlauf (Zust\xE4nde) ist davon nicht betroffen.",stats_ret_other:"Alle Statistiken au\xDFer Energie",stats_ret_energy:"Statistiken des Energie-Dashboards",stats_ret_forever:"F\xFCr immer",stats_ret_years:"{n} Jahre",stats_ret_year:"1 Jahr",stats_ret_months:"{n} Monate",stats_ret_kept:"Bleibt vollst\xE4ndig erhalten.",stats_ret_frees:"Zu l\xF6schen: {rows} Zeilen (ca. {bytes}), die \xE4ltesten vom {date}. Betroffene Statistiken: {n}.",stats_ret_frees_one:"Zu l\xF6schen: 1 Zeile (ca. {bytes}) vom {date}. Betroffene Statistiken: {n}.",stats_ret_nothing_older:"Gerade nichts \xE4lter als diese Grenze.",stats_ret_active:"Wird jede Nacht angewendet: Zeilen, die die Grenze \xFCberschreiten, werden gel\xF6scht.",stats_ret_off:"Keine Grenze \u2013 alles bleibt.",stats_ret_pending:"Noch nicht angewendet. N\xE4chtlich gel\xF6scht wird erst, nachdem du einmal mit Vorschau und Sicherung angewendet hast.",stats_ret_apply:"Speichern und jetzt anwenden",stats_ret_saved:"Gespeichert.",stats_ret_preview_other:"Statistiken: {rows} Zeilen vor dem {date} (ca. {bytes}), betroffen: {n}",stats_ret_preview_energy:"Energie-Dashboard: {rows} Zeilen vor dem {date} (ca. {bytes}), betroffen: {n}",stats_ret_nothing:"Gerade nichts \xE4lter als die eingestellten Grenzen.",target_statistics_age:"alte Langzeitstatistik",busy_statistics_age:"Alte Langzeitstatistik wird gel\xF6scht",action_statistics_retention:"Aufbewahrung der Langzeitstatistik ge\xE4ndert",explorer_title:"Ordner erkunden",explorer_config:"Konfigurationsordner",explorer_hint:"Zeigt, was in einem Ordner Platz belegt. Nur lesend: hier wird nichts gel\xF6scht. Symbolische Links werden \xFCbersprungen, Dateien mit mehreren harten Links einmal gez\xE4hlt. Der letzte Scan jedes Ordners bleibt \xFCber Neustarts erhalten; weitere Ordner tr\xE4gst du in den Optionen ein.",explorer_scanning:"Ordner wird gelesen \u2026",explorer_scanning_n:"{path}: {n} Eintr\xE4ge bisher",explorer_cancel:"Abbrechen",explorer_cancelled:"Abgebrochen nach {n} Eintr\xE4gen \u2013 Werte unvollst\xE4ndig.",explorer_rest:"Rest",explorer_summary:"{size} in {files} Dateien \xB7 gelesen {date}",explorer_partial:"Nach {n} Eintr\xE4gen angehalten (H\xF6chstgrenze) \u2013 Werte unvollst\xE4ndig.",explorer_warnings:"{n} Ordner nicht lesbar",explorer_rescan:"neu lesen",explorer_empty:"Leer.",explorer_more:"{n} weitere Ordner ({size})",explorer_own:"Dateien direkt in diesem Ordner",explorer_largest:"Gr\xF6\xDFte Dateien darunter",safety_backup_undo:"Die betroffenen Zeilen werden vorher gezielt gesichert (rund {undo} Platz); der Verlauf in der \xDCbersicht bietet danach \u201ER\xFCckg\xE4ngig\u201C.",safety_backup_undo_fallback:" Geht das nicht, wird stattdessen ein volles Backup erstellt.",busy_undo_export:"Betroffene Zeilen werden gesichert",busy_undo:"Gel\xF6schte Zeilen werden zur\xFCckgeholt",action_undo:"R\xFCckg\xE4ngig gemacht",undo_button:"R\xFCckg\xE4ngig",undo_done_at:"zur\xFCckgeholt",undo_expired:"Sicherung abgelaufen",undo_saved:"R\xFCckg\xE4ngig im Verlauf m\xF6glich.",undo_title:"Aufr\xE4umen r\xFCckg\xE4ngig machen",undo_body:"Die Zeilen, die beim Aufr\xE4umen am {date} gel\xF6scht wurden, kommen zur\xFCck:",undo_rows_states:"{n} Zust\xE4nde im Verlauf",undo_rows_states_one:"1 Zustand im Verlauf",undo_rows_statistics:"{n} Statistikzeilen",undo_rows_statistics_one:"1 Statistikzeile",undo_rows_events:"{n} Ereignisse",undo_rows_events_one:"1 Ereignis",undo_enable:"Dabei deaktivierte Entit\xE4ten werden wieder aktiviert: {n}.",undo_statistics_on:"Abgeschaltete Statistiken werden wieder eingeschaltet: {n} (wirkt nach einem Neustart).",undo_retention:"Die Aufbewahrung geht f\xFCr {n} Entit\xE4ten auf den Stand davor zur\xFCck, damit der n\xE4chste Lauf die Zeilen nicht wieder l\xF6scht.",undo_retention_one:"Die Aufbewahrung geht f\xFCr 1 Entit\xE4t auf den Stand davor zur\xFCck, damit der n\xE4chste Lauf die Zeilen nicht wieder l\xF6scht.",undo_include:"Wieder aufgezeichnet: {n} Entit\xE4ten (wirkt nach einem Neustart).",undo_include_one:"Wieder aufgezeichnet: 1 Entit\xE4t (wirkt nach einem Neustart).",undo_statistics_limits:"Die Grenze der Langzeitstatistik bleibt eingestellt, wird aber erst nach dem n\xE4chsten best\xE4tigten Lauf wieder jede Nacht angewendet.",undo_again:"Dieses Aufr\xE4umen wurde schon einmal r\xFCckg\xE4ngig gemacht. Vorhandene Zeilen werden \xFCbersprungen.",undo_note:"Was seither neu aufgezeichnet wurde, bleibt. Zeilen, die es schon gibt, werden \xFCbersprungen.",undo_confirm:"Zur\xFCckholen",undo_success:"{n} Zeilen zur\xFCckgeholt.",undo_error_missing:"Die Sicherungsdatei gibt es nicht mehr.",undo_error_incomplete:"Die Sicherungsdatei ist unvollst\xE4ndig und wird nicht verwendet.",undo_error_damaged:"Die Sicherungsdatei ist besch\xE4digt.",undo_error_format:"Die Sicherungsdatei stammt aus einer anderen Version von Storage Manager.",undo_error_schema:"Die Sicherung passt nicht mehr zur Datenbank, es fehlen Spalten ({missing}). Zur\xFCckholen ist nur mit dem vollen Backup m\xF6glich.",undo_schema_changed:"Die Sicherung stammt aus einem \xE4lteren Datenbankschema. Die Spalten wurden abgeglichen; was es nicht mehr gibt, wird weggelassen.",undo_error_no_space:"Zum Zur\xFCckholen fehlt Speicherplatz (n\xF6tig etwa {need}).",undo_error_unknown:"Unbekannte Sicherung.",hog_undo_files:"Sicherungen f\xFCr \u201ER\xFCckg\xE4ngig\u201C",delete:"L\xF6schen",maintenance:"Wartung",docker_title:"Ungenutzte Docker-Images",docker_desc:"L\xE4sst den Supervisor ungenutzte Images, Container und Build-Reste entfernen. Dauert einige Minuten.",repack_title:"Datenbank neu packen",repack_desc:"Gibt freie Seiten der Datenbankdatei zur\xFCck. Braucht etwa so viel freien Speicher wie die Datenbank gro\xDF ist.",repack_impossible:"Zu wenig freier Speicher f\xFCr das Neupacken.",run:"Ausf\xFChren",confirm_title:"Best\xE4tigen",confirm_cleanup:"Folgendes wird entfernt:",confirm_total:"Insgesamt ca. {bytes}",cancel:"Abbrechen",done_freed:"{bytes} freigegeben.",done:"Erledigt.",error:"Fehler: {msg}",busy:"L\xE4uft: {what} \u2026",unknown:"unbekannt",never:"nie",just_now:"gerade eben",ago:"vor {t}",not_admin:"Nur f\xFCr Administratoren.",options:"Optionen",obsolete:"{n} veraltete Eintr\xE4ge (\xE4lter als {days} Tage, ca. {bytes}) warten auf den n\xE4chtlichen Purge.",obsolete_purge:"Jetzt bereinigen",settings_title:"Recorder-Einstellungen",settings_hint:"Globale Aufbewahrung, Schreibintervall und Ausschluss-Filter f\xFCr Domains, Muster und Ereignisse.",settings_restart_hint:"\xC4nderungen landen in der Package-Datei und wirken nach einem Neustart. Einstellungen aus deiner eigenen YAML bleiben unangetastet.",settings_global:"Global",settings_filters:"Nicht aufzeichnen",settings_save:"Speichern",settings_saved:"Gespeichert \u2013 wirkt nach einem Neustart.",setting_purge_keep_days:"Aufbewahrung",setting_purge_keep_days_hint:"Wie viele Tage Verlauf Home Assistant beh\xE4lt (Standard 10).",setting_commit_interval:"Schreibintervall",setting_commit_interval_hint:"Sekunden zwischen Schreibvorg\xE4ngen. H\xF6her schont SD-Karten (Standard 5).",setting_auto_purge:"N\xE4chtlicher Purge",setting_auto_purge_hint:"L\xF6scht jede Nacht um 04:12 Daten, die \xE4lter als die Aufbewahrung sind.",setting_auto_repack:"Automatisch neu packen",setting_auto_repack_hint:"Packt die Datenbank jeden zweiten Sonntag nach dem Purge neu.",setting_locked:"In deiner configuration.yaml gesetzt \u2013 dort \xE4ndern.",unit_days:"Tage",unit_seconds:"s",filter_domains:"Domains",filter_domains_placeholder:"z. B. media_player \u2013 Enter",filter_domains_hint:"Alle Entit\xE4ten dieser Domains werden nicht aufgezeichnet.",filter_entity_globs:"Muster",filter_entity_globs_placeholder:"z. B. sensor.*_rssi \u2013 Enter",filter_entity_globs_hint:"Platzhalter * und ? wie in der Recorder-Konfiguration.",filter_event_types:"Ereignisse",filter_event_types_placeholder:"z. B. call_service \u2013 Enter",filter_event_types_hint:"Ereignistypen, die nicht gespeichert werden.",remove:"Entfernen",orphans_badge:"{n} verwaist",orphans_text:"{n} Ausschl\xFCsse passen auf nichts mehr, das existiert.",orphans_remove:"Aufr\xE4umen",orphans_removed:"{n} verwaiste Ausschl\xFCsse entfernt.",rate_seconds:"alle {n} s",rate_minutes:"alle {n} min",rate_per_day:"{n}\xD7 pro Tag",reason_noise:"Technischer Diagnosewert \u2013 den Verlauf braucht man praktisch nie.",reason_noise_statistics:"Technischer Wert mit Langzeitstatistik \u2013 1 Tag Verlauf gen\xFCgt, die Statistik bleibt.",reason_attributes:"{share} des Speichers stecken in Attributen, nicht im Zustand.",reason_statistics_kept:"Neuer Wert {rate}. Die st\xFCndliche Langzeitstatistik bleibt dauerhaft erhalten.",reason_frequent:"Neuer Wert {rate} \u2013 meist reicht ein kurzer Verlauf.",reason_energy:"Wird im Energie-Dashboard genutzt \u2013 Aufzeichnung bleibt, nur der Verlauf wird k\xFCrzer.",reason_conflict_dashboard:"Ein Dashboard zeigt {days} Tage Verlauf \u2013 die aktuelle Aufbewahrung ist k\xFCrzer.",reason_conflict_energy:"Wird im Energie-Dashboard genutzt \u2013 ohne Aufzeichnung fehlen dort Daten.",reason_conflict_history_reader:"Ein Helfer liest den Verlauf dieser Entit\xE4t \u2013 er sollte nicht gek\xFCrzt sein.",protected_history_reader:"Verlauf wird von einem Helfer gelesen",protected_dashboard:"Dashboard braucht den vollen Verlauf",note_automation:"In {n} Automationen/Skripten",note_automation_hint:"Automationen nutzen den Live-Zustand \u2013 der Verlauf wird daf\xFCr nicht gebraucht.",note_dashboard:"Dashboard: {days} Tage",note_energy:"Energie-Dashboard",note_statistics:"Langzeitstatistik",note_statistics_hint:"St\xFCndliche Mittel-, Min- und Max-Werte bleiben unabh\xE4ngig von der Aufbewahrung erhalten.",note_diagnostic:"Diagnose",inbox_title:"Empfehlungen",inbox_summary:"{n} Empfehlungen \xB7 ca. {bytes}",inbox_empty:"Keine Empfehlungen \u2013 die Datenbank ist gut eingestellt.",inbox_hint:"\xDCbernommene Empfehlungen landen im Entwurf und werden erst mit \u201EAnwenden\u201C wirksam.",inbox_show_dismissed:"Abgelehnte wieder anzeigen ({n})",inbox_accept_all:"Alle \xFCbernehmen ({n})",inbox_in_draft:"Im Entwurf",inbox_dismiss:"Ablehnen",inbox_accept:"\xDCbernehmen",effect_title:"Wirkung",effect_waiting:"Nach der n\xE4chsten Analyse siehst du hier, was deine \xC4nderungen gebracht haben.",effect_since_change:"Datei seit {date}: {delta} ({bytes}).",effect_no_changes:"Noch keine \xC4nderungen \u2013 der Verlauf zeigt die normale Entwicklung.",effect_need_samples:"Der Verlauf entsteht mit jeder Analyse (t\xE4glich und nach jeder \xC4nderung).",view_top:"Top-Verursacher",view_groups:"Nach Integration",view_all:"Alle",view_total:"{n} Entit\xE4ten \xB7 {bytes}",top_hint:"Diese {n} Entit\xE4ten machen {share} der Datenbank aus.",top_rest:"{n} weitere Entit\xE4ten = {bytes} ({share}) \u2013 hier gibt es nichts zu tun.",top_show_all:"Alle anzeigen",group_count:"Entit\xE4ten: {n}",group_accept:"Alle \xFCbernehmen ({n} \xB7 {bytes})",filter_advice:"Mit Empfehlung",suggested:"Empfohlen: {tier}",detail_rate:"H\xE4ufigkeit",include_title:"Nur aufzeichnen, was du nutzt",include_hint:"Statt Entit\xE4t f\xFCr Entit\xE4t auszuschlie\xDFen, kann der Recorder nur eine Liste von Entit\xE4ten aufzeichnen (include). Storage Manager rechnet aus, was das bei dir bedeuten w\xFCrde. Er \xE4ndert dabei nichts.",include_calc:"Berechnen",include_working:"Wird berechnet \u2026",include_recalc:"Neu berechnen",include_already:"Du nutzt schon eine include-Liste. Die Rechnung zeigt, wie sie aus den genutzten Entit\xE4ten auss\xE4he.",include_summary:"{n} von {total} aufgezeichneten Entit\xE4ten w\xFCrden aufgezeichnet.",include_reasons:"{used} werden genutzt, {statistics} haben Langzeitstatistiken, bei {unknown} ist die Nutzung unklar (Templates \xFCber ganze Domains) und sie bleiben vorsichtshalber drin.",include_reasons_known:"{used} werden genutzt, {statistics} haben Langzeitstatistiken.",include_more:"\u2026 und {n} weitere.",include_keep_statistics:"Entit\xE4ten mit Langzeitstatistiken behalten (ohne Aufzeichnung entstehen keine neuen Statistiken)",include_dropped:"Die \xFCbrigen {n} schreiben heute {rows} Eintr\xE4ge am Tag, {share} aller Eintr\xE4ge. Ihr Verlauf belegt {bytes}; der verschwindet erst mit dem n\xE4chtlichen Purge nach der Aufbewahrungszeit.",include_nothing:"Alle aufgezeichneten Entit\xE4ten werden gebraucht. Eine include-Liste spart hier nichts.",include_biggest:"W\xFCrden nicht mehr aufgezeichnet, die meisten Eintr\xE4ge zuerst",include_per_day:"{n} am Tag",include_before:"Bevor du sie \xFCbernimmst",include_note_new:"Neue Entit\xE4ten werden nicht mehr aufgezeichnet, bis du sie in die Liste aufnimmst.",include_note_history:"F\xFCr Entit\xE4ten au\xDFerhalb der Liste wird nichts Neues mehr aufgezeichnet: Verlauf, Logbuch (auch L\xE4ufe von Automationen und Skripten) und Statistiken enden. Was schon aufgezeichnet ist, bleibt bis zum Purge.",include_note_exclude:"Mit einer include-Liste wirken \u201ENicht aufzeichnen\u201C und schlanke Kopien von Storage Manager nicht mehr: Um eine Entit\xE4t nicht mehr aufzuzeichnen, nimm sie aus der Liste.",include_conflict:"Du schlie\xDFt ganze Domains oder Muster aus ({list}). Damit zeichnet Home Assistant alles au\xDFerhalb davon weiter auf, und eine include-Liste holt nur einzelne Entit\xE4ten zur\xFCck. Entferne diese Ausschl\xFCsse zuerst (Recorder-Einstellungen oder dein YAML), wenn du nur eine Liste aufzeichnen willst.",include_copies:"{n} davon sind schlanke Kopien von Storage Manager.",include_note_unknown:"Pr\xFCf die Liste: Was nur \xFCber Templates oder Skripte au\xDFerhalb von Home Assistant genutzt wird, kann Storage Manager nicht sehen.",include_note_where:"F\xFCg den Block in deine configuration.yaml ein (oder erg\xE4nze einen bestehenden recorder-Block) und starte Home Assistant neu. Storage Manager schreibt die Datei nicht.",include_yaml:"YAML mit {n} Entit\xE4ten anzeigen",include_copy:"YAML kopieren",detail_daily:"Eintr\xE4ge pro Tag (letzte {n} Tage)",detail_hours:"Eintr\xE4ge nach Uhrzeit (letzte {n} Tage)",detail_busiest:"Am meisten schreibt sie zwischen {from} und {to} Uhr: {share} der Eintr\xE4ge.",detail_busiest_none:"Keine Stunde sticht heraus: Sie schreibt \xFCber den Tag verteilt.",detail_busiest_few:"Zu wenige Eintr\xE4ge, um eine st\xE4rkste Stunde zu nennen.",detail_attributes:"Gr\xF6\xDFte Attribute ({n} Varianten gespeichert)",detail_attributes_hint:"Jede neue Attribut-Kombination wird einmal gespeichert. H\xE4ufig wechselnde Attribute wie Zeitstempel oder Vorhersagen erzeugen viele Varianten.",detail_usage:"Verwendung",detail_automations:"Automationen",detail_scripts:"Skripte",detail_helper:"Helfer \u201E{title}\u201C ({domain})",detail_dashboard:"Dashboard \u201E{title}\u201C: {card}, {days} Tage",detail_unused:"Keine Verwendung gefunden.",detail_usage_limits:"Erkannt werden Automationen, Skripte, Helfer (UI und YAML), Integrationen, Dashboards, das Energie-Dashboard und w\xF6rtliche Erw\xE4hnungen in YAML-Dateien. Nicht erkennbar: Templates, die IDs zusammensetzen oder \xFCber Bereiche und Labels gehen, und alles au\xDFerhalb von Home Assistant (Node-RED, Grafana, Apps).",detail_saving:"Gibt ca. {bytes} frei.",impact_default:"Verlauf und Logbuch: {days} Tage (globale Einstellung). Die Langzeitstatistik bleibt dauerhaft.",impact_7:"Verlaufsgraph und Logbuch zeigen nur {days} Tage. Die st\xFCndliche Langzeitstatistik bleibt erhalten.",impact_3:"Verlaufsgraph und Logbuch zeigen nur {days} Tage. Die st\xFCndliche Langzeitstatistik bleibt erhalten.",impact_1:"Verlaufsgraph und Logbuch zeigen nur {days} Tag. Die st\xFCndliche Langzeitstatistik bleibt erhalten.",impact_drop:"Nur die letzte Stunde bleibt im Verlauf ({days} Tage). Die Langzeitstatistik bleibt, die Werte werden weiter geschrieben.",impact_excluded:"Nichts wird aufgezeichnet ({days} Tage): kein Verlauf, kein Logbuch, keine Langzeitstatistik. Wirkt nach einem Neustart.",used_cap:"Belegt",low_space_banner:"Nur noch {free} frei. Etwa {reclaim} lassen sich freigeben, {safe} davon sofort mit \u201ESicher aufr\xE4umen\u201C; der Rest liegt in der Datenbank und wird erst durch Neupacken frei.",low_space_banner_db:"Nur noch {free} frei. In der Datenbank-Ansicht siehst du, wo sich k\xFCrzere Aufbewahrung lohnt.",forecast_banner:"Beim aktuellen Wachstum ist der Speicher in etwa {days} Tagen voll.",bk_kpi_local:"Lokal belegt",bk_kpi_count:"Lokale Backups",bk_kpi_deletable:"Nach Plan l\xF6schbar",busy_safety_integrity:"Integrit\xE4tspr\xFCfung der Datenbank",busy_safety_backup:"Backup vor dem L\xF6schen",busy_repack:"Datenbank wird neu gepackt",busy_backups:"Backups werden rotiert",busy_files:"Dateien werden gel\xF6scht",busy_orphans:"Verlauf gel\xF6schter Entit\xE4ten wird entfernt",busy_statistics:"Statistiken werden entfernt",busy_purge:"Alter Verlauf wird bereinigt",busy_docker:"Docker-Images werden aufger\xE4umt",busy_apply:"\xC4nderungen werden \xFCbernommen",busy_analyze:"Datenbank wird analysiert",phase_states:"Zust\xE4nde",phase_state_attributes:"Attribute",phase_statistics:"Statistiken",phase_statistics_short_term:"Kurzzeitstatistiken",phase_events:"Ereignisse",stop:"Abbrechen",analysis_stopped:"Analyse abgebrochen. Die letzte vollst\xE4ndige Analyse bleibt angezeigt.",repack_plan_none:"W\xFCrde {gain} zur\xFCckgeben, passt aber gerade nicht: In der Datei stecken {live} Daten. Normales Packen braucht etwa {need} freien Speicher ({free} frei). Mit der Zwischenkopie im RAM w\xE4ren es {mem_need} Speicher und {ram} freier RAM ({ram_free} frei). Es reicht, {missing} freizumachen (Backups, Docker-Images) \u2013 oder die Daten um {reduce} zu verkleinern, etwa mit den Empfehlungen in der Datenbank-Ansicht.",repack_plan_vacuum:"Gibt {gain} zur\xFCck. Braucht vor\xFCbergehend etwa {need} freien Speicher ({free} frei).",repack_plan_memory:"Gibt {gain} zur\xFCck. Zu wenig Platz f\xFCr das normale Packen, deshalb liegt die Zwischenkopie im Arbeitsspeicher: etwa {need} Speicher und {ram} RAM.",repack_plan_incremental:"Gibt {gain} in kleinen Schritten zur\xFCck und braucht dabei kaum zus\xE4tzlichen Speicher.",repack_convert:"F\xFCr k\xFCnftiges Packen in kleinen Schritten vorbereiten",repack_convert_hint:"Stellt die Datenbank beim Packen auf auto_vacuum=INCREMENTAL um. Danach braucht jedes weitere Packen kaum noch freien Speicher. Home Assistant arbeitet damit unver\xE4ndert.",safety_title:"Vor dem L\xF6schen",safety_space_split_previous:"({work} zum L\xF6schen, {backup} f\xFCr das Backup \u2013 so gro\xDF war das letzte mit Datenbank.)",safety_space_split_file:"({work} zum L\xF6schen, {backup} f\xFCr das Backup \u2013 noch keins zum Vergleich, deshalb die Dateigr\xF6\xDFe.)",safety_backup_not_needed:"Kein Backup n\xF6tig: Home Assistant l\xF6scht diese veralteten Eintr\xE4ge ohnehin jede Nacht.",safety_space_ok:"Freier Speicher gepr\xFCft: {need} n\xF6tig, {free} frei.",safety_space_server:"Platz auf dem Datenbankserver pr\xFCft Storage Manager nicht; das L\xF6schen braucht dort Raum f\xFCr das Transaktionslog.",safety_space_server_only:"Der Platz auf dem Datenbankserver wird nicht gepr\xFCft; das L\xF6schen braucht dort Raum f\xFCr das Transaktionslog.",safety_space_low:"Zu wenig freier Speicher: {need} n\xF6tig, {free} frei. Erst Backups, Dateien oder Docker-Images aufr\xE4umen.",safety_integrity_run:"Die Datenbank wird auf Besch\xE4digungen gepr\xFCft. Das kann bei gro\xDFen Datenbanken einige Minuten dauern.",safety_integrity_cached:"Die Integrit\xE4tspr\xFCfung der letzten Tage war fehlerfrei und wird wiederverwendet.",safety_backup_reuse:"Das Backup \u201E{name}\u201C vom {date} enth\xE4lt die Datenbank und wird als Sicherung genutzt.",safety_backup_create:"Ein Backup von Home Assistant mit Datenbank wird erstellt und gepr\xFCft (Ziel: {agents}).",safety_backup_disabled:"Kein Backup vorher \u2013 in den Optionen ausgeschaltet.",safety_backup_unavailable:"Ein Backup ist nicht m\xF6glich: Es ist kein Backup-Ziel verf\xFCgbar.",blocked_title:"Nichts aus der Datenbank gel\xF6scht",blocked_no_space:"F\xFCr L\xF6schen und Sicherung sind etwa {need} freier Speicher n\xF6tig. R\xE4ume zuerst Backups, Dateien oder Docker-Images auf.",blocked_corrupt:"Die Integrit\xE4tspr\xFCfung hat Sch\xE4den gefunden. Solange die Datenbank besch\xE4digt ist, l\xF6scht Storage Manager nichts daraus.",blocked_integrity_error:"Die Integrit\xE4tspr\xFCfung konnte nicht laufen ({detail}). Ohne Pr\xFCfung l\xF6scht Storage Manager nichts. Bitte sp\xE4ter erneut versuchen.",blocked_backup_unavailable:"Die Backup-Funktion von Home Assistant ist nicht verf\xFCgbar.",blocked_backup_no_location:"Es gibt kein Ziel f\xFCr das Backup.",blocked_backup_failed:"Das Backup vor dem L\xF6schen ist fehlgeschlagen.",blocked_backup_not_verified:"Das Backup wurde erstellt, lie\xDF sich danach aber nicht in der Backup-Liste finden.",blocked_without_backup_hint:"Du kannst ohne Backup fortfahren. Gel\xF6schter Verlauf l\xE4sst sich dann nicht wiederherstellen.",continue_without_backup:"Ohne Backup l\xF6schen",ok:"OK",backup_used:"Sicherung: {name}.",applied_purge_waits:"Einstellungen gespeichert. Das sofortige L\xF6schen wurde angehalten; die n\xE4chtliche Aufbewahrung wendet sie sp\xE4ter an.",integrity_ok:"Integrit\xE4tspr\xFCfung bestanden.",integrity_corrupt:"Die Integrit\xE4tspr\xFCfung hat Sch\xE4den gefunden.",integrity_timeout:"Die Integrit\xE4tspr\xFCfung hat zu lange gedauert und wurde abgebrochen.",integrity_error:"Die Integrit\xE4tspr\xFCfung konnte nicht laufen.",integrity_unsupported:"Die Integrit\xE4tspr\xFCfung gibt es nur f\xFCr SQLite.",integrity_run:"Jetzt pr\xFCfen",health_database:"Zustand der Datenbank",health_backups:"Backup-Schutz",status_ok:"In Ordnung",status_warning:"Pr\xFCfen",status_error:"Problem",check_again:"Erneut pr\xFCfen",attest_emergency_kit:"Erledigt",attest_restore_test:"Heute getestet",attest_undo:"Zur\xFCcknehmen",backup_settings:"Backup-Einstellungen",check_wal:"Write-Ahead-Log",check_wal_ok:"{bytes} \u2013 normal.",check_wal_warning:"{bytes} ({share} der Datenbank). Ein gro\xDFes WAL deutet auf lange Lesevorg\xE4nge hin; nach einem Neustart schrumpft es meist.",check_growth:"Wachstum",check_growth_ok:"{bytes} in 7 Tagen, im \xFCblichen Rahmen.",check_growth_warning:"{bytes} in 7 Tagen ({per_day}/Tag, vorher {before_per_day}/Tag). Etwas zeichnet neuerdings deutlich mehr auf.",check_growth_unknown:"Braucht Analysen \xFCber mindestens eine Woche.",check_integrity:"Integrit\xE4t (SQLite)",check_integrity_ok:"Fehlerfrei gepr\xFCft am {at}.",check_integrity_error:"Besch\xE4digt (gepr\xFCft am {at}). Bis zu einer bestandenen Pr\xFCfung wird nichts aus der Datenbank gel\xF6scht.",check_integrity_info:"Letzte Pr\xFCfung am {at} \u2013 schon l\xE4nger her.",check_integrity_unknown:"Noch nicht gepr\xFCft. Die Pr\xFCfung liest die ganze Datei und kann einige Minuten dauern.",check_statistics:"Statistiken",check_statistics_ok:"Home Assistant meldet keine Probleme mit Langzeitstatistiken.",check_statistics_warning:"Home Assistant meldet {count} Probleme mit Langzeitstatistiken (Entwicklerwerkzeuge \u2192 Statistiken).",check_statistics_unknown:"Konnte nicht abgefragt werden.",check_backup_integration:"Backup-Funktion",check_backup_integration_unknown:"Die Backup-Funktion von Home Assistant ist nicht verf\xFCgbar.",check_schedule:"Automatische Backups",check_schedule_ok:"Eingeplant.",check_schedule_warning:"Keine automatischen Backups eingeplant.",check_newest:"Neuestes Backup mit Datenbank",check_newest_ok:"{date}",check_newest_warning:"{date} \u2013 \xE4lter als erwartet ({hours} Stunden).",check_newest_error:"Es gibt kein Backup mit Datenbank.",check_last_attempt:"Letzter automatischer Versuch",check_last_attempt_ok:"Erfolgreich.",check_last_attempt_error:"Fehlgeschlagen: Der letzte Versuch ist neuer als das letzte erfolgreiche Backup.",check_last_attempt_unknown:"Noch kein automatisches Backup versucht.",check_offsite:"Kopie au\xDFerhalb dieses Ger\xE4ts",check_offsite_ok:"Neueste externe Kopie vom {date}.",check_offsite_warning:"Keine aktuelle Kopie au\xDFerhalb dieses Ger\xE4ts. F\xE4llt die Speicherkarte aus, sind auch die Backups weg.",check_size:"Gr\xF6\xDFe des neuesten Backups",check_size_ok:"{bytes}, \xFCblich.",check_size_warning:"{bytes} statt \xFCblich {typical} \u2013 fehlt etwas oder ist etwas dazugekommen?",check_size_unknown:"Braucht mindestens vier Backups zum Vergleich.",check_encryption:"Verschl\xFCsselung externer Kopien",check_encryption_ok:"Alle externen Ziele sind verschl\xFCsselt.",check_encryption_warning:"Unverschl\xFCsselt: {agents}.",check_encryption_unknown:"Kein externes Backup-Ziel eingerichtet.",repack_nothing:"Keine freien Seiten in der Datei \u2013 Packen w\xFCrde nichts zur\xFCckgeben.",repack_convert_only:"Keine freien Seiten. Packen w\xFCrde jetzt nur das schrittweise Packen f\xFCr sp\xE4ter vorbereiten.",check_database_included:"Datenbank im automatischen Backup",check_database_included_ok:"Enthalten.",check_database_included_info:"Noch keine automatischen Backups geplant; diese Einstellung greift erst mit einem Zeitplan.",check_database_included_warning:"Nicht enthalten \u2013 nach einer Wiederherstellung fehlt der Verlauf.",check_space:"Platz f\xFCr das n\xE4chste Backup",check_space_ok:"{free} frei, {need} empfohlen.",check_space_warning:"Nur {free} frei, empfohlen sind {need}.",check_space_unknown:"Noch kein Backup zum Vergleich.",check_agents:"Backup-Ziele",check_agents_ok:"Alle erreichbar.",check_agents_warning:"Fehler bei: {agents}.",check_emergency_kit:"Notfallpaket gespeichert",check_emergency_kit_ok:"Best\xE4tigt am {date}.",check_emergency_kit_info:"Ohne Notfallpaket lassen sich verschl\xFCsselte Backups nicht \xF6ffnen. Lade es in den Backup-Einstellungen herunter und best\xE4tige hier.",check_restore_test:"Wiederherstellung getestet",check_restore_test_ok:"Zuletzt am {date}.",check_restore_test_info:"Ein Backup ist erst sicher, wenn eine Wiederherstellung einmal geklappt hat, zum Beispiel auf einem Testsystem.",check_restore_test_warning:"Letzter Test am {date} \u2013 l\xE4nger als ein halbes Jahr her.",core_options_banner:"Home Assistant kann die Aufzeichnung jetzt pro Entit\xE4t selbst abschalten. Eine kommende Version von Storage Manager nutzt das statt der Package-Datei.",db_estimated_innodb:"Gr\xF6\xDFen sind kalibriert, aber MariaDB/MySQL meldet Tabellengr\xF6\xDFen nur gesch\xE4tzt.",db_scaled:"Gr\xF6\xDFen sind auf die belegten Bytes der Datei hochgerechnet. Die Aufteilung auf Tabellen bleibt gesch\xE4tzt, weil dieses SQLite keine Tabellengr\xF6\xDFen (dbstat) liefert.",detail_attr_only:"In {n} der letzten {total} Zeilen haben sich nur Attribute ge\xE4ndert, nicht der Zustand.",detail_drivers:"Was neue Zeilen ausl\xF6st",detail_driver:"\xE4ndert sich st\xE4ndig",detail_driver_values:"{share} der Attribute \xB7 \xE4ndert sich in {rate} der Zeilen \xB7 \u2300 {bytes}",detail_drivers_hint:"Ein Attribut, das sich st\xE4ndig \xE4ndert, erzeugt bei jedem Wechsel eine neue Zeile, auch wenn der Zustand gleich bleibt. Abhilfe: k\xFCrzere Aufbewahrung, nicht aufzeichnen, oder in der Quell-Integration das Attribut abschalten.",reason_attribute_updates:"In {attr_only} der Zeilen hat sich nur ein Attribut ge\xE4ndert, nicht der Zustand.",inbox_group_title:"{integration} \xB7 {n} Entit\xE4ten",reason_time:"Uhrzeit- oder Datumssensor \u2013 \xE4ndert sich jede Minute, sein Verlauf hat keinen Nutzen.",reason_time_statistics:"Uhrzeit- oder Datumssensor mit Statistik \u2013 1 Tag Verlauf gen\xFCgt.",reason_power_statistics:"Leistungswert {rate}. Verlauf f\xFCr ein paar Tage gen\xFCgt, die st\xFCndliche Statistik bleibt dauerhaft.",reason_energy_statistics:"Energiez\xE4hler {rate}. Das Energie-Dashboard nutzt nur die Langzeitstatistik, die bleibt.",reason_gps_tracker:"GPS-Tracker: jede Position speichert Koordinaten. Eine Woche reicht f\xFCr die Karte.",reason_fast_presence:"Pr\xE4senz- oder Abstandssensor {rate} \u2013 erzeugt sehr viele Zeilen.",group_reason_noise:"Technische Diagnosewerte (Signal, IP, Uptime \u2026) \u2013 den Verlauf braucht man praktisch nie.",group_reason_noise_statistics:"Technische Werte mit Langzeitstatistik \u2013 1 Tag Verlauf gen\xFCgt, die Statistik bleibt.",group_reason_time:"Uhrzeit- und Datumssensoren \u2013 ihr Verlauf hat keinen Nutzen.",group_reason_time_statistics:"Uhrzeit- und Datumssensoren mit Statistik \u2013 1 Tag Verlauf gen\xFCgt.",group_reason_power_statistics:"Leistungssensoren \u2013 einzeln klein, zusammen gro\xDF. Die st\xFCndliche Statistik bleibt dauerhaft.",group_reason_energy_statistics:"Energiez\xE4hler \u2013 das Energie-Dashboard nutzt nur die Langzeitstatistik, die bleibt.",group_reason_gps_tracker:"GPS-Tracker \u2013 jede Position speichert Koordinaten. Eine Woche reicht f\xFCr die Karte.",group_reason_fast_presence:"Pr\xE4senz- und Abstandssensoren mit sehr vielen Zeilen.",group_reason_attribute_updates:"Sensoren, bei denen sich fast nur Attribute \xE4ndern, nicht der Zustand.",group_reason_attributes:"Sensoren, deren Speicher \xFCberwiegend in Attributen steckt.",group_reason_statistics_kept:"Sehr h\xE4ufige Werte. Die st\xFCndliche Langzeitstatistik bleibt dauerhaft erhalten.",group_reason_frequent:"Sehr h\xE4ufige Werte \u2013 meist reicht ein kurzer Verlauf.",hint_esphome:"Besser an der Quelle: in ESPHome mit \u201Ethrottle_average: 60s\u201C oder \u201Eor: throttle + delta\u201C nur noch sinnvolle Werte senden.",hint_powercalc:"Besser an der Quelle: in den Powercalc-Optionen die Update-Intervalle (energy_update_interval, group_power_update_interval) erh\xF6hen.",hint_shelly:"Besser an der Quelle: in der Shelly-Weboberfl\xE4che das Meldeintervall bzw. die Schwelle f\xFCr Leistungs\xE4nderungen erh\xF6hen.",hint_generic:"Besser an der Quelle: Wenn die Integration ein Abfrage- oder Meldeintervall hat, schreibt ein gr\xF6\xDFeres Intervall weniger Zeilen.",action_recorder_changes:"Recorder-Einstellungen ge\xE4ndert",target_backups:"Backups",target_files:"Dateien",target_orphans:"Verlauf gel\xF6schter Entit\xE4ten",target_statistics:"Statistiken",target_purge:"alter Verlauf",target_repack:"neu gepackt",target_docker:"Docker-Images",history_blocked:"angehalten",history_failed:"mit Fehler abgebrochen",rec_retention:"K\xFCrzere Aufbewahrung f\xFCr {count} Entit\xE4ten",rec_retention_desc:"Empfehlungen nach Sensorart in der Datenbank-Ansicht. Wird beim n\xE4chtlichen Purge frei; die Datei schrumpft erst nach dem Neupacken.",reclaim_retention:"mit k\xFCrzerer Aufbewahrung zus\xE4tzlich {bytes}",kinds_title:"Regeln nach Sensorart",kinds_hint:"Die Regeln \xE4ndern nur die Empfehlungen. Wirksam wird erst, was du \xFCbernimmst und anwendest. Bei \u201ENicht aufzeichnen\u201C behalten Sensoren mit Langzeitstatistik 1 Tag, damit die Statistik weiterl\xE4uft. Verwendung in Dashboards, Helfern und dem Energie-Dashboard wird weiter ber\xFCcksichtigt.",kinds_changed:"{n} angepasst",kinds_saved:"Regel gespeichert \u2013 Empfehlungen aktualisiert.",kind_default:"Standard: {tier}",kind_off:"Keine Empfehlung",kind_none:"Gerade keine passenden Entit\xE4ten.",kind_stats:"Entit\xE4ten: {n} \xB7 {bytes} Verlauf \xB7 Regel spart ca. {saving}",kind_stats_nosave:"Entit\xE4ten: {n} \xB7 {bytes} Verlauf \xB7 gerade nichts zu sparen",kind_noise:"Technische Diagnosewerte",kind_noise_desc:"Signal, IP, Uptime, Firmware und Entit\xE4ten der Kategorie Diagnose.",kind_time:"Uhrzeit und Datum",kind_time_desc:"Uhrzeit-, Datums- und Weltzeitsensoren, die sich jede Minute \xE4ndern.",kind_power:"Leistung (W)",kind_power_desc:"Leistungsmessung \xF6fter als alle 15 Minuten. Die st\xFCndliche Statistik bleibt.",kind_energy:"Energiez\xE4hler (kWh)",kind_energy_desc:"Z\xE4hlerst\xE4nde \xF6fter als alle 15 Minuten. Das Energie-Dashboard nutzt nur die Statistik.",kind_gps:"GPS-Tracker",kind_gps_desc:"Device-Tracker mit GPS, die \xF6fter als alle 30 Minuten eine Position melden.",kind_presence:"Pr\xE4senz und Abstand",kind_presence_desc:"Radar- und Abstandssensoren, die \xF6fter als einmal pro Minute melden.",kind_attribute_updates:"Nur Attribute \xE4ndern sich",kind_attribute_updates_desc:"Mindestens 80 % der Zeilen entstehen durch Attribute, der Zustand bleibt gleich.",kind_attributes:"Gro\xDFe Attribute",kind_attributes_desc:"Der Speicher steckt \xFCberwiegend in Attributen, zum Beispiel Vorhersagen oder Listen.",kind_frequent:"Sehr h\xE4ufige Werte",kind_frequent_desc:"Alle anderen Sensoren mit einem neuen Wert \xF6fter als alle 5 Minuten.",kind_auto:"Neue Sensoren dieser Art automatisch einstellen",kind_auto_since:"Neue Sensoren werden automatisch eingestellt (seit {date})",kinds_auto_hint:"Automatisch gilt nur f\xFCr Sensoren, die nach dem Einschalten neu angelegt werden. Sie bekommen die Regel nach der ersten Analyse, die sie erkennt (t\xE4glich), ohne Mindestgr\xF6\xDFe und ohne sofortiges L\xF6schen. Was du selbst eingestellt oder abgelehnt hast, und Verwendung in Dashboards, Helfern und dem Energie-Dashboard haben Vorrang. Jeder Sensor wird nur einmal automatisch eingestellt; danach kannst du ihn frei \xE4ndern. \u201ENicht aufzeichnen\u201C wirkt erst nach einem Neustart.",action_auto_rules:"Regeln auf neue Sensoren angewendet",tab_settings:"Einstellungen",kinds_link:"Regeln nach Sensorart anpassen",more_options_title:"Weitere Optionen",more_options_hint:"Backup-Rotation, Warnschwellen, Aktualisierungsintervall und Backup vor dem L\xF6schen stehen in den Optionen der Integration.",whatif_title:"Was-w\xE4re-wenn",whatif_less:"Mit {days} Tagen ca. {bytes} weniger",keep_shorter:"Die globale Aufbewahrung sinkt von {from} auf {to} Tage.",keep_shorter_bytes:"Der n\xE4chste n\xE4chtliche Purge von Home Assistant l\xF6scht dann etwa {bytes} Verlauf.",keep_shorter_no_undo:"Das l\xF6scht Home Assistant selbst: Storage Manager sichert diese Zeilen nicht, \u201ER\xFCckg\xE4ngig\u201C gibt es daf\xFCr nicht. Zur\xFCck geht es nur mit einem vollen Backup.",whatif_more:"Mit {days} Tagen ca. {bytes} mehr",whatif_hint:"Gesch\xE4tzt aus der letzten Analyse, verglichen mit heute ({days} Tage): nur der Verlauf der Zust\xE4nde, ohne Ereignisse und Statistiken. Eigene Aufbewahrung pro Entit\xE4t wird ber\xFCcksichtigt. Mehr Tage wachsen mit der heutigen Rate.",check_writers:"Pl\xF6tzliche Vielschreiber",check_writers_ok:"Keine Entit\xE4t schreibt deutlich mehr als \xFCblich.",check_writers_warning:"{count} Entit\xE4ten schreiben mindestens zehnmal so viele Zeilen pro Tag wie \xFCblich (oder als neue Entit\xE4t alle paar Sekunden).",check_writers_unknown:"Braucht eine Analyse.",writer_rate:"{before} \u2192 {now} pro Tag",writer_new:"neu \xB7 {now} pro Tag",writers_ack:"Als normal markieren",writers_acked:"Neue Raten als \xFCblich \xFCbernommen.",rec_debug_logging:"Debug-Logging ist an ({count})",rec_debug_logging_desc:"Aktiv f\xFCr: {sources}. Debug-Logging schreibt sehr viel ins Log, kostet CPU und nutzt Speicherkarten ab. In der Integration \u201EDebug-Logging deaktivieren\u201C w\xE4hlen oder den Eintrag unter logger: entfernen. Die Gr\xF6\xDFe ist die der aktuellen Logdatei, sobald sie sp\xFCrbar ist.",debug_default:"alles (logger default)",detail_statistics_cards:"Statistik-Karten: {titles} (brauchen die Langzeitstatistik)",detail_yaml:"In YAML",detail_dynamic:"M\xF6glicherweise in Templates, die alle Entit\xE4ten dieser Domain lesen: {files}",unused_title:"Statistiken ohne Nutzen",unused_hint:"Home Assistant l\xF6scht Langzeitstatistiken nie von selbst. Diese hier zeigt kein Energie-Dashboard und keine Statistik-Karte an, oder es kommt nichts mehr hinzu. Gel\xF6scht wird nach der Sicherheitskette mit Sicherung; \u201ER\xFCckg\xE4ngig\u201C holt sie zur\xFCck.",unused_noise:"Diagnosewerte mit Statistik ({n})",unused_noise_hint:"Signal, Uptime, CPU und \xC4hnliches. Abschalten entfernt die state_class per customize in der Package-Datei, l\xF6scht die Statistik und r\xE4umt nach dem n\xE4chsten Neustart Reste auf. Der Verlauf bleibt.",unused_time:"Uhrzeit-Sensoren mit Statistik ({n})",unused_time_hint:"Wie bei den Diagnosewerten: state_class entfernen und Statistik l\xF6schen.",unused_disabled:"Deaktivierte Entit\xE4ten ({n})",unused_disabled_hint:"Deaktivierte Entit\xE4ten schreiben nichts mehr, ihre Statistik bleibt aber f\xFCr immer liegen.",unused_stale_import:"Importe ohne neue Daten ({n})",unused_stale_import_hint:"Von Integrationen importierte Statistiken ohne neuen Eintrag seit 90 Tagen, zum Beispiel von entfernten Stromanbietern.",unused_needs_packages:"Braucht einen Packages-Ordner, sonst w\xFCrde die Statistik sofort neu entstehen.",unused_switch_off:"Abschalten und l\xF6schen",unused_delete:"L\xF6schen",unused_last:"letzter Eintrag {date}",unused_off_title:"Abgeschaltet ({n})",unused_off_hint:"F\xFCr diese Entit\xE4ten berechnet Home Assistant keine Statistik mehr. Wieder einschalten wirkt nach einem Neustart; gel\xF6schte Statistik holt nur \u201ER\xFCckg\xE4ngig\u201C zur\xFCck.",unused_on:"wieder einschalten",unused_on_done:"Statistik wird nach dem n\xE4chsten Neustart wieder berechnet.",unused_switch_off_note:"{n} Entit\xE4ten bekommen ihre state_class entfernt (wirkt nach einem Neustart vollst\xE4ndig).",more_n:"\u2026 und {n} weitere",events_hint:"Ausschlie\xDFen stoppt nur neue Ereignisse, vorhandene bleiben bis zum Purge nach der Aufbewahrungszeit. Hier lassen sie sich sofort l\xF6schen, nach der Sicherheitskette mit Backup.",events_excluded:"ausgeschlossen",events_still_recorded:"wird weiter aufgezeichnet",events_still_recorded_hint:"L\xF6schen entfernt nur die vorhandenen Zeilen; neue kommen sofort nach. Zuerst in den Einstellungen ausschlie\xDFen.",events_logbook:"Logbuch",events_delete:"L\xF6schen",events_delete_excluded:"Alle {n} ausgeschlossenen Typen l\xF6schen",events_logbook_note:"Darunter sind Ereignisse, die das Logbuch anzeigt: Diese Eintr\xE4ge verschwinden aus dem Logbuch.",system_log_fire_event:"system_log feuert f\xFCr jeden Logeintrag ein Ereignis (fire_event: true). Das erzeugt die {rows} system_log_event-Zeilen. Abschalten in der YAML unter system_log: (auch in Packages suchen), dann die alten Zeilen hier l\xF6schen.",rec_unused_statistics:"Statistiken ohne Nutzen ({count})",rec_unused_statistics_desc:"Langzeitstatistiken von Diagnosewerten, deaktivierten Entit\xE4ten und alten Importen. Werden nie automatisch gel\xF6scht.",rec_system_log_events:"system_log schreibt jeden Logeintrag als Ereignis",rec_system_log_events_desc:"fire_event ist an: {count} system_log_event-Zeilen. Abschalten und die alten Zeilen in der Datenbank-Ansicht l\xF6schen.",rec_system_log_rows:"Alte system_log_event-Zeilen",rec_system_log_rows_desc:"{count} Zeilen aus einer Zeit, als system_log Ereignisse schrieb. In der Datenbank-Ansicht l\xF6schen.",target_unused_statistics:"Statistiken ohne Nutzen",target_events:"Ereignisse",action_statistics_on:"Statistik wieder eingeschaltet",effect_since_change_data:"Daten in der Datenbank seit {date}: {delta} ({bytes}).",effect_data_soon:"Ab der n\xE4chsten Analyse zeigt die durchgezogene Linie die Daten ohne freie Seiten. K\xFCrzere Aufbewahrung macht Seiten frei, die Datei schrumpft erst beim Neupacken.",effect_legend_data:"Daten",effect_legend_file:"Datei",effect_legend_change:"\xC4nderung",unused_excluded:"Nicht mehr aufgezeichnete Entit\xE4ten ({n})",unused_excluded_hint:"Der Recorder zeichnet diese Entit\xE4ten nicht mehr auf (eigener Ausschluss, YAML-Filter oder Include-Liste). Neue Statistik entsteht keine, die alte bleibt sonst f\xFCr immer.",engine_untested:"{engine}: Analyse, Aufr\xE4umen und R\xFCckg\xE4ngig sind auf SQLite, MariaDB, MySQL und PostgreSQL getestet, auf {engine} nicht. Integrit\xE4tspr\xFCfung und Neupacken mit wenig Speicher gibt es nur f\xFCr SQLite.",engine_sqlite_only:"{engine}: Analyse, Aufr\xE4umen und R\xFCckg\xE4ngig sind auf dieser Datenbank getestet. Integrit\xE4tspr\xFCfung und Neupacken mit wenig Speicher gibt es nur f\xFCr SQLite; neu gepackt wird hier mit der Funktion von Home Assistant.",events_rows:"{n} Zeilen",busy_dead:"Tote Entit\xE4ten werden deaktiviert und ihr Verlauf gel\xF6scht",busy_events:"Ereignisse werden gel\xF6scht",busy_unused_statistics:"Statistiken werden gel\xF6scht",dead_title:"Tote Entit\xE4ten",emergency_title:"Notfall: Die Platte ist fast voll",emergency_intro:"Nur noch {free} von {total} frei. Home Assistant kann so weder Backups noch den n\xE4chtlichen Purge sicher ausf\xFChren. Diese drei Schritte helfen der Reihe nach:",emergency_step1:"1. Erst au\xDFerhalb der Datenbank freigeben",emergency_step1_amount:"Caches, alte Logs und lokale Backup-Kopien, die auch extern liegen: etwa {bytes}, sofort frei.",emergency_step1_none:"Au\xDFerhalb der Datenbank ist gerade nichts Sicheres freizugeben.",emergency_rotation_off:"Lokale Backup-Kopien l\xF6scht nur die Backup-Rotation; sie ist aus (Optionen).",emergency_docker:"Ungenutzte Docker-Images r\xE4umt der Supervisor mit auf.",emergency_step2:"2. Die gr\xF6\xDFten unn\xF6tigen Verursacher in kleinen Schritten l\xF6schen",emergency_step2_amount:"{n} Eintr\xE4ge (Verlauf gel\xF6schter Entit\xE4ten, ausgeschlossene Ereignistypen), etwa {bytes}. Gel\xF6scht wird einer nach dem anderen, ohne Backup.",emergency_step2_none:"In der Datenbank liegt gerade nichts, was niemand mehr braucht.",emergency_step2_button:"Ohne Backup l\xF6schen \u2026",emergency_step3:"3. Den Platz an die Platte zur\xFCckgeben",emergency_step1_preview:"Vorschau f\xFCr Schritt 1: au\xDFerhalb der Datenbank freigeben",emergency_step3_preview:"Vorschau f\xFCr Schritt 3: neu packen",emergency_server:"Die Datenbank liegt auf einem eigenen Server: L\xF6schen dort macht hier keinen Platz frei.",emergency_note:"Schritt 2 macht Platz in der Datenbank, sie w\xE4chst dann nicht weiter. Die Datei wird erst mit Schritt 3 kleiner.",emergency_confirm_title:"Ohne Backup l\xF6schen",emergency_confirm_body:"Gel\xF6scht werden {n} Eintr\xE4ge, etwa {bytes}: der Verlauf von Entit\xE4ten, die es nicht mehr gibt, und Ereignistypen, die du ausgeschlossen hast. Einer nach dem anderen, damit jeder Schritt nur wenig Platz braucht.",emergency_confirm_no_backup:"F\xFCr ein Backup oder \u201ER\xFCckg\xE4ngig\u201C ist kein Platz: Was hier gel\xF6scht wird, kommt nicht wieder.",err_emergency_not_needed:"Es ist wieder genug Platz frei: Bitte normal aufr\xE4umen, mit Backup.",dead_title_n:"Tote Entit\xE4ten ({n})",window_custom:"Eigener Zeitraum",window_from:"Von",window_to:"Bis",window_show:"Anzeigen",window_order:"\u201EVon\u201C muss vor \u201EBis\u201C liegen.",detail_from_analysis:"Gr\xF6\xDFe, Eintr\xE4ge und Takt aus der Analyse ({when}).",detail_no_analysis:"Noch keine Analyse: Gr\xF6\xDFe, Eintr\xE4ge und Takt fehlen.",detail_live:"live",detail_live_hint:"Mit \u201Elive\u201C markierte Werte wurden beim \xD6ffnen direkt aus der Datenbank gelesen.",unused_title_n:"Statistiken ohne Nutzen ({n})",jump_label:"Direkt zu",jump_notes:"{n} Hinweise",jump_notes_one:"1 Hinweis",entities_title:"Entit\xE4ten",events_title_n:"H\xE4ufigste Ereignisse ({n})",jump_health:"Zustand",jump_inbox:"Empfehlungen",jump_entities:"Entit\xE4ten",jump_dead:"Tote Entit\xE4ten",jump_unused:"Statistiken ohne Nutzen",jump_events:"Ereignisse",kpi_size_hint:"Alle Entit\xE4ten nach Gr\xF6\xDFe",kpi_keep_hint:"Recorder-Einstellungen \xF6ffnen",rec_show_list:"Liste",sort_label:"Sortieren",select_all_label:"Alle ausw\xE4hlen",menu_label:"Men\xFC",dead_hint:"Entit\xE4ten, die seit mindestens 7 Tagen nicht verf\xFCgbar sind und in der Zeit keinen echten Wert hatten, oder die ihre Integration gar nicht mehr liefert. Integrationen, die gerade nicht geladen sind, werden nicht mitgez\xE4hlt. Deaktivieren l\xE4sst sich jederzeit r\xFCckg\xE4ngig machen; gel\xF6schten Verlauf holt \u201ER\xFCckg\xE4ngig\u201C im Verlauf der \xDCbersicht zur\xFCck, solange die Sicherung besteht (14 Tage).",dead_kind_gone:"von der Integration nicht mehr geliefert",dead_kind_unavailable:"nicht verf\xFCgbar",dead_kind_yaml:"aus YAML ohne unique_id",dead_since:"letzter Wert {date}",dead_never:"kein Wert seit {date}",dead_select_all:"Alle ausw\xE4hlen",dead_select_none:"Auswahl aufheben",dead_disable:"Deaktivieren ({n})",dead_disable_delete:"Deaktivieren und Verlauf l\xF6schen",dead_blocked_title:"Nicht ausw\xE4hlbar ({n})",dead_blocked_hint:"Diese Entit\xE4ten sind ebenfalls tot, werden aber noch verwendet oder lassen sich nicht deaktivieren. Erst die Verwendung bereinigen.",dead_yaml_hint:"Ohne unique_id gibt es keinen Registry-Eintrag zum Deaktivieren. Die Definition in der YAML-Konfiguration entfernen.",dead_used:"Wird noch verwendet: {list}",dead_used_automations:"Automationen: {n}",dead_used_scripts:"Skripte: {n}",dead_used_helpers:"Helfer: {n}",dead_used_dashboards:"Dashboards: {n}",detail_dashboard_cards:"Angezeigt auf: {titles} (ohne Verlauf)",dead_used_yaml:"Stellen in YAML: {n}",dead_used_energy:"Energie-Dashboard",dead_disabled_title:"Von Storage Manager deaktiviert ({n})",dead_enable:"wieder aktivieren",dead_enable_hint:"Home Assistant l\xE4dt die Integration etwa 30 Sekunden nach dem Aktivieren neu; Entit\xE4ten aus YAML erscheinen erst nach dem Neuladen der YAML oder einem Neustart. Gel\xF6schten Verlauf holt nur \u201ER\xFCckg\xE4ngig\u201C im Verlauf der \xDCbersicht zur\xFCck.",dead_disable_title:"Entit\xE4ten deaktivieren",dead_disable_body:"Deaktivierte Entit\xE4ten werden nicht mehr aktualisiert und nicht mehr aufgezeichnet. Ihr Verlauf bleibt bis zum normalen Purge erhalten. R\xFCckg\xE4ngig in dieser Karte oder unter Einstellungen \u2192 Entit\xE4ten.",dead_disabled_done:"{n} Entit\xE4ten deaktiviert.",dead_enabled_done:"{n} Entit\xE4ten wieder aktiviert.",dead_confirm_note:"Die Entit\xE4ten werden zuerst deaktiviert, dann werden Verlauf und Langzeitstatistik gel\xF6scht.",dead_inactive_note:"{name} nennen nur ausgeschaltete Elemente; wieder eingeschaltet fehlt es ihnen: {names}",rec_dead_entities:"Tote Entit\xE4ten ({count})",rec_dead_entities_desc:"Seit mindestens 7 Tagen ohne Wert und nirgends verwendet. Deaktivieren h\xE4lt die Liste sauber, l\xF6schen gibt den Verlauf frei.",target_dead:"Tote Entit\xE4ten",action_disable_dead:"Tote Entit\xE4ten deaktiviert",action_enable_dead:"Entit\xE4ten wieder aktiviert",tpl_title:"Schlanke Kopie als Template",tpl_hint:"Statt der ganzen Entit\xE4t mit ihren Attributen nur den Zustand aufzeichnen: ein Template-Sensor \xFCbernimmt den Wert, das Original wird nicht mehr aufgezeichnet. Einzelne Attribute, die du im Verlauf brauchst, bekommen eine eigene Entit\xE4t.",tpl_attrs:"Attribute als eigene Entit\xE4t behalten ({n})",tpl_build:"Template erzeugen",tpl_copy:"Kopieren",tpl_direct:"Direkt einrichten",tpl_direct_hint:"Storage Manager kann die Kopie in seine Package-Datei schreiben und das Original nicht mehr aufzeichnen. Du kannst das jederzeit wieder entfernen.",tpl_direct_no_packages:"Direkt einrichten geht, sobald Packages eingerichtet sind (siehe Reparaturen).",tpl_direct_confirm:"Das passiert:",tpl_direct_new:"Neue Entit\xE4ten mit eindeutiger ID in der Package-Datei von Storage Manager: {ids}. Sie erscheinen nach dem Neuladen der Templates.",tpl_direct_original:"{id} wird nach dem n\xE4chsten Neustart nicht mehr aufgezeichnet. Automationen k\xF6nnen sie weiter nutzen, der aktuelle Zustand bleibt.",tpl_direct_keep:"Es wird nichts gel\xF6scht: Der bisherige Verlauf bleibt bis zum Purge nach der Aufbewahrungszeit.",tpl_direct_yaml:"YAML anzeigen",tpl_direct_done:"Eingerichtet: {ids}. Das Original wird nach dem n\xE4chsten Neustart nicht mehr aufgezeichnet.",tpl_direct_done_restart:"Eingerichtet. {ids} erscheinen nach dem n\xE4chsten Neustart, dann wird auch das Original nicht mehr aufgezeichnet.",tpl_set_up:"Eingerichtet am {date}: {ids}.",tpl_set_up_hint:"Die Kopie steht in der Package-Datei von Storage Manager. Das Original wird ab dem ersten Neustart nach dem Einrichten nicht mehr aufgezeichnet.",err_include_in_use:"Du nutzt eine include-Liste f\xFCr den Recorder. Damit wirkt der Ausschluss des Originals nicht, und die Kopie w\xFCrde nur aufgezeichnet, wenn du sie in die Liste aufnimmst. Kopiere das YAML stattdessen.",err_template_invalid:"Home Assistant hat die Kopie nicht angelegt. Storage Manager hat alles zur\xFCckgenommen; das Original wird weiter aufgezeichnet. Details stehen im Log.",tpl_remove:"Kopie entfernen",tpl_remove_confirm:"{ids} werden aus der Package-Datei entfernt, und {id} wird nach dem n\xE4chsten Neustart wieder aufgezeichnet. Der Verlauf der Kopie bleibt bis zum Purge.",tpl_removed:"Kopie entfernt.",tpl_remove_confirm_kept:"{ids} werden aus der Package-Datei entfernt. {id} war schon vorher ausgeschlossen und bleibt es. Der Verlauf der Kopie bleibt bis zum Purge.",tpl_direct_done_now:"Eingerichtet: {ids}.",action_lean_template:"Schlanke Kopie eingerichtet oder entfernt",err_packages_missing:"Daf\xFCr m\xFCssen Packages eingerichtet sein. Die Reparaturmeldung zeigt die Zeilen dazu.",err_template_exists:"F\xFCr diese Entit\xE4t ist schon eine schlanke Kopie eingerichtet, oder eine andere Kopie nutzt dieselbe ID.",err_template_unknown:"F\xFCr diese Entit\xE4t ist keine schlanke Kopie eingerichtet.",tpl_copied:"In die Zwischenablage kopiert.",tpl_copy_failed:"Kopieren nicht m\xF6glich, bitte den Text markieren.",tpl_step_add:"In die configuration.yaml einf\xFCgen (ein vorhandenes template: zusammenf\xFChren).",tpl_step_add_packages:"Als eigene Datei in den Packages-Ordner legen oder in die configuration.yaml einf\xFCgen.",tpl_step_reload:"Unter Entwicklerwerkzeuge \u2192 YAML \u201ETemplate-Entit\xE4ten\u201C neu laden (bei einer neuen Package-Datei neu starten).",tpl_step_new:"Neue Entit\xE4ten: {ids}",tpl_step_switch:"Diese Stellen lesen den Verlauf des Originals und sollten auf die neue Entit\xE4t umgestellt werden:",tpl_switch_statistics:"Statistik-Karte in \u201E{title}\u201C",tpl_step_drop:"Das Original unten auf \u201ENicht aufzeichnen\u201C stellen. Automationen k\xF6nnen das Original weiter nutzen, sie brauchen nur den aktuellen Zustand.",tpl_taken:"Es gibt schon Entit\xE4ten mit diesen IDs: {ids}. Home Assistant h\xE4ngt dann _2 an; den Namen im YAML anpassen.",raw_title:"Gespeicherte Daten",raw_hint:"Die Rohzeilen in der Datenbank, neueste zuerst.",raw_states:"Zust\xE4nde",raw_statistics:"Statistik (Stunde)",raw_statistics_short_term:"Statistik (5 Minuten)",raw_empty:"Keine Zeilen gespeichert.",raw_attributes:"Attribute ({bytes})",raw_start:"Beginn",raw_more:"\xC4ltere laden",window_hint:"Im Diagramm einen Zeitraum ziehen, um zu sehen, wer dort geschrieben hat.",window_24h:"Letzte 24 h",window_7d:"Letzte 7 Tage",window_title:"Geschrieben von {from} bis {to}",window_close:"Schlie\xDFen",window_partial:"\xC4ltere Daten sind schon gel\xF6scht: vollst\xE4ndig erst ab {date}.",window_none:"In diesem Zeitraum wurde nichts geschrieben.",window_rows:"{n} Zeilen",window_rows_one:"1 Zeile",facet_integration:"Integration",facet_device:"Ger\xE4t",facet_used:"Verwendung",facet_used_yes:"Verwendet",facet_used_no:"Nicht verwendet",facet_used_dynamic:"Nur dynamisch",facet_used_disabled:"Deaktiviert, aber verwendet",lost_waiting:"Die Verbindung zu Home Assistant ist abgebrochen. Storage Manager wartet, bis sie wieder steht und die Aktion fertig ist.",err_lost_ran:"Die Verbindung brach w\xE4hrend der Aktion ab, die Aktion ist aber gelaufen: {action}. Ergebnis im Verlauf, die Ansicht ist neu geladen.",err_lost_unknown:"Die Verbindung brach ab, bevor die Antwort kam, und im Verlauf steht kein Eintrag zu dieser Aktion. Die Ansicht ist neu geladen: pr\xFCfe, ob die \xC4nderung angekommen ist.",err_lost_interrupted:"Die Verbindung brach ab und Home Assistant startete neu, w\xE4hrend die Aktion lief: {action} wurde abgebrochen. Der Verlauf f\xFChrt sie als unterbrochen; pr\xFCfe, was sie ge\xE4ndert hat, und starte sie bei Bedarf erneut.",tag_disabled:"deaktiviert",disabled_used_hint:"In Home Assistant deaktiviert, aber eine eingeschaltete Automation, ein Skript, ein Helfer, ein Dashboard oder eine YAML-Datei nennt die Entit\xE4t noch. Dort fehlt sie jetzt.",disabled_used_banner:"{n} deaktivierte Entit\xE4ten werden noch verwendet: Eingeschaltete Automationen, Skripte, Helfer, Dashboards oder YAML-Dateien nennen sie.",disabled_used_banner_one:"Eine deaktivierte Entit\xE4t wird noch verwendet: Eine eingeschaltete Automation, ein Skript, ein Helfer, ein Dashboard oder eine YAML-Datei nennt sie.",disabled_used_show:"Anzeigen",detail_inactive:"Nur in Ausgeschaltetem, z\xE4hlt nicht als Verwendung: {names}",inactive_automation:"Automation {name} (aus)",inactive_script:"Skript {name} (deaktiviert)",inactive_helper:"{title} ({domain}, deaktiviert)",facet_defined:"Definiert in",facet_defined_ui:"UI",facet_defined_yaml:"YAML",facet_defined_yaml_no_id:"YAML ohne unique_id",facet_defined_gone:"Nicht mehr vorhanden",facet_age:"Zuletzt geschrieben",facet_age_7:"\xC4lter als 7 Tage",facet_age_30:"\xC4lter als 30 Tage",facet_age_180:"\xC4lter als 6 Monate",facet_clear:"Filter zur\xFCcksetzen ({n})",facet_matches:"{n} Treffer",facet_matches_one:"1 Treffer",select_matching:"Alle {n} Treffer ausw\xE4hlen",select_matching_one:"Den 1 Treffer ausw\xE4hlen",treemap_label:"Speicher nach Integration",treemap_hint:"Auf eine Fl\xE4che tippen, um die Entit\xE4ten dieser Integration zu sehen.",group_list:"Als Liste",facet_more:"Weitere Filter",facet_less:"Weniger Filter",window_entities:"Entit\xE4ten",window_events:"Ereignisse",growth_causes:"Wer schreibt so viel?",low_space_banner_nosafe:"Nur noch {free} frei. Etwa {reclaim} lassen sich freigeben, aber nichts davon sofort: Es liegt in der Datenbank und wird erst durch Neupacken frei.",action_lean_template_on:"Schlanke Kopie eingerichtet: {name}",action_lean_template_off:"Schlanke Kopie entfernt: {name}",post_disable_tag:"danach ausgefallen: {n}",post_disable_text:"Seit dem Deaktivieren von {disabled} ({integration}) ohne Wert: {failed}",post_disable_hint:"Ein Hinweis, kein Beweis: Vielleicht h\xE4ngen sie am selben Ger\xE4t oder an derselben Verbindung. Geh\xF6ren sie nicht zusammen, schlie\xDFt \u201EPasst so\u201C den Hinweis.",post_disable_enable:"Wieder aktivieren",post_disable_dismiss:"Passt so",post_disable_dismissed:"Hinweis geschlossen.",busy_watch_enable:"Entit\xE4ten werden wieder aktiviert",busy_watch_dismiss:"Hinweis wird geschlossen",writer_handle:"Einstellen",checks_more:"Weitere Pr\xFCfungen ohne Befund: {n}",backup_now:"Jetzt sichern",backup_now_body:"Home Assistant erstellt jetzt ein Backup mit den Einstellungen der automatischen Backups (Inhalt und Speicherorte). Das dauert einige Minuten und braucht vor\xFCbergehend Platz in der Gr\xF6\xDFe eines Backups.",backup_now_started:"Backup gestartet. Es erscheint unter Einstellungen \u2192 System \u2192 Backups.",backup_set_schedule:"Zeitplan einrichten",backup_open_settings:"Einstellungen \xF6ffnen",backup_add_location:"Speicherort hinzuf\xFCgen",backup_open_locations:"Speicherorte \xF6ffnen",bk_rotation_enable:"Rotation einschalten",jump_switched_off:"Ausgeschaltet",switched_off_title_n:"Ausgeschaltet und unbenutzt ({n})",switched_off_hint:"Helfer, Automationen, Skripte und Szenen, die seit mindestens 30 Tagen aus sind und die nichts Eingeschaltetes verwendet. Storage Manager l\xF6scht keine Konfiguration: L\xF6sche sie in Home Assistant, wenn du sie nicht mehr brauchst.",switched_off_kind_automation:"Automation",switched_off_kind_script:"Skript",switched_off_kind_scene:"Szene",switched_off_kind_helper:"Helfer",switched_off_disabled:"deaktiviert seit {date}",switched_off_off:"aus, nicht gelaufen seit {date}",switched_off_open:"In Home Assistant \xF6ffnen",switched_off_after:"Nach dem L\xF6schen in Home Assistant gilt ihr Verlauf als verwaist und geht mit \u201EVerlauf l\xF6schen\u201C bei den verwaisten Entit\xE4ten.",rec_switched_off:"Ausgeschaltet und unbenutzt ({count})",rec_switched_off_desc:"Helfer, Automationen, Skripte und Szenen, seit mindestens 30 Tagen aus und nirgends verwendet. L\xF6schen geht in Home Assistant.",orphan_delete:"Verlauf l\xF6schen",top_orphans:"Verwaiste Entit\xE4ten: {n}",top_orphans_hint:"Es gibt sie in Home Assistant nicht mehr; nur ihr Verlauf ist noch da.",kind_recs:"Empfehlungen ansehen ({n})",facet_kind:"Sensorart",whatif_pick:"Diesen Wert ins Feld \xFCbernehmen"},xe={title:"Storage Manager",tab_overview:"Overview",tab_database:"Database",tab_backups:"Backups",tab_files:"Files",refresh:"Refresh",loading:"Loading \u2026",free:"free",of:"of",used:"used",disk:"Disk",growth_none:"No measurable growth in the last 7 days.",growth_unknown:"Forecast available after about 12 hours of samples.",growth_full:"Growing {growth}/day \u2013 full in about {days} days.",growth_ok:"Growing {growth}/day.",reclaim_title:"Biggest savings",reclaim_total:"Reclaimable: {bytes}, {safe} of it right away with Safe cleanup",reclaim_total_nosafe:"Reclaimable: {bytes}",reclaim_none:"Nothing worth cleaning right now. Well kept!",value_unavailable:"n/a",reclaim_unknown:"Not known yet: {parts}.",reclaim_pending:"Nothing to clean among what is known so far; the rest follows once it has been measured.",part_backups:"local backups (the backup integration is not loaded)",part_files:"caches and old logs (not scanned yet)",part_orphans:"history of deleted entities (needs an analysis)",part_repack:"free pages in the database (needs an analysis)",safe_cleanup:"Safe cleanup",preview:"Preview",free_now:"Free now",open:"Open",rec_backups:"Local backups outside the rotation",rec_backups_desc:"{count} local copies also exist elsewhere and fall outside your retention schedule.",rec_backups_rotation_off:"Backup rotation is off",rec_backups_rotation_off_desc:"{count} local copies would be expendable. Enable rotation in the options.",rec_backups_offsite:"Backups only stored locally",rec_backups_offsite_desc:"{count} backups exist only on this device \u2013 set up an off-site backup location.",rec_files:"Caches and old logs",rec_files_desc:"Files Home Assistant recreates when needed.",rec_orphans:"History of deleted entities",rec_orphans_desc:"{count} entities no longer exist but their history is still stored.",rec_statistics:"Statistics of deleted entities",rec_statistics_desc:"{count} long-term statistics without an entity.",rec_repack:"Repack the database",rec_repack_desc:"Returns free pages inside the database file to the file system.",rec_top_entities:"{count} entities = {share} of the database",rec_top_entities_desc:"Shorter retention pays off most here.",breakdown_title:"Storage breakdown",breakdown_unavailable:"The breakdown by area is only provided by the Supervisor (Home Assistant OS / Supervised).",cat_system:"System",cat_homeassistant:"Home Assistant",cat_apps_data:"Add-on data",addons_title:"Add-ons",addons_total:"{bytes} in {n} add-ons",addons_hint:"Each add-on's data and configuration folders, as the Supervisor reports them. The Supervisor counts the add-on's image as system, not here.",addons_unmeasured:"The Supervisor gave no sizes per add-on. The list only shows which add-ons are installed.",addons_split:"Data {data} \xB7 Configuration {config}",addons_stopped:"Stopped add-ons take {bytes}. If you no longer need one, uninstalling it frees the space.",addons_state_stopped:"stopped",addons_state_other:"{state}",addons_leftovers:"Folders without an installed add-on",addons_leftovers_hint:"These folders belong to no installed add-on, usually one that was removed. Storage Manager doesn't delete them. Check whether you still need them.",addons_all:"All add-ons ({n})",cat_apps_config:"Add-on configuration",cat_media:"Media",cat_share:"Share",cat_backup:"Backups",cat_ssl:"SSL",cat_free:"Free",history_title:"History",history_empty:"Nothing cleaned yet.",history_total:"Freed in total: {bytes}",action_cleanup:"Cleanup",action_purge_entities:"History purged",action_retention:"Retention by tier",action_statistics_age:"Long-term statistics by age",db_size:"Database",db_engine:"Engine",db_keep:"Global retention",days:"{n} days",db_analysis:"Analysis",db_analysis_never:"never",db_analysis_running:"Analysis running \u2026",analyze:"Analyze",db_estimated:"Sizes are estimates based on rows and attributes.",db_calibrated:"Sizes are calibrated with the real table sizes.",search:"Search \u2026",all_domains:"All domains",filter_changed:"Changed only",filter_orphans:"Orphans only",sort_size:"Size",sort_rate:"Rows/24 h",sort_name:"Name",col_entity:"Entity",col_size:"Size",col_rate:"24 h",col_rows:"Rows",col_retention:"Retention",tier_default:"Default ({days} days)",tier_7:"7 days",tier_3:"3 days",tier_1:"1 day",tier_drop:"Last hour only",tier_excluded:"Don't record",tier_excluded_needs_packages:"Don't record (needs packages)",excluded_by_yaml:"Excluded in YAML",orphan:"orphaned",show_more:"Show {n} more",selected:"{n} selected",set_for_selection:"Retention for selection",clear_selection:"Clear selection",draft:"{n} changes",draft_one:"1 change",draft_estimate:"about {bytes} freed after applying",discard:"Discard",apply:"Apply",applied:"Changes applied.",restart_banner:"Changed exclusions ({n}) take effect after a restart.",restart:"Restart",restart_confirm:"Restart Home Assistant now?",packages_banner:"\u201CDon't record\u201D needs a packages folder. The repair issue shows the line to add to configuration.yaml.",packages_open:"Open repairs",gui_recorder_banner:"GUI Recorder is installed. Its exclusions can be imported.",gui_recorder_import:"Import",gui_recorder_done:"{n} exclusions imported. Afterwards remove \u201Crecorder: !include gui_recorder.yaml\u201D and uninstall GUI Recorder.",yaml_filters:"Existing YAML filters stay untouched and are respected.",yaml_include_warning:"Your recorder uses an include list. Only entities listed there are recorded.",events_title:"Most frequent events",analysis_needed:"Run an analysis first to see sizes per entity.",bk_local:"Local",bk_count:"{n} backups",bk_rotation_on:"Rotation on",bk_rotation_off:"Rotation off (enable in the options)",bk_schedule:"Keep {d} daily, {w} weekly, {m} monthly",bk_offsite_required:"Local copies are only deleted when the backup also exists elsewhere.",bk_unavailable:"The backup integration is not loaded.",bk_none:"No local backups.",bk_apply:"Apply rotation now",bk_reason_newest:"Newest",bk_reason_daily:"Daily",bk_reason_weekly:"Weekly",bk_reason_monthly:"Monthly",bk_reason_only_local:"Only stored locally",bk_reason_unknown_date:"Unknown date",bk_reason_rotated:"Delete local copy",col_backup:"Backup",col_locations:"Locations",col_action:"Plan",files_hogs:"Files that can be cleaned",files_none:"No known space hogs found.",files_large:"Large files in the config folder",files_large_hint:"For information only \u2013 these files are never deleted automatically.",safety_safe:"safe",safety_review:"review",hog_esphome_build:"ESPHome build cache",hog_tts_cache:"Text-to-speech cache",hog_rotated_logs:"Old log files",hog_corrupt_databases:"Corrupt database copies",hog_zigbee2mqtt_logs:"Zigbee2MQTT logs",hog_core_dumps:"Crash dumps",typed_confirm:"This affects {n} entities. Type the number {n} to confirm:",apply_summary:"Apply {n} changes:",apply_summary_one:"Apply 1 change:",apply_more:"and {n} more",plan_expired:"The preview has expired. Please open it again; nothing was deleted.",err_plan_expired:"The preview has expired. Please open it again; nothing was deleted.",err_schema_unknown:"This recorder database has a schema Storage Manager does not know. Functions with their own queries are off until an update.",blocked_schema_unknown:"The recorder database lacks what Storage Manager needs to delete ({detail}). Nothing is deleted here until Storage Manager is updated.",schema_banner:"The recorder database (schema {version}) does not match this version of Storage Manager. The analysis, cleanups in the database and the limit for long-term statistics are off; nothing has been changed.",schema_banner_error:"The schema of the recorder database could not be checked ({error}). Storage Manager tries again with every update; until then the analysis, cleanups in the database and the limit for long-term statistics are off.",apply_deletes:"Shortened right away for {n} entities: about {bytes}.",apply_deletes_one:"Shortened right away for 1 entity: about {bytes}.",apply_no_delete:"Nothing is deleted, only the settings change.",apply_many:"The changes affect {n} entities.",action_interrupted:"Interrupted (restart)",stats_ret_title:"Keep long-term statistics",stats_ret_hint:"Home Assistant keeps the hourly long-term statistics forever. Set the age from which they are deleted, with a separate limit for the energy dashboard. Statistics cards and the energy dashboard then show no older periods. The history (states) is not affected.",stats_ret_other:"All statistics except energy",stats_ret_energy:"Energy dashboard statistics",stats_ret_forever:"Forever",stats_ret_years:"{n} years",stats_ret_year:"1 year",stats_ret_months:"{n} months",stats_ret_kept:"Kept completely.",stats_ret_frees:"To delete: {rows} rows (about {bytes}), the oldest from {date}. Statistics affected: {n}.",stats_ret_frees_one:"To delete: 1 row (about {bytes}) from {date}. Statistics affected: {n}.",stats_ret_nothing_older:"Nothing older than this limit right now.",stats_ret_active:"Applied every night: rows that pass the limit are deleted.",stats_ret_off:"No limit \u2013 everything stays.",stats_ret_pending:"Not applied yet. The nightly run only deletes after you applied once with preview and backup.",stats_ret_apply:"Save and apply now",stats_ret_saved:"Saved.",stats_ret_preview_other:"Statistics: {rows} rows before {date} (about {bytes}), affected: {n}",stats_ret_preview_energy:"Energy dashboard: {rows} rows before {date} (about {bytes}), affected: {n}",stats_ret_nothing:"Nothing older than the limits right now.",target_statistics_age:"old long-term statistics",busy_statistics_age:"Deleting old long-term statistics",action_statistics_retention:"Long-term statistics retention changed",explorer_title:"Explore folders",explorer_config:"Config folder",explorer_hint:"Shows what takes the space in a folder. Read-only: nothing is deleted here. Symbolic links are skipped, files with several hard links are counted once. The last scan of each folder is kept across restarts; more folders can be added in the options.",explorer_scanning:"Reading the folder \u2026",explorer_scanning_n:"{path}: {n} entries so far",explorer_cancel:"Cancel",explorer_cancelled:"Cancelled after {n} entries \u2013 values are incomplete.",explorer_rest:"Rest",explorer_summary:"{size} in {files} files \xB7 read {date}",explorer_partial:"Stopped at the limit after {n} entries \u2013 values are incomplete.",explorer_warnings:"{n} folders not readable",explorer_rescan:"read again",explorer_empty:"Empty.",explorer_more:"{n} more folders ({size})",explorer_own:"Files directly in this folder",explorer_largest:"Largest files below",safety_backup_undo:"The affected rows are saved first (about {undo} of space); the history in the overview then offers Undo.",safety_backup_undo_fallback:" If that is not possible, a full backup is created instead.",busy_undo_export:"Saving the affected rows",busy_undo:"Bringing deleted rows back",action_undo:"Undone",undo_button:"Undo",undo_done_at:"brought back",undo_expired:"backup expired",undo_saved:"Undo is available in the history.",undo_title:"Undo cleanup",undo_body:"The rows deleted by the cleanup on {date} come back:",undo_rows_states:"{n} states in the history",undo_rows_states_one:"1 state in the history",undo_rows_statistics:"{n} statistics rows",undo_rows_statistics_one:"1 statistics row",undo_rows_events:"{n} events",undo_rows_events_one:"1 event",undo_enable:"Entities that were disabled are enabled again: {n}.",undo_statistics_on:"Statistics that were switched off are switched back on: {n} (takes effect after a restart).",undo_retention:"Retention goes back to what it was for {n} entities, so the next run does not delete the rows again.",undo_retention_one:"Retention goes back to what it was for 1 entity, so the next run does not delete the rows again.",undo_include:"Recorded again: {n} entities (takes effect after a restart).",undo_include_one:"Recorded again: 1 entity (takes effect after a restart).",undo_statistics_limits:"The long-term statistics limit stays set but is applied every night only after the next confirmed run.",undo_again:"This cleanup was undone before. Rows that exist are skipped.",undo_note:"What was recorded since stays. Rows that exist already are skipped.",undo_confirm:"Bring back",undo_success:"{n} rows brought back.",undo_error_missing:"The backup file no longer exists.",undo_error_incomplete:"The backup file is incomplete and is not used.",undo_error_damaged:"The backup file is damaged.",undo_error_format:"The backup file comes from another version of Storage Manager.",undo_error_schema:"The backup no longer fits the database: columns are missing ({missing}). Only the full backup can bring the rows back.",undo_schema_changed:"The backup comes from an older database schema. Columns were matched; what no longer exists is left out.",undo_error_no_space:"Not enough free space to bring the rows back (about {need} needed).",undo_error_unknown:"Unknown backup.",hog_undo_files:"Backups for Undo",delete:"Delete",maintenance:"Maintenance",docker_title:"Unused Docker images",docker_desc:"Lets the Supervisor remove unused images, containers and build leftovers. Takes a few minutes.",repack_title:"Repack the database",repack_desc:"Returns free pages of the database file. Needs about as much free space as the database size.",repack_impossible:"Not enough free space to repack.",run:"Run",confirm_title:"Confirm",confirm_cleanup:"The following will be removed:",confirm_total:"About {bytes} in total",cancel:"Cancel",done_freed:"{bytes} freed.",done:"Done.",error:"Error: {msg}",busy:"Running: {what} \u2026",unknown:"unknown",never:"never",just_now:"just now",ago:"{t} ago",not_admin:"Administrators only.",options:"Options",obsolete:"{n} outdated rows (older than {days} days, about {bytes}) are waiting for the nightly purge.",obsolete_purge:"Purge now",settings_title:"Recorder settings",settings_hint:"Global retention, commit interval and exclude filters for domains, patterns and events.",settings_restart_hint:"Changes go into the package file and take effect after a restart. Settings from your own YAML stay untouched.",settings_global:"Global",settings_filters:"Don't record",settings_save:"Save",settings_saved:"Saved \u2013 takes effect after a restart.",setting_purge_keep_days:"Retention",setting_purge_keep_days_hint:"How many days of history Home Assistant keeps (default 10).",setting_commit_interval:"Commit interval",setting_commit_interval_hint:"Seconds between writes. Higher values spare SD cards (default 5).",setting_auto_purge:"Nightly purge",setting_auto_purge_hint:"Deletes data older than the retention every night at 04:12.",setting_auto_repack:"Repack automatically",setting_auto_repack_hint:"Repacks the database every second Sunday after the purge.",setting_locked:"Set in your configuration.yaml \u2013 change it there.",unit_days:"days",unit_seconds:"s",filter_domains:"Domains",filter_domains_placeholder:"e.g. media_player \u2013 Enter",filter_domains_hint:"No entity of these domains is recorded.",filter_entity_globs:"Patterns",filter_entity_globs_placeholder:"e.g. sensor.*_rssi \u2013 Enter",filter_entity_globs_hint:"Wildcards * and ? as in the recorder configuration.",filter_event_types:"Events",filter_event_types_placeholder:"e.g. call_service \u2013 Enter",filter_event_types_hint:"Event types that are not stored.",remove:"Remove",orphans_badge:"{n} orphaned",orphans_text:"{n} exclusions no longer match anything that exists.",orphans_remove:"Clean up",orphans_removed:"Removed {n} orphaned exclusions.",rate_seconds:"every {n} s",rate_minutes:"every {n} min",rate_per_day:"{n}\xD7 per day",reason_noise:"Technical diagnostic value \u2013 its history is practically never needed.",reason_noise_statistics:"Technical value with long-term statistics \u2013 1 day of history is enough, the statistics stay.",reason_attributes:"{share} of the space is used by attributes, not by the state.",reason_statistics_kept:"New value {rate}. The hourly long-term statistics are kept permanently.",reason_frequent:"New value {rate} \u2013 a short history is usually enough.",reason_energy:"Used by the energy dashboard \u2013 recording stays, only the history gets shorter.",reason_conflict_dashboard:"A dashboard shows {days} days of history \u2013 the current retention is shorter.",reason_conflict_energy:"Used by the energy dashboard \u2013 without recording it misses data.",reason_conflict_history_reader:"A helper reads this entity's history \u2013 it should not be shortened.",protected_history_reader:"History is read by a helper",protected_dashboard:"A dashboard needs the full history",note_automation:"In {n} automations/scripts",note_automation_hint:"Automations use the live state \u2013 they do not need the history.",note_dashboard:"Dashboard: {days} days",note_energy:"Energy dashboard",note_statistics:"Long-term statistics",note_statistics_hint:"Hourly mean, min and max values are kept regardless of the retention.",note_diagnostic:"Diagnostic",inbox_title:"Recommendations",inbox_summary:"{n} recommendations \xB7 about {bytes}",inbox_empty:"No recommendations \u2013 the database is well tuned.",inbox_hint:"Accepted recommendations go into the draft and take effect with \u201CApply\u201D.",inbox_show_dismissed:"Show dismissed again ({n})",inbox_accept_all:"Accept all ({n})",inbox_in_draft:"In draft",inbox_dismiss:"Dismiss",inbox_accept:"Accept",effect_title:"Effect",effect_waiting:"After the next analysis you will see here what your changes achieved.",effect_since_change:"File since {date}: {delta} ({bytes}).",effect_no_changes:"No changes yet \u2013 the chart shows the normal development.",effect_need_samples:"The chart builds up with every analysis (daily and after each change).",view_top:"Top causes",view_groups:"By integration",view_all:"All",view_total:"{n} entities \xB7 {bytes}",top_hint:"These {n} entities make up {share} of the database.",top_rest:"{n} more entities = {bytes} ({share}) \u2013 nothing to do here.",top_show_all:"Show all",group_count:"entities: {n}",group_accept:"Accept all ({n} \xB7 {bytes})",filter_advice:"With recommendation",suggested:"Suggested: {tier}",detail_rate:"Frequency",include_title:"Record only what you use",include_hint:"Instead of excluding entity after entity, the recorder can record only a list of entities (include). Storage Manager works out what that would mean for you. It doesn't change anything.",include_calc:"Calculate",include_working:"Calculating \u2026",include_recalc:"Calculate again",include_already:"You already use an include list. This shows what it would look like when built from the entities you use.",include_summary:"{n} of {total} recorded entities would be recorded.",include_reasons:"{used} are used, {statistics} have long-term statistics, and for {unknown} the use is unclear (templates over whole domains), so they stay to be safe.",include_reasons_known:"{used} are used, {statistics} have long-term statistics.",include_more:"\u2026 and {n} more.",include_keep_statistics:"Keep entities with long-term statistics (without recording, no new statistics are compiled)",include_dropped:"The other {n} write {rows} rows a day today, {share} of all rows. Their history takes {bytes}; it goes only with the nightly purge after the retention period.",include_nothing:"Every recorded entity is needed. An include list saves nothing here.",include_biggest:"Would no longer be recorded, most rows first",include_per_day:"{n} a day",include_before:"Before you use it",include_note_new:"New entities are not recorded until you add them to the list.",include_note_history:"For entities outside the list, nothing new is recorded: history, logbook (also automation and script runs) and statistics stop. What is recorded so far stays until the purge.",include_note_exclude:"With an include list, Storage Manager's Don't record and lean copies no longer work: to stop recording an entity, take it out of the list.",include_conflict:"You exclude whole domains or patterns ({list}). With those, Home Assistant keeps recording everything outside them, and an include list only lets single entities back in. Remove those exclusions first (recorder settings or your YAML) if you want to record only a list.",include_copies:"{n} of them are Storage Manager's lean copies.",include_note_unknown:"Check the list: Storage Manager can't see use in templates or scripts outside Home Assistant.",include_note_where:"Add the block to your configuration.yaml (or merge it into an existing recorder block) and restart Home Assistant. Storage Manager doesn't write the file.",include_yaml:"Show the YAML with {n} entities",include_copy:"Copy YAML",detail_daily:"Rows per day (last {n} days)",detail_hours:"Rows by time of day (last {n} days)",detail_busiest:"It writes most between {from} and {to}: {share} of the rows.",detail_busiest_none:"No hour stands out: it writes throughout the day.",detail_busiest_few:"Too few rows to name a busiest hour.",detail_attributes:"Largest attributes ({n} variants stored)",detail_attributes_hint:"Every new attribute combination is stored once. Frequently changing attributes such as timestamps or forecasts create many variants.",detail_usage:"Usage",detail_automations:"Automations",detail_scripts:"Scripts",detail_helper:"Helper \u201C{title}\u201D ({domain})",detail_dashboard:"Dashboard \u201C{title}\u201D: {card}, {days} days",detail_unused:"No usage found.",detail_usage_limits:"Detected: automations, scripts, helpers (UI and YAML), integrations, dashboards, the energy dashboard and literal mentions in YAML files. Not detectable: templates that build ids or go through areas and labels, and anything outside Home Assistant (Node-RED, Grafana, apps).",detail_saving:"Frees about {bytes}.",impact_default:"History and logbook: {days} days (global setting). Long-term statistics are kept permanently.",impact_7:"History graph and logbook show only {days} days. Hourly long-term statistics are kept.",impact_3:"History graph and logbook show only {days} days. Hourly long-term statistics are kept.",impact_1:"History graph and logbook show only {days} day. Hourly long-term statistics are kept.",impact_drop:"Only the last hour stays in the history ({days} days). Statistics are kept, values are still written.",impact_excluded:"Nothing is recorded ({days} days): no history, no logbook, no long-term statistics. Takes effect after a restart.",used_cap:"Used",low_space_banner:"Only {free} free. About {reclaim} can be reclaimed, {safe} of it right away with Safe cleanup; the rest is in the database and frees disk space only after a repack.",low_space_banner_db:"Only {free} free. The database view shows where shorter retention pays off.",forecast_banner:"At the current growth the disk is full in about {days} days.",bk_kpi_local:"Used locally",bk_kpi_count:"Local backups",bk_kpi_deletable:"Deletable by plan",busy_safety_integrity:"Checking database integrity",busy_safety_backup:"Backing up before deleting",busy_repack:"Repacking the database",busy_backups:"Rotating backups",busy_files:"Deleting files",busy_orphans:"Removing history of deleted entities",busy_statistics:"Removing statistics",busy_purge:"Purging old history",busy_docker:"Cleaning Docker images",busy_apply:"Applying changes",busy_analyze:"Analysing the database",phase_states:"States",phase_state_attributes:"Attributes",phase_statistics:"Statistics",phase_statistics_short_term:"Short-term statistics",phase_events:"Events",stop:"Stop",analysis_stopped:"Analysis stopped. The last complete analysis stays on screen.",repack_plan_none:"Would return {gain}, but does not fit right now: the file holds {live} of data. An ordinary repack needs about {need} of free space ({free} free). With the temporary copy in RAM it would be {mem_need} of disk and {ram} of free RAM ({ram_free} free). Freeing {missing} is enough (backups, Docker images) \u2013 or making the data {reduce} smaller, for example with the recommendations in the database view.",repack_plan_vacuum:"Returns {gain}. Needs about {need} of free space for a while ({free} free).",repack_plan_memory:"Returns {gain}. Not enough space for a normal repack, so the temporary copy stays in RAM: about {need} of disk and {ram} of RAM.",repack_plan_incremental:"Returns {gain} in small steps and needs almost no extra space.",repack_convert:"Prepare for repacking in small steps",repack_convert_hint:"Switches the database to auto_vacuum=INCREMENTAL while repacking. Every later repack then needs almost no free space. Home Assistant works with it unchanged.",safety_title:"Before anything is deleted",safety_space_split_previous:"({work} for deleting, {backup} for the backup \u2013 the size of the last one with the database.)",safety_space_split_file:"({work} for deleting, {backup} for the backup \u2013 none to compare yet, so the file size.)",safety_backup_not_needed:"No backup needed: Home Assistant deletes these outdated rows every night anyway.",safety_space_ok:"Free space checked: {need} needed, {free} free.",safety_space_server:"Storage Manager does not check the space on the database server; deleting needs room there for the transaction log.",safety_space_server_only:"The space on the database server is not checked; deleting needs room there for the transaction log.",safety_space_low:"Not enough free space: {need} needed, {free} free. Clean up backups, files or Docker images first.",safety_integrity_run:"The database is checked for damage. On large databases this can take a few minutes.",safety_integrity_cached:"The integrity check from the last days passed and is reused.",safety_backup_reuse:"The backup \u201C{name}\u201D from {date} includes the database and is used as the safety copy.",safety_backup_create:"A backup of Home Assistant with the database is created and verified (location: {agents}).",safety_backup_disabled:"No backup first \u2013 turned off in the options.",safety_backup_unavailable:"A backup is not possible: no backup location is available.",blocked_title:"Nothing deleted from the database",blocked_no_space:"Deleting and the safety backup need about {need} of free space. Clean up backups, files or Docker images first.",blocked_corrupt:"The integrity check found damage. While the database is damaged, Storage Manager deletes nothing from it.",blocked_integrity_error:"The integrity check could not run ({detail}). Without it, Storage Manager deletes nothing. Please try again later.",blocked_backup_unavailable:"Home Assistant's backup feature is not available.",blocked_backup_no_location:"There is no location for the backup.",blocked_backup_failed:"The backup before deleting failed.",blocked_backup_not_verified:"The backup was created but could not be found in the backup list afterwards.",blocked_without_backup_hint:"You can continue without a backup. Deleted history cannot be restored then.",continue_without_backup:"Delete without backup",ok:"OK",backup_used:"Safety backup: {name}.",applied_purge_waits:"Settings saved. The immediate purge was stopped; the nightly retention applies them later.",integrity_ok:"Integrity check passed.",integrity_corrupt:"The integrity check found damage.",integrity_timeout:"The integrity check took too long and was stopped.",integrity_error:"The integrity check could not run.",integrity_unsupported:"The integrity check is only available for SQLite.",integrity_run:"Check now",health_database:"Database health",health_backups:"Backup protection",status_ok:"OK",status_warning:"Check",status_error:"Problem",check_again:"Check again",attest_emergency_kit:"Done",attest_restore_test:"Tested today",attest_undo:"Undo",backup_settings:"Backup settings",check_wal:"Write-ahead log",check_wal_ok:"{bytes} \u2013 normal.",check_wal_warning:"{bytes} ({share} of the database). A large WAL points to long reads; it usually shrinks after a restart.",check_growth:"Growth",check_growth_ok:"{bytes} in 7 days, within the usual range.",check_growth_warning:"{bytes} in 7 days ({per_day}/day, before {before_per_day}/day). Something records a lot more than before.",check_growth_unknown:"Needs analyses over at least a week.",check_integrity:"Integrity (SQLite)",check_integrity_ok:"Passed on {at}.",check_integrity_error:"Damaged (checked on {at}). Nothing is deleted from the database until a check passes.",check_integrity_info:"Last check on {at} \u2013 a while ago.",check_integrity_unknown:"Not checked yet. The check reads the whole file and can take a few minutes.",check_statistics:"Statistics",check_statistics_ok:"Home Assistant reports no problems with long-term statistics.",check_statistics_warning:"Home Assistant reports {count} problems with long-term statistics (Developer tools \u2192 Statistics).",check_statistics_unknown:"Could not be read.",check_backup_integration:"Backup feature",check_backup_integration_unknown:"Home Assistant's backup feature is not available.",check_schedule:"Automatic backups",check_schedule_ok:"Scheduled.",check_schedule_warning:"No automatic backups are scheduled.",check_newest:"Newest backup with the database",check_newest_ok:"{date}",check_newest_warning:"{date} \u2013 older than expected ({hours} hours).",check_newest_error:"There is no backup that includes the database.",check_last_attempt:"Last automatic attempt",check_last_attempt_ok:"Succeeded.",check_last_attempt_error:"Failed: the last attempt is newer than the last successful backup.",check_last_attempt_unknown:"No automatic backup attempted yet.",check_offsite:"Copy off this device",check_offsite_ok:"Newest off-device copy from {date}.",check_offsite_warning:"No recent copy off this device. If the storage fails, the backups are gone too.",check_size:"Size of the newest backup",check_size_ok:"{bytes}, as usual.",check_size_warning:"{bytes} instead of the usual {typical} \u2013 is something missing or new?",check_size_unknown:"Needs at least four backups to compare.",check_encryption:"Encryption of off-device copies",check_encryption_ok:"All off-device locations are encrypted.",check_encryption_warning:"Not encrypted: {agents}.",check_encryption_unknown:"No off-device backup location is set up.",repack_nothing:"No free pages in the file \u2013 a repack would return nothing.",repack_convert_only:"No free pages. A repack now would only prepare repacking in small steps for later.",check_database_included:"Database in the automatic backup",check_database_included_ok:"Included.",check_database_included_info:"No automatic backups scheduled yet; this setting only applies once there is a schedule.",check_database_included_warning:"Not included \u2013 history is missing after a restore.",check_space:"Space for the next backup",check_space_ok:"{free} free, {need} recommended.",check_space_warning:"Only {free} free, {need} recommended.",check_space_unknown:"No backup to compare yet.",check_agents:"Backup locations",check_agents_ok:"All reachable.",check_agents_warning:"Errors at: {agents}.",check_emergency_kit:"Emergency kit saved",check_emergency_kit_ok:"Confirmed on {date}.",check_emergency_kit_info:"Encrypted backups cannot be opened without the emergency kit. Download it in the backup settings and confirm here.",check_restore_test:"Restore tested",check_restore_test_ok:"Last on {date}.",check_restore_test_info:"A backup is only safe once a restore has worked, for example on a test system.",check_restore_test_warning:"Last test on {date} \u2013 more than half a year ago.",core_options_banner:"Home Assistant can now turn off recording per entity itself. An upcoming version of Storage Manager uses that instead of the package file.",db_estimated_innodb:"Sizes are calibrated, but MariaDB/MySQL reports table sizes only as estimates.",db_scaled:"Sizes are scaled to the bytes in use in the file. The split between tables stays an estimate because this SQLite build has no table sizes (dbstat).",detail_attr_only:"In {n} of the last {total} rows only attributes changed, not the state.",detail_drivers:"What triggers new rows",detail_driver:"keeps changing",detail_driver_values:"{share} of attributes \xB7 changes in {rate} of rows \xB7 \u2300 {bytes}",detail_drivers_hint:"An attribute that keeps changing writes a new row on every change, even when the state stays the same. Remedies: shorter retention, don't record, or turn the attribute off in the source integration.",reason_attribute_updates:"In {attr_only} of the rows only an attribute changed, not the state.",inbox_group_title:"{integration} \xB7 {n} entities",reason_time:"Time or date sensor \u2013 changes every minute, its history has no use.",reason_time_statistics:"Time or date sensor with statistics \u2013 1 day of history is enough.",reason_power_statistics:"Power reading {rate}. A few days of history are enough, the hourly statistics are kept for good.",reason_energy_statistics:"Energy meter {rate}. The energy dashboard only uses the long-term statistics, which are kept.",reason_gps_tracker:"GPS tracker: every position stores coordinates. A week is enough for the map.",reason_fast_presence:"Presence or distance sensor {rate} \u2013 writes a great many rows.",group_reason_noise:"Technical diagnostic values (signal, IP, uptime \u2026) \u2013 their history is practically never needed.",group_reason_noise_statistics:"Technical values with long-term statistics \u2013 1 day of history is enough, the statistics stay.",group_reason_time:"Time and date sensors \u2013 their history has no use.",group_reason_time_statistics:"Time and date sensors with statistics \u2013 1 day of history is enough.",group_reason_power_statistics:"Power sensors \u2013 small one by one, large together. The hourly statistics are kept for good.",group_reason_energy_statistics:"Energy meters \u2013 the energy dashboard only uses the long-term statistics, which are kept.",group_reason_gps_tracker:"GPS trackers \u2013 every position stores coordinates. A week is enough for the map.",group_reason_fast_presence:"Presence and distance sensors with a great many rows.",group_reason_attribute_updates:"Sensors where almost only attributes change, not the state.",group_reason_attributes:"Sensors whose space is mostly attributes.",group_reason_statistics_kept:"Very frequent values. The hourly long-term statistics are kept for good.",group_reason_frequent:"Very frequent values \u2013 a short history is usually enough.",hint_esphome:"Better at the source: in ESPHome send only useful values with \u201Cthrottle_average: 60s\u201D or \u201Cor: throttle + delta\u201D.",hint_powercalc:"Better at the source: raise the update intervals in the Powercalc options (energy_update_interval, group_power_update_interval).",hint_shelly:"Better at the source: raise the reporting interval or the power change threshold in the Shelly web interface.",hint_generic:"Better at the source: if the integration has a polling or reporting interval, a longer one writes fewer rows.",action_recorder_changes:"Recorder settings changed",target_backups:"backups",target_files:"files",target_orphans:"history of deleted entities",target_statistics:"statistics",target_purge:"old history",target_repack:"repacked",target_docker:"Docker images",history_blocked:"stopped",history_failed:"stopped by an error",rec_retention:"Shorter retention for {count} entities",rec_retention_desc:"Recommendations by kind of sensor in the database view. Freed by the nightly purge; the file only shrinks after a repack.",reclaim_retention:"another {bytes} with shorter retention",kinds_title:"Rules by kind of sensor",kinds_hint:"The rules only change the recommendations. Nothing takes effect until you accept and apply it. With \u201CDon't record\u201D, sensors with long-term statistics keep 1 day so the statistics continue. Use in dashboards, helpers and the energy dashboard is still respected.",kinds_changed:"{n} changed",kinds_saved:"Rule saved \u2013 recommendations updated.",kind_default:"Default: {tier}",kind_off:"No recommendation",kind_none:"No matching entities right now.",kind_stats:"Entities: {n} \xB7 {bytes} history \xB7 rule saves about {saving}",kind_stats_nosave:"Entities: {n} \xB7 {bytes} history \xB7 nothing to save right now",kind_noise:"Technical diagnostic values",kind_noise_desc:"Signal, IP, uptime, firmware and entities in the diagnostic category.",kind_time:"Time and date",kind_time_desc:"Time, date and world clock sensors that change every minute.",kind_power:"Power (W)",kind_power_desc:"Power readings more often than every 15 minutes. The hourly statistics stay.",kind_energy:"Energy meters (kWh)",kind_energy_desc:"Meter readings more often than every 15 minutes. The energy dashboard only uses the statistics.",kind_gps:"GPS trackers",kind_gps_desc:"Device trackers with GPS that report a position more often than every 30 minutes.",kind_presence:"Presence and distance",kind_presence_desc:"Radar and distance sensors that report more than once a minute.",kind_attribute_updates:"Only attributes change",kind_attribute_updates_desc:"At least 80 % of the rows come from attributes while the state stays the same.",kind_attributes:"Large attributes",kind_attributes_desc:"Most of the storage is in attributes, for example forecasts or lists.",kind_frequent:"Very frequent values",kind_frequent_desc:"All other sensors with a new value more often than every 5 minutes.",kind_auto:"Set up new sensors of this kind automatically",kind_auto_since:"New sensors are set up automatically (since {date})",kinds_auto_hint:"Automatic only applies to sensors created after it is switched on. They get the rule after the first analysis that recognises them (daily), with no minimum size and no immediate purge. Your own settings and dismissals, and use in dashboards, helpers and the energy dashboard come first. Each sensor is set up automatically only once; afterwards you can change it freely. \u201CDon't record\u201D takes effect after a restart.",action_auto_rules:"Rules applied to new sensors",tab_settings:"Settings",kinds_link:"Adjust rules by kind of sensor",more_options_title:"More options",more_options_hint:"Backup rotation, warning thresholds, update interval and the backup before deleting are in the integration's options.",whatif_title:"What if",whatif_less:"With {days} days about {bytes} less",keep_shorter:"The global retention goes down from {from} to {to} days.",keep_shorter_bytes:"Home Assistant's next nightly purge then deletes about {bytes} of history.",keep_shorter_no_undo:"Home Assistant deletes this itself: Storage Manager does not back these rows up and there is no Undo for them. Only a full backup brings them back.",whatif_more:"With {days} days about {bytes} more",whatif_hint:"Estimated from the last analysis, compared with today ({days} days): state history only, without events and statistics. Retention set per entity is taken into account. More days grow at today's rate.",check_writers:"Sudden heavy writers",check_writers_ok:"No entity writes much more than usual.",check_writers_warning:"{count} entities write at least ten times as many rows per day as usual (or every few seconds as a new entity).",check_writers_unknown:"Needs an analysis.",writer_rate:"{before} \u2192 {now} per day",writer_new:"new \xB7 {now} per day",writers_ack:"Mark as normal",writers_acked:"New rates taken as usual.",rec_debug_logging:"Debug logging is on ({count})",rec_debug_logging_desc:"On for: {sources}. Debug logging writes a lot to the log, costs CPU and wears out SD cards. Choose \u201CDisable debug logging\u201D on the integration or remove the entry under logger:. The size is that of the current log file once it is noticeable.",debug_default:"everything (logger default)",detail_statistics_cards:"Statistics cards: {titles} (need the long-term statistics)",detail_yaml:"In YAML",detail_dynamic:"Possibly in templates that read every entity of this domain: {files}",unused_title:"Statistics nobody needs",unused_hint:"Home Assistant never deletes long-term statistics by itself. No energy dashboard or statistics card shows these, or nothing is added to them any more. Deleted after the safety chain with a backup; Undo brings them back.",unused_noise:"Diagnostic values with statistics ({n})",unused_noise_hint:"Signal, uptime, CPU and the like. Switching off removes the state_class via customize in the package file, deletes the statistics and clears leftovers after the next restart. The history stays.",unused_time:"Time sensors with statistics ({n})",unused_time_hint:"As for diagnostic values: remove the state_class and delete the statistics.",unused_disabled:"Disabled entities ({n})",unused_disabled_hint:"Disabled entities write nothing any more, but their statistics stay forever.",unused_stale_import:"Imports without new data ({n})",unused_stale_import_hint:"Statistics imported by integrations without a new row for 90 days, for example from removed energy providers.",unused_needs_packages:"Needs a packages folder, otherwise the statistics would be compiled again right away.",unused_switch_off:"Switch off and delete",unused_delete:"Delete",unused_last:"last row {date}",unused_off_title:"Switched off ({n})",unused_off_hint:"Home Assistant compiles no statistics for these entities. Switching back on takes effect after a restart; deleted statistics only come back with Undo.",unused_on:"switch back on",unused_on_done:"Statistics are compiled again after the next restart.",unused_switch_off_note:"{n} entities get their state_class removed (fully effective after a restart).",more_n:"\u2026 and {n} more",events_hint:"Excluding stops new events only; existing ones stay until the purge after the retention period. Here they can be deleted right away, after the safety chain with a backup.",events_excluded:"excluded",events_still_recorded:"still recorded",events_still_recorded_hint:"Deleting removes only the rows there are; new ones follow right away. Exclude the type in the settings first.",events_logbook:"logbook",events_delete:"Delete",events_delete_excluded:"Delete all {n} excluded types",events_logbook_note:"This includes events the logbook shows: those entries disappear from the logbook.",system_log_fire_event:"system_log fires an event for every log entry (fire_event: true). That creates the {rows} system_log_event rows. Switch it off in YAML under system_log: (check packages too), then delete the old rows here.",rec_unused_statistics:"Statistics nobody needs ({count})",rec_unused_statistics_desc:"Long-term statistics of diagnostic values, disabled entities and old imports. Never deleted automatically.",rec_system_log_events:"system_log writes every log entry as an event",rec_system_log_events_desc:"fire_event is on: {count} system_log_event rows. Switch it off and delete the old rows in the database view.",rec_system_log_rows:"Old system_log_event rows",rec_system_log_rows_desc:"{count} rows from when system_log wrote events. Delete them in the database view.",target_unused_statistics:"unused statistics",target_events:"events",action_statistics_on:"Statistics switched back on",effect_since_change_data:"Data in the database since {date}: {delta} ({bytes}).",effect_data_soon:"From the next analysis the solid line shows the data without free pages. Shorter retention frees pages; the file only shrinks when repacked.",effect_legend_data:"Data",effect_legend_file:"File",effect_legend_change:"Change",unused_excluded:"Entities no longer recorded ({n})",unused_excluded_hint:"The recorder no longer records these entities (own exclusion, YAML filter or include list). No new statistics are compiled; the old ones would stay forever.",engine_untested:"{engine}: analysis, cleanups and undo are tested on SQLite, MariaDB, MySQL and PostgreSQL, but not on {engine}. The integrity check and repacking with little space are SQLite only.",engine_sqlite_only:"{engine}: analysis, cleanups and undo are tested on this database. The integrity check and repacking with little space are SQLite only; repacking here uses Home Assistant's own function.",events_rows:"{n} rows",busy_dead:"Disabling dead entities and deleting their history",busy_events:"Deleting events",busy_unused_statistics:"Deleting statistics",dead_title:"Dead entities",emergency_title:"Emergency: the disk is nearly full",emergency_intro:"Only {free} of {total} free. Home Assistant cannot run backups or the nightly purge safely like this. These three steps help, in this order:",emergency_step1:"1. Free space outside the database first",emergency_step1_amount:"Caches, old logs and local backup copies that also exist elsewhere: about {bytes}, free at once.",emergency_step1_none:"Nothing outside the database can be freed safely right now.",emergency_rotation_off:"Local backup copies are deleted only by the backup rotation, which is off (options).",emergency_docker:"The Supervisor also removes unused Docker images.",emergency_step2:"2. Delete the biggest causes nobody needs, in small steps",emergency_step2_amount:"{n} items (history of deleted entities, excluded event types), about {bytes}. Deleted one after the other, without a backup.",emergency_step2_none:"The database holds nothing right now that nobody needs.",emergency_step2_button:"Delete without a backup \u2026",emergency_step3:"3. Give the space back to the disk",emergency_step1_preview:"Preview of step 1: free space outside the database",emergency_step3_preview:"Preview of step 3: repack",emergency_server:"The database runs on its own server: deleting there frees no space here.",emergency_note:"Step 2 makes room inside the database, so it stops growing. The file only gets smaller with step 3.",emergency_confirm_title:"Delete without a backup",emergency_confirm_body:"{n} items are deleted, about {bytes}: the history of entities that no longer exist and event types you excluded. One after the other, so each step needs little space.",emergency_confirm_no_backup:"There is no room for a backup or for Undo: what is deleted here does not come back.",err_emergency_not_needed:"There is enough free space again: please clean up the normal way, with a backup.",dead_title_n:"Dead entities ({n})",window_custom:"Custom range",window_from:"From",window_to:"To",window_show:"Show",window_order:"\u201CFrom\u201D must be before \u201CTo\u201D.",detail_from_analysis:"Size, rows and rate from the analysis ({when}).",detail_no_analysis:"No analysis yet: size, rows and rate are missing.",detail_live:"live",detail_live_hint:"Values marked \u201Clive\u201D were read from the database when this opened.",unused_title_n:"Statistics nobody needs ({n})",jump_label:"Jump to",jump_notes:"{n} notes",jump_notes_one:"1 note",entities_title:"Entities",events_title_n:"Most frequent events ({n})",jump_health:"Health",jump_inbox:"Recommendations",jump_entities:"Entities",jump_dead:"Dead entities",jump_unused:"Statistics nobody needs",jump_events:"Events",kpi_size_hint:"All entities by size",kpi_keep_hint:"Open the recorder settings",rec_show_list:"List",sort_label:"Sort",select_all_label:"Select all",menu_label:"Menu",dead_hint:"Entities that have been unavailable for at least 7 days without a real value in that time, or that their integration no longer provides. Integrations that are not loaded right now are left out. Disabling can be undone at any time; deleted history comes back with Undo in the overview history while its backup exists (14 days).",dead_kind_gone:"no longer provided by the integration",dead_kind_unavailable:"unavailable",dead_kind_yaml:"from YAML without unique_id",dead_since:"last value {date}",dead_never:"no value since {date}",dead_select_all:"Select all",dead_select_none:"Clear selection",dead_disable:"Disable ({n})",dead_disable_delete:"Disable and delete history",dead_blocked_title:"Not selectable ({n})",dead_blocked_hint:"These entities are dead too, but something still uses them or they cannot be disabled. Clean up the usage first.",dead_yaml_hint:"Without a unique_id there is no registry entry to disable. Remove the definition from the YAML configuration.",dead_used:"Still used: {list}",dead_used_automations:"automations: {n}",dead_used_scripts:"scripts: {n}",dead_used_helpers:"helpers: {n}",dead_used_dashboards:"dashboards: {n}",detail_dashboard_cards:"Shown on: {titles} (no history)",dead_used_yaml:"places in YAML: {n}",dead_used_energy:"energy dashboard",dead_disabled_title:"Disabled by Storage Manager ({n})",dead_enable:"enable again",dead_enable_hint:"Home Assistant reloads the integration about 30 seconds after enabling; entities from YAML come back after reloading the YAML or a restart. Deleted history only comes back with Undo in the overview history.",dead_disable_title:"Disable entities",dead_disable_body:"Disabled entities are no longer updated or recorded. Their history stays until the regular purge. Undo in this card or under Settings \u2192 Entities.",dead_disabled_done:"{n} entities disabled.",dead_enabled_done:"{n} entities enabled again.",dead_confirm_note:"The entities are disabled first, then their history and long-term statistics are deleted.",dead_inactive_note:"{name} is named only by switched-off items, which will miss it when switched on again: {names}",rec_dead_entities:"Dead entities ({count})",rec_dead_entities_desc:"Without a value for at least 7 days and not used anywhere. Disabling keeps the list tidy, deleting frees the history.",target_dead:"dead entities",action_disable_dead:"Dead entities disabled",action_enable_dead:"Entities enabled again",tpl_title:"Lean copy as a template",tpl_hint:"Record only the state instead of the whole entity with its attributes: a template sensor takes over the value and the original is no longer recorded. Attributes you need in the history get an entity of their own.",tpl_attrs:"Keep attributes as entities of their own ({n})",tpl_build:"Create template",tpl_copy:"Copy",tpl_direct:"Set up directly",tpl_direct_hint:"Storage Manager can write the copy into its package file and stop recording the original. You can remove it again at any time.",tpl_direct_no_packages:"Setting it up directly works once packages are set up (see Repairs).",tpl_direct_confirm:"This is what happens:",tpl_direct_new:"New entities with a unique ID in Storage Manager's package file: {ids}. They appear when the templates are reloaded.",tpl_direct_original:"{id} is no longer recorded after the next restart. Automations can keep using it; its current state stays.",tpl_direct_keep:"Nothing is deleted: the history so far stays until the purge after the retention period.",tpl_direct_yaml:"Show the YAML",tpl_direct_done:"Set up: {ids}. The original is no longer recorded after the next restart.",tpl_direct_done_restart:"Set up. {ids} appear after the next restart; then the original is no longer recorded either.",tpl_set_up:"Set up on {date}: {ids}.",tpl_set_up_hint:"The copy is in Storage Manager's package file. The original is no longer recorded from the first restart after the setup.",err_include_in_use:"You use an include list for the recorder. With it, excluding the original has no effect, and the copy would only be recorded once you add it to the list. Copy the YAML instead.",err_template_invalid:"Home Assistant did not create the copy. Storage Manager took everything back; the original is still recorded. The log has the details.",tpl_remove:"Remove copy",tpl_remove_confirm:"{ids} are taken out of the package file, and {id} is recorded again after the next restart. The copy's history stays until the purge.",tpl_removed:"Copy removed.",tpl_remove_confirm_kept:"{ids} are taken out of the package file. {id} was excluded before and stays excluded. The copy's history stays until the purge.",tpl_direct_done_now:"Set up: {ids}.",action_lean_template:"Lean copy set up or removed",err_packages_missing:"This needs packages to be set up. The repair issue shows the lines for it.",err_template_exists:"A lean copy is already set up for this entity, or another copy uses the same ID.",err_template_unknown:"No lean copy is set up for this entity.",tpl_copied:"Copied to the clipboard.",tpl_copy_failed:"Copying is not possible, please select the text.",tpl_step_add:"Add it to configuration.yaml (merge it with an existing template:).",tpl_step_add_packages:"Save it as a file of its own in the packages folder or add it to configuration.yaml.",tpl_step_reload:"Reload \u201CTemplate entities\u201D under Developer tools \u2192 YAML (restart for a new package file).",tpl_step_new:"New entities: {ids}",tpl_step_switch:"These read the original's history and should use the new entity instead:",tpl_switch_statistics:"Statistics card in \u201C{title}\u201D",tpl_step_drop:"Set the original to \u201CDo not record\u201D below. Automations can keep using the original, they only need the current state.",tpl_taken:"Entities with these ids already exist: {ids}. Home Assistant then appends _2; change the name in the YAML.",raw_title:"Stored data",raw_hint:"The raw rows in the database, newest first.",raw_states:"States",raw_statistics:"Statistics (hourly)",raw_statistics_short_term:"Statistics (5 minutes)",raw_empty:"No rows stored.",raw_attributes:"Attributes ({bytes})",raw_start:"Start",raw_more:"Load older",window_hint:"Drag a time range in the chart to see who wrote in it.",window_24h:"Last 24 h",window_7d:"Last 7 days",window_title:"Written from {from} to {to}",window_close:"Close",window_partial:"Older data is already purged: complete only from {date}.",window_none:"Nothing was written in this range.",window_rows:"{n} rows",window_rows_one:"1 row",facet_integration:"Integration",facet_device:"Device",facet_used:"Usage",facet_used_yes:"Used",facet_used_no:"Not used",facet_used_dynamic:"Only dynamically",facet_used_disabled:"Disabled but used",lost_waiting:"The connection to Home Assistant dropped. Storage Manager waits until it is back and the action has finished.",err_lost_ran:"The connection dropped during the action, but it ran: {action}. The result is in the history, and the view has been reloaded.",err_lost_unknown:"The connection dropped before the answer came, and the history has no entry for this action. The view has been reloaded: check whether the change arrived.",err_lost_interrupted:"The connection dropped and Home Assistant restarted while the action ran: {action} was cut short. The history marks it as interrupted; check what it changed and run it again if needed.",tag_disabled:"disabled",disabled_used_hint:"Disabled in Home Assistant, but an automation, script, helper, dashboard or YAML file that is switched on still names it. It is missing there now.",disabled_used_banner:"{n} disabled entities are still used: automations, scripts, helpers, dashboards or YAML files that are switched on name them.",disabled_used_banner_one:"One disabled entity is still used: an automation, script, helper, dashboard or YAML file that is switched on names it.",disabled_used_show:"Show",detail_inactive:"Only in switched-off things, not counted as use: {names}",inactive_automation:"automation {name} (off)",inactive_script:"script {name} (disabled)",inactive_helper:"{title} ({domain}, disabled)",facet_defined:"Defined in",facet_defined_ui:"UI",facet_defined_yaml:"YAML",facet_defined_yaml_no_id:"YAML without unique_id",facet_defined_gone:"No longer present",facet_age:"Last written",facet_age_7:"Older than 7 days",facet_age_30:"Older than 30 days",facet_age_180:"Older than 6 months",facet_clear:"Reset filters ({n})",facet_matches:"{n} matches",facet_matches_one:"1 match",select_matching:"Select all {n} matches",select_matching_one:"Select the 1 match",treemap_label:"Storage by integration",treemap_hint:"Tap an area to see that integration's entities.",group_list:"As list",facet_more:"More filters",facet_less:"Fewer filters",window_entities:"Entities",window_events:"Events",growth_causes:"Who writes so much?",low_space_banner_nosafe:"Only {free} free. About {reclaim} can be reclaimed, but none of it right away: it is in the database and frees disk space only after a repack.",action_lean_template_on:"Lean copy set up: {name}",action_lean_template_off:"Lean copy removed: {name}",post_disable_tag:"failed afterwards: {n}",post_disable_text:"Without a value since {disabled} ({integration}) was disabled: {failed}",post_disable_hint:"A hint, not proof: they may share the device or the connection. If they do not belong together, \u201CIt's fine\u201D closes the hint.",post_disable_enable:"Enable again",post_disable_dismiss:"It's fine",post_disable_dismissed:"Hint closed.",busy_watch_enable:"Enabling entities again",busy_watch_dismiss:"Closing the hint",writer_handle:"Adjust",checks_more:"More checks without findings: {n}",backup_now:"Back up now",backup_now_body:"Home Assistant now creates a backup with the settings of the automatic backups (content and locations). This takes a few minutes and needs space the size of a backup for a while.",backup_now_started:"Backup started. It appears under Settings \u2192 System \u2192 Backups.",backup_set_schedule:"Set up a schedule",backup_open_settings:"Open settings",backup_add_location:"Add a location",backup_open_locations:"Open locations",bk_rotation_enable:"Turn on rotation",jump_switched_off:"Switched off",switched_off_title_n:"Switched off and unused ({n})",switched_off_hint:"Helpers, automations, scripts and scenes that have been off for at least 30 days and that nothing switched on uses. Storage Manager does not delete configuration: delete them in Home Assistant if you no longer need them.",switched_off_kind_automation:"Automation",switched_off_kind_script:"Script",switched_off_kind_scene:"Scene",switched_off_kind_helper:"Helper",switched_off_disabled:"disabled since {date}",switched_off_off:"off, not run since {date}",switched_off_open:"Open in Home Assistant",switched_off_after:"Once deleted in Home Assistant, their history counts as orphaned and goes with \u201CDelete history\u201D for the orphaned entities.",rec_switched_off:"Switched off and unused ({count})",rec_switched_off_desc:"Helpers, automations, scripts and scenes, off for at least 30 days and not used anywhere. They are deleted in Home Assistant.",orphan_delete:"Delete history",top_orphans:"Orphaned entities: {n}",top_orphans_hint:"They no longer exist in Home Assistant; only their history is left.",kind_recs:"See recommendations ({n})",facet_kind:"Kind of sensor",whatif_pick:"Put this value in the field"},We={de:es,en:xe},Dt={es:()=>import("./es-H2GRPH2M.js"),fr:()=>import("./fr-ABTSBVUM.js"),it:()=>import("./it-FFTI5SUD.js"),nl:()=>import("./nl-3Z4H6Z6G.js"),pl:()=>import("./pl-WLYZEHL4.js"),pt:()=>import("./pt-LMRR2YL2.js")},Ue={};function Tt(_){return(_?.locale?.language||_?.language||"en").split("-")[0]}function Lt(_){let e=Tt(_);return We[e]||!Dt[e]?Promise.resolve(!1):(Ue[e]??=Dt[e]().then(t=>(We[e]=t[e],!0),()=>(delete Ue[e],!1)),Ue[e])}function Nt(_){let e=We[Tt(_)]||xe;return(t,s={})=>{let n=s.rows??s.n,r=(n!==void 0&&String(n).replace(/\D/g,"")==="1"?e[`${t}_one`]??xe[`${t}_one`]:void 0)??e[t]??xe[t]??t;for(let[o,l]of Object.entries(s))r=r.replaceAll(`{${o}}`,String(l));return r}}function Mt(_){return _?.locale?.language||_?.language||"en"}var K="storage_manager",Fe=25,Ke=["overview","database","backups","files","settings"],ts=150,ss=new Set(["apply_preview","attribute_template","backups","dead_entities","emergency_plan","entities","entity_detail","folder_browse","folder_roots","health","include_plan","orphans","overview","preview","raw_rows","retention_whatif","statistics_age_plan","switched_off","undo_preview","unused_statistics","writers"]),ns=[1e3,2e3,3e3,5e3,5e3,5e3],is=Array(200).fill(3e3),as=600,Rt=[1e3,2e3,3e3,5e3,1e4,2e4,3e4],Ze=_=>new Promise(e=>setTimeout(e,_)),Ge={homeassistant:"var(--sm-c1)",apps_data:"var(--sm-c2)",apps_config:"var(--sm-c6)",backup:"var(--sm-c4)",media:"var(--sm-c3)",share:"var(--sm-c5)",ssl:"var(--sm-c6)",system:"var(--sm-c7)"},rs={backups:"mdi:backup-restore",backups_rotation_off:"mdi:backup-restore",backups_offsite:"mdi:cloud-alert",files:"mdi:file-cabinet",orphans:"mdi:ghost-outline",statistics:"mdi:chart-box-outline",repack:"mdi:database-refresh",top_entities:"mdi:database-alert",unused_statistics:"mdi:chart-line-variant",dead_entities:"mdi:power-plug-off-outline",system_log_events:"mdi:text-box-remove-outline",system_log_rows:"mdi:text-box-remove-outline",debug_logging:"mdi:bug-outline",retention:"mdi:calendar-clock",switched_off:"mdi:toggle-switch-off-outline"},os={retention:{key:"inbox"},top_entities:{key:"entities",opts:{view:"top",orphans:!1}},orphans:{key:"entities",opts:{view:"all",orphans:!0}},unused_statistics:{key:"unused"},dead_entities:{key:"dead"},switched_off:{key:"switched_off"},system_log_events:{key:"events"},system_log_rows:{key:"events"}},Pt=_=>a`<svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true">
  <path fill="currentColor" d=${_}></path></svg>`,ls="M3,6H21V8H3V6M3,11H21V13H3V11M3,16H21V18H3V16Z",ds="M17.65,6.35C16.2,4.9 14.21,4 12,4A8,8 0 0,0 4,12A8,8 0 0,0 12,20C15.73,20 18.84,17.45 19.73,14H17.65C16.83,16.33 14.61,18 12,18A6,6 0 0,1 6,12A6,6 0 0,1 12,6C13.66,6 15.14,6.69 16.22,7.78L13,11H20V4L17.65,6.35Z",ne=class extends At($t(N)){constructor(){super(),this._window=new ve(this);let e=window.location.hash.replace("#","");this._tab=Ke.includes(e)?e:"overview",this._draft=new Map,this._selected=new Set,this._search="",this._domain="",this._onlyChanged=!1,this._onlyOrphans=!1,this._sort="size",this._limit=ts,this._working=null}get t(){let e=Nt(this.hass);return yt(e("value_unavailable")),e}get lang(){return Mt(this.hass)}connectedCallback(){super.connectedCallback(),this._hashListener=()=>{let e=window.location.hash.replace("#","");Ke.includes(e)&&e!==this._tab&&this._setTab(e,!1)},window.addEventListener("hashchange",this._hashListener),this._resizeListener=()=>{this._tabsEdge(),this._edge(this.renderRoot?.querySelector("nav.jumpbar"))},window.addEventListener("resize",this._resizeListener),this._keyListener=e=>{if(e.key==="Tab"){this._trapFocus(e);return}if(e.key==="Escape"){if(this._dialog)this._dialog=void 0;else if(this._detail)this._detail=void 0;else return;e.stopPropagation()}},this.addEventListener("keydown",this._keyListener),this._started&&this._watch()}disconnectedCallback(){super.disconnectedCallback(),window.removeEventListener("hashchange",this._hashListener),window.removeEventListener("resize",this._resizeListener),this.removeEventListener("keydown",this._keyListener),this._unwatch()}willUpdate(e){e.has("hass")&&Lt(this.hass).then(async t=>{if(t){this.requestUpdate(),await this.updateComplete;for(let s of this.renderRoot.querySelectorAll("sm-dialog, sm-detail-sheet, sm-facets, sm-folder-explorer"))s.requestUpdate()}})}updated(e){if(this._dialog&&!e.has("_dialog")&&this.renderRoot.querySelector("sm-dialog")?.requestUpdate(),this._manageFocus(e,"_dialog",".dialog label.typed input, .dialog .actions .btn"),this._manageFocus(e,"_detail",".sheet .icon-btn"),e.has("_tab")||e.has("_overview")){let t=this.renderRoot?.querySelector('nav.tabs [aria-selected="true"]'),s=t?.parentElement;if(s&&s.scrollWidth>s.clientWidth){let n=t.getBoundingClientRect().left-s.getBoundingClientRect().left+s.scrollLeft;s.scrollLeft=Math.max(0,n-(s.clientWidth-t.offsetWidth)/2)}this._tabsEdge()}this._edge(this.renderRoot?.querySelector("nav.jumpbar")),e.has("hass")&&this.hass&&!this._started&&(this._started=!0,this._loadOverview(),this._loadTab(this._tab),this._watch())}_watch(){let e=this.hass?.connection;!e||this._watching||(this._watching=e,this._onReady=()=>{this._subscription=void 0,this._subscribe(e,()=>{this._scheduleReload(),this._loadTab(this._tab)})},e.addEventListener("ready",this._onReady),this._subscribe(e))}_unwatch(){this._watching?.removeEventListener?.("ready",this._onReady),this._watching=void 0,this._subscribing=void 0;let e=this._subscription;this._subscription=void 0,e?.then(t=>t?.()).catch(()=>{})}_subscribe(e,t){let s={};this._subscribing=s,this._subscription=(async()=>{for(let n=0;;n++)try{let i=await e.subscribeMessage(()=>this._scheduleReload(),{type:`${K}/subscribe`},{resubscribe:!1});if(this._subscribing!==s){i().catch(()=>{});return}return t?.(),i}catch(i){if(!(He(i)||fe(i))||this._subscribing!==s||(await Ze(Rt[Math.min(n,Rt.length-1)]),this._subscribing!==s))return}})()}_trapFocus(e){let t=this.renderRoot.querySelector(this._dialog?".dialog":this._detail?".sheet":".none");if(!t)return;let s=[...t.querySelectorAll('button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea, a[href], [tabindex]:not([tabindex="-1"])')];if(!s.length)return;let n=s[0],i=s[s.length-1],r=this.renderRoot.activeElement;e.shiftKey&&(r===n||!t.contains(r))?(e.preventDefault(),i.focus()):!e.shiftKey&&(r===i||!t.contains(r))&&(e.preventDefault(),n.focus())}_tabsEdge(){this._edge(this.renderRoot?.querySelector("nav.tabs"))}_manageFocus(e,t,s){if(!e.has(t))return;let n=e.get(t),i=this[t];if(i&&(!n||t==="_dialog"&&i!==n)){n||(this._returnFocus=this._returnFocus||this.renderRoot.activeElement);let r=[...this.renderRoot.querySelectorAll("sm-dialog, sm-detail-sheet")];Promise.all(r.map(o=>o.updateComplete)).then(()=>this.renderRoot.querySelector(s)?.focus())}else if(!i&&n){let r=this._returnFocus;this._returnFocus=void 0,r?.isConnected&&r.focus()}}async _ws(e,t={}){if(ss.has(e))return this._retry(()=>this.hass.callWS({type:`${K}/${e}`,...t}));let s=`${Date.now().toString(36)}-${Math.random().toString(36).slice(2,10)}`;try{return await this.hass.callWS({type:`${K}/${e}`,...t,request_id:s})}catch(n){throw fe(n)?await this._afterLostAnswer(s):n}}async _retry(e,t=ns){for(let s=0;;s++)try{return await e()}catch(n){if(!(fe(n)||He(n))||s>=t.length)throw n;await Ze(t[s])}}async _afterLostAnswer(e){this._showToast(this.t("lost_waiting"));let t=()=>this._retry(()=>this.hass.callWS({type:`${K}/overview`}),is),s=await t();for(let l=0;s?.data?.busy&&l<as;l++)await Ze(3e3),s=await t();this._overview=s,this._loadTab(this._tab);let n=(s?.history||[]).filter(l=>l.request_id===e),i=n.find(l=>l.action!=="interrupted"),r=n.find(l=>l.action==="interrupted"),o=new Error(i?"lost_ran":r?"lost_interrupted":"lost_unknown");return o.action=i?i.action:r?.details?.interrupted_action,o}_scheduleReload(){clearTimeout(this._reloadTimer),this._reloadTimer=setTimeout(()=>this._loadOverview(),400)}async _loadOverview(){try{this._overview=await this._ws("overview"),this._error=void 0}catch(e){this._error=e.message||String(e)}this._overview?.data?.emergency?await this._loadEmergency():this._emergency=void 0}async _loadEmergency(){try{this._emergency=await this._ws("emergency_plan")}catch{this._emergency=void 0}}async _loadEntities(){try{this._entities=await this._ws("entities")}catch(e){this._showToast(this._errorText(e))}}async _loadUnused(){try{this._unused=await this._ws("unused_statistics")}catch{this._unused={items:[],off:[],bytes:0,packages:!1}}}_undoCell(e){let t=e.details?.undo;return!t||typeof t!="object"?d:e.details.undone?a`<span class="muted small" title=${k(e.details.undone,this.lang)}>${this.t("undo_done_at")}</span>`:(this._overview?.undo_available||[]).includes(t.id)?a`<button class="btn" ?disabled=${!!this._working} @click=${()=>this._previewUndo(t.id)}>${this.t("undo_button")}</button>`:a`<span class="muted small">${this.t("undo_expired")}</span>`}async _previewUndo(e){let t=this.t,s;try{s=await this._ws("undo_preview",{undo_id:e})}catch(r){let o=`undo_error_${(r.message||"").replace("undo_","")}`;this._showToast(t(o)!==o?t(o):this._errorText(r));return}let n=Object.entries(s.rows).filter(([,r])=>r),i=s.schema_ok?s.free<s.need?"undo_error_no_space":null:"undo_error_schema";this._dialog={title:t("undo_title"),body:a`<p>${t("undo_body",{date:k(s.created,this.lang)})}</p>
        <ul>${n.map(([r,o])=>a`<li>${t(`undo_rows_${r}`,{n:y(o,this.lang)})}</li>`)}</ul>
        ${s.enable.length?a`<p>${t("undo_enable",{n:s.enable.length})}</p>`:d}
        ${s.statistics_on.length?a`<p>${t("undo_statistics_on",{n:s.statistics_on.length})}</p>`:d}
        ${Object.keys(s.retention||{}).length?a`<p>${t("undo_retention",{n:Object.keys(s.retention).length})}</p>`:d}
        ${(s.include||[]).length?a`<p>${t("undo_include",{n:s.include.length})}</p>`:d}
        ${s.statistics_limits?a`<p>${t("undo_statistics_limits")}</p>`:d}
        ${s.undone?a`<p class="muted small">${t("undo_again")}</p>`:d}
        ${s.schema_changed&&s.schema_ok?a`<p class="muted small">${t("undo_schema_changed")}</p>`:d}
        <p class="muted small">${t("undo_note")}</p>
        ${i?a`<p class="warn-text">${t(i,{need:p(s.need,this.lang),missing:(s.missing||[]).join(", ")})}</p>`:d}`,confirm:t("undo_confirm"),disabled:!!i,action:()=>this._runUndo(e)}}async _runUndo(e){let t=this.t;this._working="undo";try{let s=await this._ws("undo",{undo_id:e}),n=Object.values(s.added).reduce((i,r)=>i+r,0);this._showToast(t("undo_success",{n:y(n,this.lang)})),await this._loadOverview(),this._unused&&await this._loadUnused(),this._dead&&await this._loadDead()}catch(s){let n=`undo_error_${(s.message||"").replace("undo_","")}`;this._showToast(t(n)!==n?t(n):this._errorText(s))}finally{this._working=null}}async _loadDead(){try{this._dead=await this._ws("dead_entities")}catch{this._dead={items:[],disabled:[],bytes:0}}let e=new Set(this._dead.items.filter(t=>t.selectable).map(t=>t.entity_id));this._deadSel=new Set([...this._deadSel||[]].filter(t=>e.has(t)))}async _loadSwitchedOff(){try{this._switched=await this._ws("switched_off")}catch{this._switched={items:[],bytes:0}}}async _loadBackups(){try{this._backups=await this._ws("backups")}catch(e){this._showToast(this._errorText(e))}}_loadTab(e){(e==="database"||e==="settings")&&!this._entities&&this._loadEntities(),e==="backups"&&this._loadBackups(),(e==="database"||e==="backups")&&this._loadHealth(),e==="database"&&(this._loadUnused(),this._loadDead(),this._loadSwitchedOff()),e==="settings"&&this._loadStatsRetention(),e==="files"&&this.updateComplete.then(()=>this.renderRoot.querySelector("sm-folder-explorer")?.reload())}async _loadStatsRetention(){try{this._statsRet=await this._ws("statistics_retention"),this._statsDraft={stats:this._statsRet.stats_months,energy:this._statsRet.energy_months},await this._loadStatsPlan()}catch{this._statsRet=null}}async _loadInclude(e=!0){this._working="include_plan";try{this._includePlan=await this._ws("include_plan",{keep_statistics:e})}catch(t){this._showToast(this._errorText(t))}finally{this._working=null}}async _loadStatsPlan(){let e=this._statsDraft||{};this._statsPlan=null;try{this._statsPlan=await this._ws("statistics_age_plan",{stats_months:e.stats??null,energy_months:e.energy??null})}catch{this._statsPlan=null}}async _saveStatsRetention(e){let t=this._statsDraft||{};this._working="statistics_retention";try{this._statsRet=await this._ws("statistics_retention",{stats_months:t.stats??null,energy_months:t.energy??null}),this._showToast(this.t("stats_ret_saved"))}catch(s){this._showToast(this._errorText(s));return}finally{this._working=null}e&&(await this._previewAndClean(["statistics_age"]),await this._loadStatsRetention())}_setTab(e,t=!0){this._tab=e,t&&history.replaceState(null,"",`#${e}`),this._loadTab(e)}async _refreshAll(){this._working="refresh";try{await this._ws("refresh"),await this._loadOverview(),(this._tab==="database"||this._tab==="settings")&&await this._loadEntities(),this._tab==="backups"&&await this._loadBackups()}finally{this._working=null}}_errorText(e){let t=`err_${e?.message}`,s=e?.action?this.t(`action_${e.action}`):"",n=this.t(t,{action:s===`action_${e?.action}`?e.action:s});return n!==t?n:this.t("error",{msg:e?.message})}_showToast(e){this._toast=e,clearTimeout(this._toastTimer),this._toastTimer=setTimeout(()=>this._toast=void 0,5e3)}_navigate(e){history.pushState(null,"",e),window.dispatchEvent(new CustomEvent("location-changed",{detail:{replace:!1}}))}_toggleMenu(){this.dispatchEvent(new CustomEvent("hass-toggle-menu",{bubbles:!0,composed:!0}))}async _previewAndClean(e,t={}){let s;try{let h={};t.statistic_ids&&(h.statistic_ids=t.statistic_ids),t.event_types&&(h.event_types=t.event_types),t.entity_ids&&(h.entity_ids=t.entity_ids),s=await this._ws("preview",{targets:e,...h})}catch(h){this._showToast(this._errorText(h));return}let n=[];for(let h of e){let c=s[h];if(c)if(h==="backups")c.items.forEach(u=>n.push(`${u.name} \xB7 ${p(u.bytes,this.lang)}`));else if(h==="files")c.items.forEach(u=>n.push(`${this.t(`hog_${u.name}`)} \xB7 ${p(u.bytes,this.lang)}`));else if(h==="orphans")n.push(`${this.t("rec_orphans")}: ${c.items.length} \xB7 ${p(c.bytes,this.lang)}`),c.items.slice(0,10).forEach(u=>n.push(u)),c.items.length>10&&n.push(this.t("apply_more",{n:c.items.length-10}));else if(h==="statistics")n.push(`${this.t("rec_statistics")}: ${c.items.length}${c.bytes?` \xB7 ${p(c.bytes,this.lang)}`:""}`),c.items.slice(0,10).forEach(u=>n.push(u)),c.items.length>10&&n.push(this.t("apply_more",{n:c.items.length-10}));else if(h==="purge")n.push(`${this.t("obsolete_purge")}: ${y(c.rows,this.lang)} \xB7 ${p(c.bytes,this.lang)}`);else if(h==="repack")n.push(`${this.t("rec_repack")} \xB7 ${p(c.bytes,this.lang)} \u2013 ${this._repackPlanText(c.plan)}`);else if(h==="docker")n.push(this.t("docker_title"));else if(h==="unused_statistics")n.push(`${this.t("unused_title")}: ${c.items.length} \xB7 ${p(c.bytes,this.lang)}`),c.switch_off&&n.push(this.t("unused_switch_off_note",{n:c.switch_off}));else if(h==="statistics_age"){for(let[u,f]of Object.entries(c.groups||{}))f.rows&&n.push(this.t(`stats_ret_preview_${u}`,{n:y(f.statistics,this.lang),rows:y(f.rows,this.lang),bytes:p(f.bytes,this.lang),date:f.cutoff?k(f.cutoff,this.lang):""}));c.rows||n.push(this.t("stats_ret_nothing"))}else if(h==="dead"){c.items.forEach(f=>n.push(`${f.name} \xB7 ${p(f.bytes,this.lang)}`)),n.push(this.t("dead_confirm_note"));let u=new Map((this._dead?.items||[]).map(f=>[f.entity_id,f]));this._deadInactiveNotes(c.items.map(f=>u.get(f.entity_id)).filter(Boolean)).forEach(f=>n.push(f))}else h==="events"&&(c.items.forEach(u=>n.push(`${u.event_type}: ${this.t("events_rows",{n:y(u.rows,this.lang)})} \xB7 ${p(u.est_bytes||0,this.lang)}`)),c.items.some(u=>u.logbook)&&n.push(this.t("events_logbook_note")))}let r=!!s.repack?.plan?.can_convert;this._repackConvert=!0;let o=s.safety&&!s.safety.space.ok,l=(s.orphans?.items?.length||0)+(s.dead?.items?.length||0)+(s.unused_statistics?.items?.length||0)+(s.statistics?.items?.length||0)+Object.values(s.statistics_age?.groups||{}).reduce((h,c)=>h+(c.statistics||0),0);this._dialog={title:this.t("confirm_title"),typed:l>=Fe?l:0,body:()=>a`<p>${this.t("confirm_cleanup")}</p>
        <ul>${n.map(h=>a`<li>${h}</li>`)}</ul>
        ${s.total?a`<p><b>${this.t("confirm_total",{bytes:p(s.total,this.lang)})}</b></p>`:d}
        ${this._safetyItems(s.safety)}
        ${r?a`<label class="check-line"><input type="checkbox" .checked=${this._repackConvert}
              @change=${h=>this._repackConvert=h.target.checked} />
              <span>${this.t("repack_convert")}<br /><span class="muted small">${this.t("repack_convert_hint")}</span></span></label>`:d}`,confirm:this.t("free_now"),danger:!0,disabled:o,action:()=>this._clean(e,{...t,plan_id:s.plan_id,...r?{convert:this._repackConvert}:{}})}}async _clean(e,t={}){this._working=e.join(",");try{let s=await this._ws("clean",{targets:e,...t}),n=s.freed>0?this.t("done_freed",{bytes:p(s.freed,this.lang)}):this.t("done");if(s.blocked)this._handleBlocked(s.blocked,()=>this._clean(e,{...t,skip_backup:!0}));else{let i=s.undo?` ${this.t("undo_saved")}`:s.backup?` ${this.t("backup_used",{name:s.backup.name})}`:"";this._showToast(s.errors?.length?`${n}${i} ${s.errors.join("; ")}`:`${n}${i}`)}await this._loadOverview(),this._entities&&await this._loadEntities(),this._unused&&await this._loadUnused(),this._dead&&await this._loadDead(),this._tab==="backups"&&await this._loadBackups()}catch(s){this._showToast(this._errorText(s))}finally{this._working=null}}async _analyze(){this._working="analyze";try{(await this._ws("analyze")).cancelled&&this._showToast(this.t("analysis_stopped")),await Promise.all([this._loadOverview(),this._loadEntities()])}catch(e){this._showToast(this._errorText(e))}finally{this._working=null}}_confirmRestart(){this._dialog={title:this.t("restart"),body:a`<p>${this.t("restart_confirm")}</p>`,confirm:this.t("restart"),danger:!0,action:()=>this.hass.callService("homeassistant","restart")}}async _importGuiRecorder(){try{let e=await this._ws("import_gui_recorder");this._showToast(this.t("gui_recorder_done",{n:e.imported})),await Promise.all([this._loadOverview(),this._loadEntities()])}catch(e){this._showToast(this._errorText(e))}}_effective(e){let t=this._draft.get(e.entity_id);return t?t.value:e.excluded?"excluded":e.tier}_original(e){return e.excluded?"excluded":e.tier}_setValue(e,t){let s=new Map(this._draft);for(let n of e)n.excluded_by_yaml||(t===this._original(n)?s.delete(n.entity_id):s.set(n.entity_id,{value:t,row:n}));this._draft=s}_draftEstimate(){let e=0;for(let{value:t,row:s}of this._draft.values()){if(!(t in se)||!s.rows)continue;let n=se[t],i=n===0?0:Math.min(s.rows_24h*n,s.rows);e+=s.est_state_bytes*(1-i/s.rows)}return Math.max(e,0)}async _applyDraft(){let e=this.t,t={},s={},n=[];for(let[l,{value:h,row:c}]of this._draft){let u=c.excluded,f=u?"excluded":c.tier;h==="excluded"?u||(s[l]=!0):(u&&(s[l]=!1),h!==c.tier&&(t[l]=h)),h!==f&&n.push({name:c.name||l,before:f,after:h})}let i=new Set([...Object.keys(t),...Object.keys(s)]).size;if(!i)return;let r;try{r=await this._ws("apply_preview",{retention:t,excluded:s})}catch(l){this._showToast(this._errorText(l));return}let o=n.slice(0,8);this._dialog={title:e("confirm_title"),body:a`<p>${e("apply_summary",{n:i})}</p>
        <ul class="changes">${o.map(l=>a`<li>${l.name}: ${this._tierLabel(l.before)} → <b>${this._tierLabel(l.after)}</b></li>`)}${n.length>o.length?a`<li class="muted">${e("apply_more",{n:n.length-o.length})}</li>`:d}</ul>
        ${r.entities?a`<p><b>${e("apply_deletes",{n:r.entities,bytes:p(r.bytes,this.lang)})}</b></p>
              ${this._safetyItems(r.safety)}`:a`<p>${e("apply_no_delete")}</p>`}
        ${i>=Fe?a`<p>${e("apply_many",{n:i})}</p>`:d}`,typed:i>=Fe?i:void 0,confirm:e("apply"),danger:!!r.entities,action:()=>this._sendApply({retention:t,excluded:s,purge_now:!0})}}async _sendApply(e){this._working="apply";try{let t=await this._ws("apply",e);this._draft=new Map,this._selected=new Set,t.blocked?(this._showToast(this.t("applied_purge_waits")),this._handleBlocked(t.blocked,()=>this._sendApply({...e,skip_backup:!0}))):this._showToast(t.backup?`${this.t("applied")} ${this.t("backup_used",{name:t.backup.name})}`:this.t("applied")),await Promise.all([this._loadOverview(),this._loadEntities()]),t.packages_missing&&this._showToast(this.t("packages_banner"))}catch(t){this._showToast(this._errorText(t))}finally{this._working=null}}render(){if(!this.hass)return d;let e=this.t;return a`
      <header>
        <div class="toolbar">
          ${this.narrow?a`<button class="icon-btn" @click=${this._toggleMenu} aria-label=${e("menu_label")}>${Pt(ls)}</button>`:d}
          <div class="title">${e("title")}</div>
          <button class="icon-btn" title=${e("refresh")} aria-label=${e("refresh")}
            ?disabled=${!!this._working} @click=${this._refreshAll}>${Pt(ds)}</button>
        </div>
        <nav class="tabs" role="tablist" @scroll=${this._tabsEdge}>
          ${Ke.map(t=>a`<button role="tab" aria-selected=${t===this._tab?"true":"false"}
              @click=${()=>this._setTab(t)}>${e(`tab_${t}`)}</button>`)}
        </nav>
      </header>
      <main>
        ${this._error?a`<div class="banner"><div class="txt">${e("error",{msg:this._error})}</div></div>`:d}
        ${this._busyBanner()}
        ${this._overview?this._renderTab():a`<div class="center"><span class="spinner"></span><p class="muted">${e("loading")}</p></div>`}
      </main>
      ${this._renderDraftBar()}
      <div class="live" role="status" aria-live="polite">${this._toast?a`<div class="toast">${this._toast}</div>`:d}</div>
      <sm-dialog .host=${this} .dialog=${this._dialog} @close=${()=>this._dialog=void 0}></sm-dialog>
    `}_busyBanner(){let e=this._overview?.data?.busy||(this._working&&this._working!=="refresh"?this._working:null);return e?a`<div class="banner info"><span class="spinner"></span><div class="txt">${this.t("busy",{what:this._busyText(e)})}</div></div>`:d}_renderTab(){switch(this._tab){case"database":return this._renderDatabase();case"backups":return this._renderBackups();case"files":return this._renderFiles();case"settings":return this._renderSettingsTab();default:return this._renderOverview()}}_renderOverview(){let e=this.t,{data:t,recommendations:s,history:n}=this._overview,i=t.disk,r=t.forecast,o;r.growth_per_day===null?o=e("growth_unknown"):r.days_until_full!==null?o=e("growth_full",{growth:p(r.growth_per_day,this.lang),days:Math.round(r.days_until_full)}):r.growth_per_day>1024*1024?o=e("growth_ok",{growth:p(r.growth_per_day,this.lang)}):o=e("growth_none");let l=this._segments(t),h=t.reclaimable.unknown||[],c=100-i.percent_used<this._overview.options.low_space_percent,u=r.days_until_full!==null&&r.days_until_full<this._overview.options.forecast_warning_days,f=t.reclaimable.files+t.reclaimable.backups,b=r.growth_per_day!==null&&r.growth_per_day>1024*1024,m;return c?t.reclaimable.total>0?m=e(f>0?"low_space_banner":"low_space_banner_nosafe",{free:p(i.free,this.lang),reclaim:p(t.reclaimable.total,this.lang),safe:p(f,this.lang)}):m=e("low_space_banner_db",{free:p(i.free,this.lang)}):m=e("forecast_banner",{days:Math.round(r.days_until_full)}),a`
      ${this._renderEmergency()}
      ${c||u?a`<div class="banner"><ha-icon icon="mdi:harddisk-remove"></ha-icon>
            <div class="txt">${m}</div>
            ${c&&f>0?a`<button class="btn primary" ?disabled=${!!this._working}
                  @click=${()=>this._previewAndClean(this._safeTargets())}>${e("safe_cleanup")}</button>`:c?a`<button class="btn" @click=${()=>this._setTab("database")}>${e("tab_database")}</button>`:a`<button class="btn" @click=${()=>this._showWriters()}>${e("growth_causes")}</button>`}
          </div>`:d}
      ${this._renderPostDisable()}
      <div class="card">
        <div class="hero">
          <div>
            <div class="big">${p(i.free,this.lang)}</div>
            <div class="muted">${e("free")} ${e("of")} ${p(i.total,this.lang)}</div>
          </div>
          <div>
            <div class="row"><b>${A(i.percent_used/100,this.lang)} ${e("used")}</b></div>
            <div class="stack" role="img" aria-label=${`${A(i.percent_used/100,this.lang)} ${e("used")}`}>
              ${l.map(g=>a`<div style="width:${g.share*100}%;background:${g.color}" title=${`${g.label}: ${p(g.bytes,this.lang)}`}></div>`)}
            </div>
            <div class="legend">
              ${l.map(g=>a`<span><i class="dot" style="background:${g.color}"></i>${g.label} ${p(g.bytes,this.lang)}</span>`)}
            </div>
            <p class="muted small" style="margin:10px 0 0">${o}${b?a` <button class="linklike small" @click=${()=>this._showWriters()}>${e("growth_causes")} ›</button>`:d}</p>
          </div>
        </div>
      </div>

      <div class="card">
        <h2 class="wrap">${e("reclaim_title")}<span class="spacer"></span>
          ${t.reclaimable.total>0?a`<span class="muted small">${e(f>0?"reclaim_total":"reclaim_total_nosafe",{bytes:p(t.reclaimable.total,this.lang),safe:p(t.reclaimable.files+t.reclaimable.backups,this.lang)})}</span>`:d}
          ${t.retention_potential?.bytes?a`<span class="muted small">&nbsp;· ${e("reclaim_retention",{bytes:p(t.retention_potential.bytes,this.lang)})}</span>`:d}
        </h2>
        ${s.length===0?a`<p class="muted">${e(h.length?"reclaim_pending":"reclaim_none")}</p>`:s.map(g=>this._renderRec(g))}
        ${h.length?a`<p class="muted small">${e("reclaim_unknown",{parts:h.map(g=>e(`part_${g}`)).join(", ")})}</p>`:d}
      </div>

      <div class="grid2">
        <div class="card">
          <h2>${e("breakdown_title")}</h2>
          ${this._renderBreakdown(t)}
        </div>
        <div class="card">
          <h2>${e("history_title")}<span class="spacer"></span>
            <span class="muted small">${e("history_total",{bytes:p(t.freed_total,this.lang)})}</span></h2>
          ${n.length===0?a`<p class="muted">${e("history_empty")}</p>`:n.slice(0,8).map(g=>a`<div class="list-row">
                  <div>${this._historyLabel(g)}${this._postDisableTag(g)}<div class="muted small">${k(g.time,this.lang)}${g.details?.interrupted_action?` \xB7 ${e(`action_${g.details.interrupted_action}`)}`:""}${(g.details?.targets||[]).length?` \xB7 ${g.details.targets.map(v=>e(`target_${v}`)).join(", ")}`:""}${g.details?.blocked?` \xB7 ${e("history_blocked")}`:""}${g.details?.failed?` \xB7 ${e("history_failed")}`:""}</div></div>
                  <div>${this._undoCell(g)}</div>
                  <div class="num">${g.freed_bytes>0?a`<b>${p(g.freed_bytes,this.lang)}</b>`:d}</div>
                </div>`)}
        </div>
      </div>
    `}_historyLabel(e){let t=this.t;if(e.action==="lean_template"&&typeof e.details?.set_up=="boolean"){let s=e.details.entity_id,n=this.hass.states[s]?.attributes?.friendly_name||s;return t(e.details.set_up?"action_lean_template_on":"action_lean_template_off",{name:n})}return t(`action_${e.action}`)}_watchFor(e){let t=e.details?.entities||e.details?.deleted?.dead;if(!(!Array.isArray(t)||!t.length))return(this._overview?.data?.post_disable||[]).find(s=>s.disabled.some(n=>t.includes(n.entity_id)))}_postDisableTag(e){if(e.action!=="disable_dead"&&e.action!=="cleanup")return d;let t=this._watchFor(e);return t?a` <span class="tag warn">${this.t("post_disable_tag",{n:t.failed.length})}</span>`:d}_renderPostDisable(){let e=this._overview?.data?.post_disable||[];if(!e.length)return d;let t=this.t,s=!!this._working;return e.map(n=>a`<div class="banner post-disable"><ha-icon icon="mdi:link-variant-off"></ha-icon>
        <div class="txt">${t("post_disable_text",{integration:n.title,disabled:n.disabled.map(i=>i.name).join(", "),failed:n.failed.map(i=>i.name).join(", ")})}<div class="muted small">${t("post_disable_hint")}</div></div>
        <button class="btn primary" ?disabled=${s} @click=${()=>this._watchAnswer("watch_enable",n.id)}>${t("post_disable_enable")}</button>
        <button class="btn" ?disabled=${s} @click=${()=>this._watchAnswer("watch_dismiss",n.id)}>${t("post_disable_dismiss")}</button>
      </div>`)}async _watchAnswer(e,t){this._working=e;try{let s=await this._ws(e,{watch_id:t});this._showToast(this.t(e==="watch_enable"?"dead_enabled_done":"post_disable_dismissed",{n:s.enabled?.length??0})),await Promise.all([this._loadOverview(),...this._dead?[this._loadDead()]:[]])}catch(s){this._showToast(this._errorText(s))}finally{this._working=null}}_showWriters(){let e=Date.now()/1e3;return this._window.load(e-7*86400,e),this._goTo("window")}_renderEmergency(){let e=this._emergency;if(!e?.active)return d;let t=this.t,s=!!this._working,n=e.files+(e.rotation?e.backups:0),i=e.orphans.length+e.events.length;return a`<section class="card emergency" aria-labelledby="emergency-title">
      <h2 id="emergency-title"><ha-icon icon="mdi:harddisk-remove"></ha-icon>${t("emergency_title")}</h2>
      <p>${t("emergency_intro",{free:p(e.free,this.lang),total:p(e.total,this.lang)})}</p>
      <ol class="emergency-steps">
        <li>
          <div class="t">${t("emergency_step1")}</div>
          <div class="muted small">${n?t("emergency_step1_amount",{bytes:p(n,this.lang)}):t("emergency_step1_none")}${!e.rotation&&e.backups?a` ${t("emergency_rotation_off")}`:d}${e.docker?a` ${t("emergency_docker")}`:d}</div>
          <button class="btn primary" ?disabled=${s||!n&&!e.docker} aria-label=${t("emergency_step1_preview")}
            @click=${()=>this._previewAndClean([...this._safeTargets(),...e.docker?["docker"]:[]])}>${t("preview")}</button>
        </li>
        ${e.server?a`<li><div class="t">${t("emergency_server")}</div></li>`:a`<li>
              <div class="t">${t("emergency_step2")}</div>
              <div class="muted small">${i?t("emergency_step2_amount",{n:i,bytes:p(e.orphan_bytes+e.event_bytes,this.lang)}):t("emergency_step2_none")}</div>
              ${i?a`<ul class="group-members">${e.orphans.slice(0,5).map(r=>a`<li>${r.entity_id} <span class="muted small">${p(r.bytes,this.lang)}</span></li>`)}${e.events.slice(0,3).map(r=>a`<li><code>${r.event_type}</code> <span class="muted small">${p(r.bytes,this.lang)}</span></li>`)}${i>8?a`<li class="muted">${t("more_n",{n:i-Math.min(e.orphans.length,5)-Math.min(e.events.length,3)})}</li>`:d}</ul>`:d}
              <button class="btn danger" ?disabled=${s||!i} @click=${()=>this._confirmEmergency(e)}>${t("emergency_step2_button")}</button>
            </li>
            <li>
              <div class="t">${t("emergency_step3")}</div>
              <div class="muted small">${this._repackPlanText(e.repack)}</div>
              <button class="btn" ?disabled=${s||!e.repack_possible} aria-label=${t("emergency_step3_preview")}
                @click=${()=>this._previewAndClean(["repack"])}>${t("preview")}</button>
            </li>`}
      </ol>
      ${e.server?d:a`<p class="muted small">${t("emergency_note")}</p>`}
    </section>`}_confirmEmergency(e){let t=this.t,s=e.orphans.length+e.events.length;this._dialog={title:t("emergency_confirm_title"),body:a`<p>${t("emergency_confirm_body",{n:s,bytes:p(e.orphan_bytes+e.event_bytes,this.lang)})}</p>
        <p><b>${t("emergency_confirm_no_backup")}</b></p>`,confirm:t("emergency_step2_button"),danger:!0,typed:s,action:()=>this._clean([...e.orphans.length?["orphans"]:[],...e.events.length?["events"]:[]],{emergency:!0,entity_ids:e.orphans.map(n=>n.entity_id),event_types:e.events.map(n=>n.event_type)})}}_safeTargets(){return this._overview.options.backup_rotation?["backups","files"]:["files"]}_segments(e){let t=e.disk,s=[],n=e.breakdown?.children;if(n?.length){for(let i of n)i.used_bytes&&s.push({id:i.id,label:this.t(`cat_${i.id}`)!==`cat_${i.id}`?this.t(`cat_${i.id}`):i.label||i.id,bytes:i.used_bytes,share:i.used_bytes/t.total,color:Ge[i.id]||"var(--sm-c7)"});s.sort((i,r)=>r.bytes-i.bytes)}else s.push({id:"used",label:this.t("used_cap"),bytes:t.used,share:t.used/t.total,color:"var(--sm-c1)"});return s}_renderRec(e){let t=this.t,s={count:e.count!=null?y(e.count,this.lang):"",share:e.share?A(e.share,this.lang):"",sources:(e.sources||[]).map(h=>h==="default"?t("debug_default"):this._integrationName(h)).join(", ")},n=t(`rec_${e.id}`,s),i=t(`rec_${e.id}_desc`,s),r=!!this._working,o=os[e.id],l=o?()=>this._goTo(o.key,o.opts):null;return a`<div class="rec">
      <div class="ico"><ha-icon icon=${rs[e.id]||"mdi:broom"}></ha-icon></div>
      <div>
        <div class="t">${n}</div>
        <div class="muted small">${i}</div>
      </div>
      <div class="act row">
        ${e.bytes?a`<span class="amount">${p(e.bytes,this.lang)}</span>`:d}
        ${e.action==="clean"&&l?a`<button class="btn" @click=${l}>${t("rec_show_list")}</button>`:d}
        ${e.action==="clean"?a`<button class="btn" ?disabled=${r} @click=${()=>this._previewAndClean(e.targets)}>${t("preview")}</button>`:a`<button class="btn" @click=${()=>e.url?this._navigate(e.url):l?l():this._setTab(e.view)}>${t("open")}</button>`}
      </div>
    </div>`}_renderBreakdown(e){let t=this.t,s=e.breakdown;if(!s?.children?.length)return a`<p class="muted small">${t("breakdown_unavailable")}</p>
        ${this._bars([{label:t("used_cap"),bytes:e.disk.used},{label:t("cat_free"),bytes:e.disk.free}],e.disk.total)}`;let n=e.addon_names||{},i=[];for(let o of s.children)if(i.push({label:t(`cat_${o.id}`)!==`cat_${o.id}`?t(`cat_${o.id}`):o.label||o.id,bytes:o.used_bytes,color:Ge[o.id],go:this._categoryJump(o.id)}),o.id==="apps_data"&&o.children?.length)for(let l of o.children.slice(0,6))i.push({label:n[l.id]||l.label||l.id,bytes:l.used_bytes,color:Ge.apps_data,indent:!0});let r=e.addons;return a`${this._bars(i,e.disk.total)}
      ${r?.items?.length?a`<button class="linklike small" @click=${()=>this._showAddons()}>${t("addons_all",{n:r.items.length})} ›</button>`:d}`}_categoryJump(e){return e==="backup"?()=>this._setTab("backups"):e==="homeassistant"?()=>this._setTab("database"):e==="media"||e==="share"?()=>this._showFolder(e):e==="apps_data"||e==="apps_config"?()=>this._showAddons():null}async _showFolder(e){this._setTab("files"),await this.updateComplete;let t=this.renderRoot.querySelector("sm-folder-explorer");await t?.reload?.();let s=(this._folders?.roots||[]).find(n=>n.path.endsWith(`/${e}`));if(s&&t&&this._folder?.root!==s.path)if(s.scanned_at)try{this._folder=await this._ws("folder_browse",{root:s.path,path:s.path})}catch(n){this._showToast(this._errorText(n))}else t._scanFolder(s.path);await this.updateComplete,this.renderRoot.getElementById?.("explorer")?.scrollIntoView({block:"start"})}_bars(e,t){return e.map(s=>a`<div style="margin:8px 0 ${s.indent?"6px 18px":"10px"}">
        <div class="row small">${s.go?a`<button class="linklike" @click=${s.go}>${s.label} ›</button>`:a`<span>${s.label}</span>`}<span class="spacer"></span><span class="muted">${p(s.bytes,this.lang)}</span></div>
        <div class="bar"><div style="width:${Math.max(s.bytes/t*100,.5)}%;background:${s.color||"var(--sm-c1)"}"></div></div>
      </div>`)}_renderDraftBar(){if(!this._draft.size||this._tab!=="database")return d;let e=this.t,t=this._draftEstimate();return a`<div class="draftbar" role="region" aria-label=${e("draft",{n:this._draft.size})}>
      <div>
        <div class="txt">${e("draft",{n:this._draft.size})}</div>
        ${t>0?a`<div class="muted small">${e("draft_estimate",{bytes:p(t,this.lang)})}</div>`:d}
      </div>
      <button class="btn" @click=${()=>this._draft=new Map}>${e("discard")}</button>
      <button class="btn primary" ?disabled=${!!this._working} @click=${this._applyDraft}>${e("apply")}</button>
    </div>`}_renderBackups(){let e=this.t,t=this._overview,s=t.data.backups,n=t.options;if(!s.available)return a`<div class="card"><p class="muted">${e("bk_unavailable")}</p></div>`;let i=this._backups?.plan;return a`
      ${this._healthCard("backups")}
      <div class="card">
        <div class="kpis">
          <div class="kpi"><div class="v">${p(s.local_total,this.lang)}</div><div class="l">${e("bk_kpi_local")}</div></div>
          <div class="kpi"><div class="v">${y(s.local_count,this.lang)}</div><div class="l">${e("bk_kpi_count")}</div></div>
          <div class="kpi"><div class="v">${p(s.deletable_bytes,this.lang)}</div><div class="l">${e("bk_kpi_deletable")}</div></div>
        </div>
        <p class="muted small" style="margin:12px 0 0">
          ${s.rotation_enabled?e("bk_rotation_on"):e("bk_rotation_off")} ·
          ${e("bk_schedule",{d:n.keep_daily,w:n.keep_weekly,m:n.keep_monthly})}
          ${n.require_offsite?a`<br />${e("bk_offsite_required")}`:d}
        </p>
        <div class="row" style="margin-top:12px">
          <button class="btn" @click=${()=>this._navigate(`/config/integrations/integration/${K}`)}>${e("options")}</button>
          <span class="spacer"></span>
          ${s.rotation_enabled?a`<button class="btn primary danger" ?disabled=${!s.deletable_count||!!this._working}
                @click=${()=>this._previewAndClean(["backups"])}>${e("bk_apply")}</button>`:a`<button class="btn primary" @click=${()=>this._navigate(`/config/integrations/integration/${K}`)}>${e("bk_rotation_enable")}</button>`}
        </div>
      </div>
      <div class="card">
        ${i?i.length===0?a`<p class="muted">${e("bk_none")}</p>`:a`<table>
              <thead><tr><th>${e("col_backup")}</th><th class="num">${e("col_size")}</th><th>${e("col_locations")}</th><th>${e("col_action")}</th></tr></thead>
              <tbody>${i.map(r=>a`<tr>
                  <td><div>${r.name}</div><div class="muted small">${k(r.date,this.lang)}</div></td>
                  <td class="num">${p(r.local_size,this.lang)}</td>
                  <td>${r.local_agents.map(o=>a`<span class="tag" title=${o}>${this._agentName(o)}</span>`)}${r.remote_agents.map(o=>a`<span class="tag ok" title=${o}>${this._agentName(o)}</span>`)}</td>
                  <td>${r.action==="delete_local"?a`<span class="tag bad">${e("bk_reason_rotated")}</span>`:a`<span class=${r.reason==="only_local"?"tag warn":"tag"}>${e(`bk_reason_${r.reason}`)}</span>`}</td>
                </tr>`)}</tbody>
            </table>`:a`<div class="center"><span class="spinner"></span></div>`}
      </div>
    `}_agentName(e){if(e==="hassio.local"||e==="backup.local")return this.t("bk_local");if(e==="cloud.cloud")return"Home Assistant Cloud";let[t,s]=e.split(".",2);return t==="hassio"&&s?s:t.replace(/_/g," ").replace(/\b\w/g,n=>n.toUpperCase())}_renderFiles(){let e=this.t,t=this._overview.data,s=t.files||{hogs:[],large_files:[]},n=!!this._working,i=t.database.repack,r=i?!!i.method&&(i.free_pages_bytes>0||i.can_convert):t.disk.free>(t.database.size||0)*1.1;return a`
      <div class="card">
        <h2>${e("files_hogs")}</h2>
        ${s.hogs.length===0?a`<p class="muted">${e("files_none")}</p>`:s.hogs.map(o=>a`<div class="list-row">
                <div>
                  <div>${e(`hog_${o.key}`)} <span class=${o.safety==="safe"?"tag ok":"tag warn"}>${e(`safety_${o.safety}`)}</span></div>
                  <div class="muted small" style="overflow-wrap:anywhere">${o.paths.slice(0,3).join(", ")}${o.paths.length>3?" \u2026":""}</div>
                </div>
                <div class="num"><b>${p(o.size_bytes,this.lang)}</b></div>
                <button class="btn danger" ?disabled=${n}
                  @click=${()=>this._confirmHog(o)}>${e("delete")}</button>
              </div>`)}
      </div>

      <div class="card">
        <h2>${e("maintenance")}</h2>
        <div class="list-row">
          <div><div>${e("repack_title")}</div><div class="muted small">${i?this._repackPlanText(i):e(r?"repack_desc":"repack_impossible")}</div></div>
          <div class="num">${t.reclaimable.repack?p(t.reclaimable.repack,this.lang):""}</div>
          <button class="btn" ?disabled=${n||!r} @click=${()=>this._previewAndClean(["repack"])}>${e("run")}</button>
        </div>
        ${t.is_hassio?a`<div class="list-row">
              <div><div>${e("docker_title")}</div><div class="muted small">${e("docker_desc")}</div></div>
              <div></div>
              <button class="btn" ?disabled=${n} @click=${()=>this._previewAndClean(["docker"])}>${e("run")}</button>
            </div>`:d}
      </div>

      ${this._renderAddons()}

      <sm-folder-explorer .host=${this} .busy=${this._working} .folder=${this._folder} .folders=${this._folders}></sm-folder-explorer>

      ${s.large_files.length?a`<div class="card"><h2>${e("files_large")}</h2>
            <p class="muted small">${e("files_large_hint")}</p>
            ${s.large_files.map(o=>a`<div class="list-row"><div style="overflow-wrap:anywhere"><code>${o.path}</code></div><div></div><div class="num">${p(o.size_bytes,this.lang)}</div></div>`)}</div>`:d}
    `}_renderAddons(){let e=this.t,t=this._overview.data.addons;if(!t||!(t.items.length||t.leftovers.length))return d;let s=Math.max(1,...t.items.map(i=>i.total),...t.leftovers.map(i=>i.total)),n=(i,r,o)=>a`<div class="addon-row">
        <div class="addon-name">${r}${o}</div>
        <span class="bar"><span style=${`width:${i.total?Math.max(i.total/s*100,.5):0}%`}></span></span>
        <span class="num"><b>${p(i.total,this.lang)}</b></span>
        <span class="muted small addon-split">${e("addons_split",{data:p(i.data,this.lang),config:p(i.config,this.lang)})}</span>
      </div>`;return a`<div class="card" id="addons">
      <h2 class="wrap">${e("addons_title")}<span class="spacer"></span>
        ${t.measured?a`<span class="muted small">${e("addons_total",{bytes:p(t.total,this.lang),n:t.items.length})}</span>`:d}</h2>
      <p class="muted small" style="margin-top:0">${t.measured?e("addons_hint"):e("addons_unmeasured")}</p>
      ${t.stopped_bytes?a`<p class="small">${e("addons_stopped",{bytes:p(t.stopped_bytes,this.lang)})}</p>`:d}
      ${t.items.map(i=>n(i,a`<button class="linklike" @click=${()=>this._navigate(`/hassio/addon/${i.slug}/info`)}>${i.name}</button>`,i.state!=="started"?a` <span class="tag">${e(i.state==="stopped"?"addons_state_stopped":"addons_state_other",{state:i.state})}</span>`:d))}
      ${t.leftovers.length?a`<h4>${e("addons_leftovers")}</h4>
          <p class="muted small" style="margin-top:0">${e("addons_leftovers_hint")}</p>
          ${t.leftovers.map(i=>n(i,a`<code>${i.slug}</code>`,d))}`:d}
    </div>`}_showAddons(){this._setTab("files"),this.updateComplete.then(()=>this.shadowRoot?.getElementById("addons")?.scrollIntoView({block:"start"}))}_confirmHog(e){let t=this.t;this._dialog={title:t(`hog_${e.key}`),body:a`<p>${t("confirm_cleanup")}</p><ul>${e.paths.map(s=>a`<li><code>${s}</code></li>`)}</ul>
        <p><b>${t("confirm_total",{bytes:p(e.size_bytes,this.lang)})}</b></p>`,confirm:t("delete"),danger:!0,action:()=>this._clean(["files"],{hog_keys:[e.key]})}}};E(ne,"properties",{hass:{attribute:!1},narrow:{type:Boolean},route:{attribute:!1},panel:{attribute:!1},_tab:{state:!0},_whatif:{state:!0},_unused:{state:!0},_unusedOpen:{state:!0},_emergency:{state:!0},_folds:{state:!0},_dead:{state:!0},_switched:{state:!0},_okOpen:{state:!0},_deadSel:{state:!0},_statsRet:{state:!0},_statsDraft:{state:!0},_statsPlan:{state:!0},_includePlan:{state:!0},_facets:{state:!0},_facetsOpen:{state:!0},_folder:{state:!0},_folders:{state:!0},_raw:{state:!0},_tpl:{state:!0},_overview:{state:!0},_entities:{state:!0},_backups:{state:!0},_health:{state:!0},_repackConvert:{state:!0},_draft:{state:!0},_selected:{state:!0},_search:{state:!0},_domain:{state:!0},_onlyChanged:{state:!0},_onlyOrphans:{state:!0},_sort:{state:!0},_limit:{state:!0},_dialog:{state:!0},_detail:{state:!0},_view:{state:!0},_openGroups:{state:!0},_onlyAdvice:{state:!0},_settingsDraft:{state:!0},_toast:{state:!0},_working:{state:!0},_error:{state:!0}}),E(ne,"styles",Et);customElements.get("storage-manager-panel")||customElements.define("storage-manager-panel",ne);
