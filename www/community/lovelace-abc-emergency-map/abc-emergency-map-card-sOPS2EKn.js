function t(t,e,i,n){var o,s=arguments.length,r=s<3?e:null===n?n=Object.getOwnPropertyDescriptor(e,i):n;if("object"==typeof Reflect&&"function"==typeof Reflect.decorate)r=Reflect.decorate(t,e,i,n);else for(var a=t.length-1;a>=0;a--)(o=t[a])&&(r=(s<3?o(r):s>3?o(e,i,r):o(e,i))||r);return s>3&&r&&Object.defineProperty(e,i,r),r}"function"==typeof SuppressedError&&SuppressedError;function e(t){var e,i,n,o;for(i=1,n=arguments.length;i<n;i++)for(e in o=arguments[i])t[e]=o[e];return t}var i=Object.create||function(){function t(){}return function(e){return t.prototype=e,new t}}();function n(t,e){var i=Array.prototype.slice;if(t.bind)return t.bind.apply(t,i.call(arguments,1));var n=i.call(arguments,2);return function(){return t.apply(e,n.length?n.concat(i.call(arguments)):arguments)}}var o=0;function s(t){return"_leaflet_id"in t||(t._leaflet_id=++o),t._leaflet_id}function r(t,e,i){var n,o,s,r;return r=function(){n=!1,o&&(s.apply(i,o),o=!1)},s=function(){n?o=arguments:(t.apply(i,arguments),setTimeout(r,e),n=!0)},s}function a(t,e,i){var n=e[1],o=e[0],s=n-o;return t===n&&i?t:((t-o)%s+s)%s+o}function l(){return!1}function h(t,e){if(!1===e)return t;var i=Math.pow(10,void 0===e?6:e);return Math.round(t*i)/i}function c(t){return t.trim?t.trim():t.replace(/^\s+|\s+$/g,"")}function d(t){return c(t).split(/\s+/)}function p(t,e){for(var n in Object.prototype.hasOwnProperty.call(t,"options")||(t.options=t.options?i(t.options):{}),e)t.options[n]=e[n];return t.options}function u(t,e,i){var n=[];for(var o in t)n.push(encodeURIComponent(i?o.toUpperCase():o)+"="+encodeURIComponent(t[o]));return(e&&-1!==e.indexOf("?")?"&":"?")+n.join("&")}var m=/\{ *([\w_ -]+) *\}/g;function f(t,e){return t.replace(m,function(t,i){var n=e[i];if(void 0===n)throw new Error("No value provided for variable "+t);return"function"==typeof n&&(n=n(e)),n})}var _=Array.isArray||function(t){return"[object Array]"===Object.prototype.toString.call(t)};function g(t,e){for(var i=0;i<t.length;i++)if(t[i]===e)return i;return-1}var v="data:image/gif;base64,R0lGODlhAQABAAD/ACwAAAAAAQABAAACADs=";function y(t){return window["webkit"+t]||window["moz"+t]||window["ms"+t]}var b=0;function x(t){var e=+new Date,i=Math.max(0,16-(e-b));return b=e+i,window.setTimeout(t,i)}var w=window.requestAnimationFrame||y("RequestAnimationFrame")||x,k=window.cancelAnimationFrame||y("CancelAnimationFrame")||y("CancelRequestAnimationFrame")||function(t){window.clearTimeout(t)};function C(t,e,i){if(!i||w!==x)return w.call(window,n(t,e));t.call(e)}function M(t){t&&k.call(window,t)}var S={__proto__:null,extend:e,create:i,bind:n,get lastId(){return o},stamp:s,throttle:r,wrapNum:a,falseFn:l,formatNum:h,trim:c,splitWords:d,setOptions:p,getParamString:u,template:f,isArray:_,indexOf:g,emptyImageUrl:v,requestFn:w,cancelFn:k,requestAnimFrame:C,cancelAnimFrame:M};function T(){}T.extend=function(t){var n=function(){p(this),this.initialize&&this.initialize.apply(this,arguments),this.callInitHooks()},o=n.__super__=this.prototype,s=i(o);for(var r in s.constructor=n,n.prototype=s,this)Object.prototype.hasOwnProperty.call(this,r)&&"prototype"!==r&&"__super__"!==r&&(n[r]=this[r]);return t.statics&&e(n,t.statics),t.includes&&(!function(t){if("undefined"==typeof L||!L||!L.Mixin)return;t=_(t)?t:[t];for(var e=0;e<t.length;e++)t[e]===L.Mixin.Events&&console.warn("Deprecated include of L.Mixin.Events: this property will be removed in future releases, please inherit from L.Evented instead.",(new Error).stack)}(t.includes),e.apply(null,[s].concat(t.includes))),e(s,t),delete s.statics,delete s.includes,s.options&&(s.options=o.options?i(o.options):{},e(s.options,t.options)),s._initHooks=[],s.callInitHooks=function(){if(!this._initHooksCalled){o.callInitHooks&&o.callInitHooks.call(this),this._initHooksCalled=!0;for(var t=0,e=s._initHooks.length;t<e;t++)s._initHooks[t].call(this)}},n},T.include=function(t){var i=this.prototype.options;return e(this.prototype,t),t.options&&(this.prototype.options=i,this.mergeOptions(t.options)),this},T.mergeOptions=function(t){return e(this.prototype.options,t),this},T.addInitHook=function(t){var e=Array.prototype.slice.call(arguments,1),i="function"==typeof t?t:function(){this[t].apply(this,e)};return this.prototype._initHooks=this.prototype._initHooks||[],this.prototype._initHooks.push(i),this};var A={on:function(t,e,i){if("object"==typeof t)for(var n in t)this._on(n,t[n],e);else for(var o=0,s=(t=d(t)).length;o<s;o++)this._on(t[o],e,i);return this},off:function(t,e,i){if(arguments.length)if("object"==typeof t)for(var n in t)this._off(n,t[n],e);else{t=d(t);for(var o=1===arguments.length,s=0,r=t.length;s<r;s++)o?this._off(t[s]):this._off(t[s],e,i)}else delete this._events;return this},_on:function(t,e,i,n){if("function"==typeof e){if(!1===this._listens(t,e,i)){i===this&&(i=void 0);var o={fn:e,ctx:i};n&&(o.once=!0),this._events=this._events||{},this._events[t]=this._events[t]||[],this._events[t].push(o)}}else console.warn("wrong listener type: "+typeof e)},_off:function(t,e,i){var n,o,s;if(this._events&&(n=this._events[t]))if(1!==arguments.length)if("function"==typeof e){var r=this._listens(t,e,i);if(!1!==r)this._firingCount&&(n[r].fn=l,this._events[t]=n=n.slice()),n.splice(r,1)}else console.warn("wrong listener type: "+typeof e);else{if(this._firingCount)for(o=0,s=n.length;o<s;o++)n[o].fn=l;delete this._events[t]}},fire:function(t,i,n){if(!this.listens(t,n))return this;var o=e({},i,{type:t,target:this,sourceTarget:i&&i.sourceTarget||this});if(this._events){var s=this._events[t];if(s){this._firingCount=this._firingCount+1||1;for(var r=0,a=s.length;r<a;r++){var l=s[r],h=l.fn;l.once&&this.off(t,h,l.ctx),h.call(l.ctx||this,o)}this._firingCount--}}return n&&this._propagateEvent(o),this},listens:function(t,e,i,n){"string"!=typeof t&&console.warn('"string" type argument expected');var o=e;"function"!=typeof e&&(n=!!e,o=void 0,i=void 0);var s=this._events&&this._events[t];if(s&&s.length&&!1!==this._listens(t,o,i))return!0;if(n)for(var r in this._eventParents)if(this._eventParents[r].listens(t,e,i,n))return!0;return!1},_listens:function(t,e,i){if(!this._events)return!1;var n=this._events[t]||[];if(!e)return!!n.length;i===this&&(i=void 0);for(var o=0,s=n.length;o<s;o++)if(n[o].fn===e&&n[o].ctx===i)return o;return!1},once:function(t,e,i){if("object"==typeof t)for(var n in t)this._on(n,t[n],e,!0);else for(var o=0,s=(t=d(t)).length;o<s;o++)this._on(t[o],e,i,!0);return this},addEventParent:function(t){return this._eventParents=this._eventParents||{},this._eventParents[s(t)]=t,this},removeEventParent:function(t){return this._eventParents&&delete this._eventParents[s(t)],this},_propagateEvent:function(t){for(var i in this._eventParents)this._eventParents[i].fire(t.type,e({layer:t.target,propagatedFrom:t.target},t),!0)}};A.addEventListener=A.on,A.removeEventListener=A.clearAllEventListeners=A.off,A.addOneTimeEventListener=A.once,A.fireEvent=A.fire,A.hasEventListeners=A.listens;var P=T.extend(A);function E(t,e,i){this.x=i?Math.round(t):t,this.y=i?Math.round(e):e}var z=Math.trunc||function(t){return t>0?Math.floor(t):Math.ceil(t)};function $(t,e,i){return t instanceof E?t:_(t)?new E(t[0],t[1]):null==t?t:"object"==typeof t&&"x"in t&&"y"in t?new E(t.x,t.y):new E(t,e,i)}function I(t,e){if(t)for(var i=e?[t,e]:t,n=0,o=i.length;n<o;n++)this.extend(i[n])}function B(t,e){return!t||t instanceof I?t:new I(t,e)}function O(t,e){if(t)for(var i=e?[t,e]:t,n=0,o=i.length;n<o;n++)this.extend(i[n])}function N(t,e){return t instanceof O?t:new O(t,e)}function Z(t,e,i){if(isNaN(t)||isNaN(e))throw new Error("Invalid LatLng object: ("+t+", "+e+")");this.lat=+t,this.lng=+e,void 0!==i&&(this.alt=+i)}function R(t,e,i){return t instanceof Z?t:_(t)&&"object"!=typeof t[0]?3===t.length?new Z(t[0],t[1],t[2]):2===t.length?new Z(t[0],t[1]):null:null==t?t:"object"==typeof t&&"lat"in t?new Z(t.lat,"lng"in t?t.lng:t.lon,t.alt):void 0===e?null:new Z(t,e,i)}E.prototype={clone:function(){return new E(this.x,this.y)},add:function(t){return this.clone()._add($(t))},_add:function(t){return this.x+=t.x,this.y+=t.y,this},subtract:function(t){return this.clone()._subtract($(t))},_subtract:function(t){return this.x-=t.x,this.y-=t.y,this},divideBy:function(t){return this.clone()._divideBy(t)},_divideBy:function(t){return this.x/=t,this.y/=t,this},multiplyBy:function(t){return this.clone()._multiplyBy(t)},_multiplyBy:function(t){return this.x*=t,this.y*=t,this},scaleBy:function(t){return new E(this.x*t.x,this.y*t.y)},unscaleBy:function(t){return new E(this.x/t.x,this.y/t.y)},round:function(){return this.clone()._round()},_round:function(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this},floor:function(){return this.clone()._floor()},_floor:function(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this},ceil:function(){return this.clone()._ceil()},_ceil:function(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this},trunc:function(){return this.clone()._trunc()},_trunc:function(){return this.x=z(this.x),this.y=z(this.y),this},distanceTo:function(t){var e=(t=$(t)).x-this.x,i=t.y-this.y;return Math.sqrt(e*e+i*i)},equals:function(t){return(t=$(t)).x===this.x&&t.y===this.y},contains:function(t){return t=$(t),Math.abs(t.x)<=Math.abs(this.x)&&Math.abs(t.y)<=Math.abs(this.y)},toString:function(){return"Point("+h(this.x)+", "+h(this.y)+")"}},I.prototype={extend:function(t){var e,i;if(!t)return this;if(t instanceof E||"number"==typeof t[0]||"x"in t)e=i=$(t);else if(i=(t=B(t)).max,!(e=t.min)||!i)return this;return this.min||this.max?(this.min.x=Math.min(e.x,this.min.x),this.max.x=Math.max(i.x,this.max.x),this.min.y=Math.min(e.y,this.min.y),this.max.y=Math.max(i.y,this.max.y)):(this.min=e.clone(),this.max=i.clone()),this},getCenter:function(t){return $((this.min.x+this.max.x)/2,(this.min.y+this.max.y)/2,t)},getBottomLeft:function(){return $(this.min.x,this.max.y)},getTopRight:function(){return $(this.max.x,this.min.y)},getTopLeft:function(){return this.min},getBottomRight:function(){return this.max},getSize:function(){return this.max.subtract(this.min)},contains:function(t){var e,i;return(t="number"==typeof t[0]||t instanceof E?$(t):B(t))instanceof I?(e=t.min,i=t.max):e=i=t,e.x>=this.min.x&&i.x<=this.max.x&&e.y>=this.min.y&&i.y<=this.max.y},intersects:function(t){t=B(t);var e=this.min,i=this.max,n=t.min,o=t.max;return o.x>=e.x&&n.x<=i.x&&(o.y>=e.y&&n.y<=i.y)},overlaps:function(t){t=B(t);var e=this.min,i=this.max,n=t.min,o=t.max;return o.x>e.x&&n.x<i.x&&(o.y>e.y&&n.y<i.y)},isValid:function(){return!(!this.min||!this.max)},pad:function(t){var e=this.min,i=this.max,n=Math.abs(e.x-i.x)*t,o=Math.abs(e.y-i.y)*t;return B($(e.x-n,e.y-o),$(i.x+n,i.y+o))},equals:function(t){return!!t&&(t=B(t),this.min.equals(t.getTopLeft())&&this.max.equals(t.getBottomRight()))}},O.prototype={extend:function(t){var e,i,n=this._southWest,o=this._northEast;if(t instanceof Z)e=t,i=t;else{if(!(t instanceof O))return t?this.extend(R(t)||N(t)):this;if(i=t._northEast,!(e=t._southWest)||!i)return this}return n||o?(n.lat=Math.min(e.lat,n.lat),n.lng=Math.min(e.lng,n.lng),o.lat=Math.max(i.lat,o.lat),o.lng=Math.max(i.lng,o.lng)):(this._southWest=new Z(e.lat,e.lng),this._northEast=new Z(i.lat,i.lng)),this},pad:function(t){var e=this._southWest,i=this._northEast,n=Math.abs(e.lat-i.lat)*t,o=Math.abs(e.lng-i.lng)*t;return new O(new Z(e.lat-n,e.lng-o),new Z(i.lat+n,i.lng+o))},getCenter:function(){return new Z((this._southWest.lat+this._northEast.lat)/2,(this._southWest.lng+this._northEast.lng)/2)},getSouthWest:function(){return this._southWest},getNorthEast:function(){return this._northEast},getNorthWest:function(){return new Z(this.getNorth(),this.getWest())},getSouthEast:function(){return new Z(this.getSouth(),this.getEast())},getWest:function(){return this._southWest.lng},getSouth:function(){return this._southWest.lat},getEast:function(){return this._northEast.lng},getNorth:function(){return this._northEast.lat},contains:function(t){t="number"==typeof t[0]||t instanceof Z||"lat"in t?R(t):N(t);var e,i,n=this._southWest,o=this._northEast;return t instanceof O?(e=t.getSouthWest(),i=t.getNorthEast()):e=i=t,e.lat>=n.lat&&i.lat<=o.lat&&e.lng>=n.lng&&i.lng<=o.lng},intersects:function(t){t=N(t);var e=this._southWest,i=this._northEast,n=t.getSouthWest(),o=t.getNorthEast();return o.lat>=e.lat&&n.lat<=i.lat&&(o.lng>=e.lng&&n.lng<=i.lng)},overlaps:function(t){t=N(t);var e=this._southWest,i=this._northEast,n=t.getSouthWest(),o=t.getNorthEast();return o.lat>e.lat&&n.lat<i.lat&&(o.lng>e.lng&&n.lng<i.lng)},toBBoxString:function(){return[this.getWest(),this.getSouth(),this.getEast(),this.getNorth()].join(",")},equals:function(t,e){return!!t&&(t=N(t),this._southWest.equals(t.getSouthWest(),e)&&this._northEast.equals(t.getNorthEast(),e))},isValid:function(){return!(!this._southWest||!this._northEast)}},Z.prototype={equals:function(t,e){return!!t&&(t=R(t),Math.max(Math.abs(this.lat-t.lat),Math.abs(this.lng-t.lng))<=(void 0===e?1e-9:e))},toString:function(t){return"LatLng("+h(this.lat,t)+", "+h(this.lng,t)+")"},distanceTo:function(t){return H.distance(this,R(t))},wrap:function(){return H.wrapLatLng(this)},toBounds:function(t){var e=180*t/40075017,i=e/Math.cos(Math.PI/180*this.lat);return N([this.lat-e,this.lng-i],[this.lat+e,this.lng+i])},clone:function(){return new Z(this.lat,this.lng,this.alt)}};var D={latLngToPoint:function(t,e){var i=this.projection.project(t),n=this.scale(e);return this.transformation._transform(i,n)},pointToLatLng:function(t,e){var i=this.scale(e),n=this.transformation.untransform(t,i);return this.projection.unproject(n)},project:function(t){return this.projection.project(t)},unproject:function(t){return this.projection.unproject(t)},scale:function(t){return 256*Math.pow(2,t)},zoom:function(t){return Math.log(t/256)/Math.LN2},getProjectedBounds:function(t){if(this.infinite)return null;var e=this.projection.bounds,i=this.scale(t);return new I(this.transformation.transform(e.min,i),this.transformation.transform(e.max,i))},infinite:!1,wrapLatLng:function(t){var e=this.wrapLng?a(t.lng,this.wrapLng,!0):t.lng;return new Z(this.wrapLat?a(t.lat,this.wrapLat,!0):t.lat,e,t.alt)},wrapLatLngBounds:function(t){var e=t.getCenter(),i=this.wrapLatLng(e),n=e.lat-i.lat,o=e.lng-i.lng;if(0===n&&0===o)return t;var s=t.getSouthWest(),r=t.getNorthEast();return new O(new Z(s.lat-n,s.lng-o),new Z(r.lat-n,r.lng-o))}},H=e({},D,{wrapLng:[-180,180],R:6371e3,distance:function(t,e){var i=Math.PI/180,n=t.lat*i,o=e.lat*i,s=Math.sin((e.lat-t.lat)*i/2),r=Math.sin((e.lng-t.lng)*i/2),a=s*s+Math.cos(n)*Math.cos(o)*r*r,l=2*Math.atan2(Math.sqrt(a),Math.sqrt(1-a));return this.R*l}}),F=6378137,j={R:F,MAX_LATITUDE:85.0511287798,project:function(t){var e=Math.PI/180,i=this.MAX_LATITUDE,n=Math.max(Math.min(i,t.lat),-i),o=Math.sin(n*e);return new E(this.R*t.lng*e,this.R*Math.log((1+o)/(1-o))/2)},unproject:function(t){var e=180/Math.PI;return new Z((2*Math.atan(Math.exp(t.y/this.R))-Math.PI/2)*e,t.x*e/this.R)},bounds:function(){var t=F*Math.PI;return new I([-t,-t],[t,t])}()};function U(t,e,i,n){if(_(t))return this._a=t[0],this._b=t[1],this._c=t[2],void(this._d=t[3]);this._a=t,this._b=e,this._c=i,this._d=n}function W(t,e,i,n){return new U(t,e,i,n)}U.prototype={transform:function(t,e){return this._transform(t.clone(),e)},_transform:function(t,e){return t.x=(e=e||1)*(this._a*t.x+this._b),t.y=e*(this._c*t.y+this._d),t},untransform:function(t,e){return new E((t.x/(e=e||1)-this._b)/this._a,(t.y/e-this._d)/this._c)}};var q=e({},H,{code:"EPSG:3857",projection:j,transformation:function(){var t=.5/(Math.PI*j.R);return W(t,.5,-t,.5)}()}),V=e({},q,{code:"EPSG:900913"});function G(t){return document.createElementNS("http://www.w3.org/2000/svg",t)}function K(t,e){var i,n,o,s,r,a,l="";for(i=0,o=t.length;i<o;i++){for(n=0,s=(r=t[i]).length;n<s;n++)l+=(n?"L":"M")+(a=r[n]).x+" "+a.y;l+=e?$t.svg?"z":"x":""}return l||"M0 0"}var J,Y=document.documentElement.style,X="ActiveXObject"in window,Q=X&&!document.addEventListener,tt="msLaunchUri"in navigator&&!("documentMode"in document),et=zt("webkit"),it=zt("android"),nt=zt("android 2")||zt("android 3"),ot=parseInt(/WebKit\/([0-9]+)|$/.exec(navigator.userAgent)[1],10),st=it&&zt("Google")&&ot<537&&!("AudioNode"in window),rt=!!window.opera,at=!tt&&zt("chrome"),lt=zt("gecko")&&!et&&!rt&&!X,ht=!at&&zt("safari"),ct=zt("phantom"),dt="OTransition"in Y,pt=0===navigator.platform.indexOf("Win"),ut=X&&"transition"in Y,mt="WebKitCSSMatrix"in window&&"m11"in new window.WebKitCSSMatrix&&!nt,ft="MozPerspective"in Y,_t=!window.L_DISABLE_3D&&(ut||mt||ft)&&!dt&&!ct,gt="undefined"!=typeof orientation||zt("mobile"),vt=gt&&et,yt=gt&&mt,bt=!window.PointerEvent&&window.MSPointerEvent,xt=!(!window.PointerEvent&&!bt),wt="ontouchstart"in window||!!window.TouchEvent,kt=!window.L_NO_TOUCH&&(wt||xt),Ct=gt&&rt,Mt=gt&&lt,Lt=(window.devicePixelRatio||window.screen.deviceXDPI/window.screen.logicalXDPI)>1,St=function(){var t=!1;try{var e=Object.defineProperty({},"passive",{get:function(){t=!0}});window.addEventListener("testPassiveEventSupport",l,e),window.removeEventListener("testPassiveEventSupport",l,e)}catch(t){}return t}(),Tt=!!document.createElement("canvas").getContext,At=!(!document.createElementNS||!G("svg").createSVGRect),Pt=!!At&&((J=document.createElement("div")).innerHTML="<svg/>","http://www.w3.org/2000/svg"===(J.firstChild&&J.firstChild.namespaceURI)),Et=!At&&function(){try{var t=document.createElement("div");t.innerHTML='<v:shape adj="1"/>';var e=t.firstChild;return e.style.behavior="url(#default#VML)",e&&"object"==typeof e.adj}catch(t){return!1}}();function zt(t){return navigator.userAgent.toLowerCase().indexOf(t)>=0}var $t={ie:X,ielt9:Q,edge:tt,webkit:et,android:it,android23:nt,androidStock:st,opera:rt,chrome:at,gecko:lt,safari:ht,phantom:ct,opera12:dt,win:pt,ie3d:ut,webkit3d:mt,gecko3d:ft,any3d:_t,mobile:gt,mobileWebkit:vt,mobileWebkit3d:yt,msPointer:bt,pointer:xt,touch:kt,touchNative:wt,mobileOpera:Ct,mobileGecko:Mt,retina:Lt,passiveEvents:St,canvas:Tt,svg:At,vml:Et,inlineSvg:Pt,mac:0===navigator.platform.indexOf("Mac"),linux:0===navigator.platform.indexOf("Linux")},It=$t.msPointer?"MSPointerDown":"pointerdown",Bt=$t.msPointer?"MSPointerMove":"pointermove",Ot=$t.msPointer?"MSPointerUp":"pointerup",Nt=$t.msPointer?"MSPointerCancel":"pointercancel",Zt={touchstart:It,touchmove:Bt,touchend:Ot,touchcancel:Nt},Rt={touchstart:function(t,e){e.MSPOINTER_TYPE_TOUCH&&e.pointerType===e.MSPOINTER_TYPE_TOUCH&&Oe(e);qt(t,e)},touchmove:qt,touchend:qt,touchcancel:qt},Dt={},Ht=!1;function Ft(t,e,i){return"touchstart"===e&&(Ht||(document.addEventListener(It,jt,!0),document.addEventListener(Bt,Ut,!0),document.addEventListener(Ot,Wt,!0),document.addEventListener(Nt,Wt,!0),Ht=!0)),Rt[e]?(i=Rt[e].bind(this,i),t.addEventListener(Zt[e],i,!1),i):(console.warn("wrong event specified:",e),l)}function jt(t){Dt[t.pointerId]=t}function Ut(t){Dt[t.pointerId]&&(Dt[t.pointerId]=t)}function Wt(t){delete Dt[t.pointerId]}function qt(t,e){if(e.pointerType!==(e.MSPOINTER_TYPE_MOUSE||"mouse")){for(var i in e.touches=[],Dt)e.touches.push(Dt[i]);e.changedTouches=[e],t(e)}}var Vt,Gt,Kt,Jt,Yt,Xt=me(["transform","webkitTransform","OTransform","MozTransform","msTransform"]),Qt=me(["webkitTransition","transition","OTransition","MozTransition","msTransition"]),te="webkitTransition"===Qt||"OTransition"===Qt?Qt+"End":"transitionend";function ee(t){return"string"==typeof t?document.getElementById(t):t}function ie(t,e){var i=t.style[e]||t.currentStyle&&t.currentStyle[e];if((!i||"auto"===i)&&document.defaultView){var n=document.defaultView.getComputedStyle(t,null);i=n?n[e]:null}return"auto"===i?null:i}function ne(t,e,i){var n=document.createElement(t);return n.className=e||"",i&&i.appendChild(n),n}function oe(t){var e=t.parentNode;e&&e.removeChild(t)}function se(t){for(;t.firstChild;)t.removeChild(t.firstChild)}function re(t){var e=t.parentNode;e&&e.lastChild!==t&&e.appendChild(t)}function ae(t){var e=t.parentNode;e&&e.firstChild!==t&&e.insertBefore(t,e.firstChild)}function le(t,e){if(void 0!==t.classList)return t.classList.contains(e);var i=pe(t);return i.length>0&&new RegExp("(^|\\s)"+e+"(\\s|$)").test(i)}function he(t,e){if(void 0!==t.classList)for(var i=d(e),n=0,o=i.length;n<o;n++)t.classList.add(i[n]);else if(!le(t,e)){var s=pe(t);de(t,(s?s+" ":"")+e)}}function ce(t,e){void 0!==t.classList?t.classList.remove(e):de(t,c((" "+pe(t)+" ").replace(" "+e+" "," ")))}function de(t,e){void 0===t.className.baseVal?t.className=e:t.className.baseVal=e}function pe(t){return t.correspondingElement&&(t=t.correspondingElement),void 0===t.className.baseVal?t.className:t.className.baseVal}function ue(t,e){"opacity"in t.style?t.style.opacity=e:"filter"in t.style&&function(t,e){var i=!1,n="DXImageTransform.Microsoft.Alpha";try{i=t.filters.item(n)}catch(t){if(1===e)return}e=Math.round(100*e),i?(i.Enabled=100!==e,i.Opacity=e):t.style.filter+=" progid:"+n+"(opacity="+e+")"}(t,e)}function me(t){for(var e=document.documentElement.style,i=0;i<t.length;i++)if(t[i]in e)return t[i];return!1}function fe(t,e,i){var n=e||new E(0,0);t.style[Xt]=($t.ie3d?"translate("+n.x+"px,"+n.y+"px)":"translate3d("+n.x+"px,"+n.y+"px,0)")+(i?" scale("+i+")":"")}function _e(t,e){t._leaflet_pos=e,$t.any3d?fe(t,e):(t.style.left=e.x+"px",t.style.top=e.y+"px")}function ge(t){return t._leaflet_pos||new E(0,0)}if("onselectstart"in document)Vt=function(){Le(window,"selectstart",Oe)},Gt=function(){Te(window,"selectstart",Oe)};else{var ve=me(["userSelect","WebkitUserSelect","OUserSelect","MozUserSelect","msUserSelect"]);Vt=function(){if(ve){var t=document.documentElement.style;Kt=t[ve],t[ve]="none"}},Gt=function(){ve&&(document.documentElement.style[ve]=Kt,Kt=void 0)}}function ye(){Le(window,"dragstart",Oe)}function be(){Te(window,"dragstart",Oe)}function xe(t){for(;-1===t.tabIndex;)t=t.parentNode;t.style&&(we(),Jt=t,Yt=t.style.outlineStyle,t.style.outlineStyle="none",Le(window,"keydown",we))}function we(){Jt&&(Jt.style.outlineStyle=Yt,Jt=void 0,Yt=void 0,Te(window,"keydown",we))}function ke(t){do{t=t.parentNode}while(!(t.offsetWidth&&t.offsetHeight||t===document.body));return t}function Ce(t){var e=t.getBoundingClientRect();return{x:e.width/t.offsetWidth||1,y:e.height/t.offsetHeight||1,boundingClientRect:e}}var Me={__proto__:null,TRANSFORM:Xt,TRANSITION:Qt,TRANSITION_END:te,get:ee,getStyle:ie,create:ne,remove:oe,empty:se,toFront:re,toBack:ae,hasClass:le,addClass:he,removeClass:ce,setClass:de,getClass:pe,setOpacity:ue,testProp:me,setTransform:fe,setPosition:_e,getPosition:ge,get disableTextSelection(){return Vt},get enableTextSelection(){return Gt},disableImageDrag:ye,enableImageDrag:be,preventOutline:xe,restoreOutline:we,getSizedParentNode:ke,getScale:Ce};function Le(t,e,i,n){if(e&&"object"==typeof e)for(var o in e)Ee(t,o,e[o],i);else for(var s=0,r=(e=d(e)).length;s<r;s++)Ee(t,e[s],i,n);return this}var Se="_leaflet_events";function Te(t,e,i,n){if(1===arguments.length)Ae(t),delete t[Se];else if(e&&"object"==typeof e)for(var o in e)ze(t,o,e[o],i);else if(e=d(e),2===arguments.length)Ae(t,function(t){return-1!==g(e,t)});else for(var s=0,r=e.length;s<r;s++)ze(t,e[s],i,n);return this}function Ae(t,e){for(var i in t[Se]){var n=i.split(/\d/)[0];e&&!e(n)||ze(t,n,null,null,i)}}var Pe={mouseenter:"mouseover",mouseleave:"mouseout",wheel:!("onwheel"in window)&&"mousewheel"};function Ee(t,e,i,n){var o=e+s(i)+(n?"_"+s(n):"");if(t[Se]&&t[Se][o])return this;var r=function(e){return i.call(n||t,e||window.event)},a=r;!$t.touchNative&&$t.pointer&&0===e.indexOf("touch")?r=Ft(t,e,r):$t.touch&&"dblclick"===e?r=function(t,e){t.addEventListener("dblclick",e);var i,n=0;function o(t){if(1===t.detail){if("mouse"!==t.pointerType&&(!t.sourceCapabilities||t.sourceCapabilities.firesTouchEvents)){var o=Ze(t);if(!o.some(function(t){return t instanceof HTMLLabelElement&&t.attributes.for})||o.some(function(t){return t instanceof HTMLInputElement||t instanceof HTMLSelectElement})){var s=Date.now();s-n<=200?2===++i&&e(function(t){var e,i,n={};for(i in t)n[i]=(e=t[i])&&e.bind?e.bind(t):e;return t=n,n.type="dblclick",n.detail=2,n.isTrusted=!1,n._simulated=!0,n}(t)):i=1,n=s}}}else i=t.detail}return t.addEventListener("click",o),{dblclick:e,simDblclick:o}}(t,r):"addEventListener"in t?"touchstart"===e||"touchmove"===e||"wheel"===e||"mousewheel"===e?t.addEventListener(Pe[e]||e,r,!!$t.passiveEvents&&{passive:!1}):"mouseenter"===e||"mouseleave"===e?(r=function(e){e=e||window.event,Fe(t,e)&&a(e)},t.addEventListener(Pe[e],r,!1)):t.addEventListener(e,a,!1):t.attachEvent("on"+e,r),t[Se]=t[Se]||{},t[Se][o]=r}function ze(t,e,i,n,o){o=o||e+s(i)+(n?"_"+s(n):"");var r=t[Se]&&t[Se][o];if(!r)return this;!$t.touchNative&&$t.pointer&&0===e.indexOf("touch")?function(t,e,i){Zt[e]?t.removeEventListener(Zt[e],i,!1):console.warn("wrong event specified:",e)}(t,e,r):$t.touch&&"dblclick"===e?function(t,e){t.removeEventListener("dblclick",e.dblclick),t.removeEventListener("click",e.simDblclick)}(t,r):"removeEventListener"in t?t.removeEventListener(Pe[e]||e,r,!1):t.detachEvent("on"+e,r),t[Se][o]=null}function $e(t){return t.stopPropagation?t.stopPropagation():t.originalEvent?t.originalEvent._stopped=!0:t.cancelBubble=!0,this}function Ie(t){return Ee(t,"wheel",$e),this}function Be(t){return Le(t,"mousedown touchstart dblclick contextmenu",$e),t._leaflet_disable_click=!0,this}function Oe(t){return t.preventDefault?t.preventDefault():t.returnValue=!1,this}function Ne(t){return Oe(t),$e(t),this}function Ze(t){if(t.composedPath)return t.composedPath();for(var e=[],i=t.target;i;)e.push(i),i=i.parentNode;return e}function Re(t,e){if(!e)return new E(t.clientX,t.clientY);var i=Ce(e),n=i.boundingClientRect;return new E((t.clientX-n.left)/i.x-e.clientLeft,(t.clientY-n.top)/i.y-e.clientTop)}var De=$t.linux&&$t.chrome?window.devicePixelRatio:$t.mac?3*window.devicePixelRatio:window.devicePixelRatio>0?2*window.devicePixelRatio:1;function He(t){return $t.edge?t.wheelDeltaY/2:t.deltaY&&0===t.deltaMode?-t.deltaY/De:t.deltaY&&1===t.deltaMode?20*-t.deltaY:t.deltaY&&2===t.deltaMode?60*-t.deltaY:t.deltaX||t.deltaZ?0:t.wheelDelta?(t.wheelDeltaY||t.wheelDelta)/2:t.detail&&Math.abs(t.detail)<32765?20*-t.detail:t.detail?t.detail/-32765*60:0}function Fe(t,e){var i=e.relatedTarget;if(!i)return!0;try{for(;i&&i!==t;)i=i.parentNode}catch(t){return!1}return i!==t}var je={__proto__:null,on:Le,off:Te,stopPropagation:$e,disableScrollPropagation:Ie,disableClickPropagation:Be,preventDefault:Oe,stop:Ne,getPropagationPath:Ze,getMousePosition:Re,getWheelDelta:He,isExternalTarget:Fe,addListener:Le,removeListener:Te},Ue=P.extend({run:function(t,e,i,n){this.stop(),this._el=t,this._inProgress=!0,this._duration=i||.25,this._easeOutPower=1/Math.max(n||.5,.2),this._startPos=ge(t),this._offset=e.subtract(this._startPos),this._startTime=+new Date,this.fire("start"),this._animate()},stop:function(){this._inProgress&&(this._step(!0),this._complete())},_animate:function(){this._animId=C(this._animate,this),this._step()},_step:function(t){var e=+new Date-this._startTime,i=1e3*this._duration;e<i?this._runFrame(this._easeOut(e/i),t):(this._runFrame(1),this._complete())},_runFrame:function(t,e){var i=this._startPos.add(this._offset.multiplyBy(t));e&&i._round(),_e(this._el,i),this.fire("step")},_complete:function(){M(this._animId),this._inProgress=!1,this.fire("end")},_easeOut:function(t){return 1-Math.pow(1-t,this._easeOutPower)}}),We=P.extend({options:{crs:q,center:void 0,zoom:void 0,minZoom:void 0,maxZoom:void 0,layers:[],maxBounds:void 0,renderer:void 0,zoomAnimation:!0,zoomAnimationThreshold:4,fadeAnimation:!0,markerZoomAnimation:!0,transform3DLimit:8388608,zoomSnap:1,zoomDelta:1,trackResize:!0},initialize:function(t,e){e=p(this,e),this._handlers=[],this._layers={},this._zoomBoundLayers={},this._sizeChanged=!0,this._initContainer(t),this._initLayout(),this._onResize=n(this._onResize,this),this._initEvents(),e.maxBounds&&this.setMaxBounds(e.maxBounds),void 0!==e.zoom&&(this._zoom=this._limitZoom(e.zoom)),e.center&&void 0!==e.zoom&&this.setView(R(e.center),e.zoom,{reset:!0}),this.callInitHooks(),this._zoomAnimated=Qt&&$t.any3d&&!$t.mobileOpera&&this.options.zoomAnimation,this._zoomAnimated&&(this._createAnimProxy(),Le(this._proxy,te,this._catchTransitionEnd,this)),this._addLayers(this.options.layers)},setView:function(t,i,n){if((i=void 0===i?this._zoom:this._limitZoom(i),t=this._limitCenter(R(t),i,this.options.maxBounds),n=n||{},this._stop(),this._loaded&&!n.reset&&!0!==n)&&(void 0!==n.animate&&(n.zoom=e({animate:n.animate},n.zoom),n.pan=e({animate:n.animate,duration:n.duration},n.pan)),this._zoom!==i?this._tryAnimatedZoom&&this._tryAnimatedZoom(t,i,n.zoom):this._tryAnimatedPan(t,n.pan)))return clearTimeout(this._sizeTimer),this;return this._resetView(t,i,n.pan&&n.pan.noMoveStart),this},setZoom:function(t,e){return this._loaded?this.setView(this.getCenter(),t,{zoom:e}):(this._zoom=t,this)},zoomIn:function(t,e){return this.setZoom(this._zoom+(t=t||($t.any3d?this.options.zoomDelta:1)),e)},zoomOut:function(t,e){return this.setZoom(this._zoom-(t=t||($t.any3d?this.options.zoomDelta:1)),e)},setZoomAround:function(t,e,i){var n=this.getZoomScale(e),o=this.getSize().divideBy(2),s=(t instanceof E?t:this.latLngToContainerPoint(t)).subtract(o).multiplyBy(1-1/n),r=this.containerPointToLatLng(o.add(s));return this.setView(r,e,{zoom:i})},_getBoundsCenterZoom:function(t,e){e=e||{},t=t.getBounds?t.getBounds():N(t);var i=$(e.paddingTopLeft||e.padding||[0,0]),n=$(e.paddingBottomRight||e.padding||[0,0]),o=this.getBoundsZoom(t,!1,i.add(n));if((o="number"==typeof e.maxZoom?Math.min(e.maxZoom,o):o)===1/0)return{center:t.getCenter(),zoom:o};var s=n.subtract(i).divideBy(2),r=this.project(t.getSouthWest(),o),a=this.project(t.getNorthEast(),o);return{center:this.unproject(r.add(a).divideBy(2).add(s),o),zoom:o}},fitBounds:function(t,e){if(!(t=N(t)).isValid())throw new Error("Bounds are not valid.");var i=this._getBoundsCenterZoom(t,e);return this.setView(i.center,i.zoom,e)},fitWorld:function(t){return this.fitBounds([[-90,-180],[90,180]],t)},panTo:function(t,e){return this.setView(t,this._zoom,{pan:e})},panBy:function(t,e){if(e=e||{},!(t=$(t).round()).x&&!t.y)return this.fire("moveend");if(!0!==e.animate&&!this.getSize().contains(t))return this._resetView(this.unproject(this.project(this.getCenter()).add(t)),this.getZoom()),this;if(this._panAnim||(this._panAnim=new Ue,this._panAnim.on({step:this._onPanTransitionStep,end:this._onPanTransitionEnd},this)),e.noMoveStart||this.fire("movestart"),!1!==e.animate){he(this._mapPane,"leaflet-pan-anim");var i=this._getMapPanePos().subtract(t).round();this._panAnim.run(this._mapPane,i,e.duration||.25,e.easeLinearity)}else this._rawPanBy(t),this.fire("move").fire("moveend");return this},flyTo:function(t,e,i){if(!1===(i=i||{}).animate||!$t.any3d)return this.setView(t,e,i);this._stop();var n=this.project(this.getCenter()),o=this.project(t),s=this.getSize(),r=this._zoom;t=R(t),e=void 0===e?r:e;var a=Math.max(s.x,s.y),l=a*this.getZoomScale(r,e),h=o.distanceTo(n)||1,c=1.42,d=2.0164;function p(t){var e=(l*l-a*a+(t?-1:1)*d*d*h*h)/(2*(t?l:a)*d*h),i=Math.sqrt(e*e+1)-e;return i<1e-9?-18:Math.log(i)}function u(t){return(Math.exp(t)-Math.exp(-t))/2}function m(t){return(Math.exp(t)+Math.exp(-t))/2}var f=p(0);function _(t){return a*(m(f)*function(t){return u(t)/m(t)}(f+c*t)-u(f))/d}var g=Date.now(),v=(p(1)-f)/c,y=i.duration?1e3*i.duration:1e3*v*.8;return this._moveStart(!0,i.noMoveStart),function i(){var s=(Date.now()-g)/y,l=function(t){return 1-Math.pow(1-t,1.5)}(s)*v;s<=1?(this._flyToFrame=C(i,this),this._move(this.unproject(n.add(o.subtract(n).multiplyBy(_(l)/h)),r),this.getScaleZoom(a/function(t){return a*(m(f)/m(f+c*t))}(l),r),{flyTo:!0})):this._move(t,e)._moveEnd(!0)}.call(this),this},flyToBounds:function(t,e){var i=this._getBoundsCenterZoom(t,e);return this.flyTo(i.center,i.zoom,e)},setMaxBounds:function(t){return t=N(t),this.listens("moveend",this._panInsideMaxBounds)&&this.off("moveend",this._panInsideMaxBounds),t.isValid()?(this.options.maxBounds=t,this._loaded&&this._panInsideMaxBounds(),this.on("moveend",this._panInsideMaxBounds)):(this.options.maxBounds=null,this)},setMinZoom:function(t){var e=this.options.minZoom;return this.options.minZoom=t,this._loaded&&e!==t&&(this.fire("zoomlevelschange"),this.getZoom()<this.options.minZoom)?this.setZoom(t):this},setMaxZoom:function(t){var e=this.options.maxZoom;return this.options.maxZoom=t,this._loaded&&e!==t&&(this.fire("zoomlevelschange"),this.getZoom()>this.options.maxZoom)?this.setZoom(t):this},panInsideBounds:function(t,e){this._enforcingBounds=!0;var i=this.getCenter(),n=this._limitCenter(i,this._zoom,N(t));return i.equals(n)||this.panTo(n,e),this._enforcingBounds=!1,this},panInside:function(t,e){var i=$((e=e||{}).paddingTopLeft||e.padding||[0,0]),n=$(e.paddingBottomRight||e.padding||[0,0]),o=this.project(this.getCenter()),s=this.project(t),r=this.getPixelBounds(),a=B([r.min.add(i),r.max.subtract(n)]),l=a.getSize();if(!a.contains(s)){this._enforcingBounds=!0;var h=s.subtract(a.getCenter()),c=a.extend(s).getSize().subtract(l);o.x+=h.x<0?-c.x:c.x,o.y+=h.y<0?-c.y:c.y,this.panTo(this.unproject(o),e),this._enforcingBounds=!1}return this},invalidateSize:function(t){if(!this._loaded)return this;t=e({animate:!1,pan:!0},!0===t?{animate:!0}:t);var i=this.getSize();this._sizeChanged=!0,this._lastCenter=null;var o=this.getSize(),s=i.divideBy(2).round(),r=o.divideBy(2).round(),a=s.subtract(r);return a.x||a.y?(t.animate&&t.pan?this.panBy(a):(t.pan&&this._rawPanBy(a),this.fire("move"),t.debounceMoveend?(clearTimeout(this._sizeTimer),this._sizeTimer=setTimeout(n(this.fire,this,"moveend"),200)):this.fire("moveend")),this.fire("resize",{oldSize:i,newSize:o})):this},stop:function(){return this.setZoom(this._limitZoom(this._zoom)),this.options.zoomSnap||this.fire("viewreset"),this._stop()},locate:function(t){if(t=this._locateOptions=e({timeout:1e4,watch:!1},t),!("geolocation"in navigator))return this._handleGeolocationError({code:0,message:"Geolocation not supported."}),this;var i=n(this._handleGeolocationResponse,this),o=n(this._handleGeolocationError,this);return t.watch?this._locationWatchId=navigator.geolocation.watchPosition(i,o,t):navigator.geolocation.getCurrentPosition(i,o,t),this},stopLocate:function(){return navigator.geolocation&&navigator.geolocation.clearWatch&&navigator.geolocation.clearWatch(this._locationWatchId),this._locateOptions&&(this._locateOptions.setView=!1),this},_handleGeolocationError:function(t){if(this._container._leaflet_id){var e=t.code,i=t.message||(1===e?"permission denied":2===e?"position unavailable":"timeout");this._locateOptions.setView&&!this._loaded&&this.fitWorld(),this.fire("locationerror",{code:e,message:"Geolocation error: "+i+"."})}},_handleGeolocationResponse:function(t){if(this._container._leaflet_id){var e=new Z(t.coords.latitude,t.coords.longitude),i=e.toBounds(2*t.coords.accuracy),n=this._locateOptions;if(n.setView){var o=this.getBoundsZoom(i);this.setView(e,n.maxZoom?Math.min(o,n.maxZoom):o)}var s={latlng:e,bounds:i,timestamp:t.timestamp};for(var r in t.coords)"number"==typeof t.coords[r]&&(s[r]=t.coords[r]);this.fire("locationfound",s)}},addHandler:function(t,e){if(!e)return this;var i=this[t]=new e(this);return this._handlers.push(i),this.options[t]&&i.enable(),this},remove:function(){if(this._initEvents(!0),this.options.maxBounds&&this.off("moveend",this._panInsideMaxBounds),this._containerId!==this._container._leaflet_id)throw new Error("Map container is being reused by another instance");try{delete this._container._leaflet_id,delete this._containerId}catch(t){this._container._leaflet_id=void 0,this._containerId=void 0}var t;for(t in void 0!==this._locationWatchId&&this.stopLocate(),this._stop(),oe(this._mapPane),this._clearControlPos&&this._clearControlPos(),this._resizeRequest&&(M(this._resizeRequest),this._resizeRequest=null),this._clearHandlers(),this._loaded&&this.fire("unload"),this._layers)this._layers[t].remove();for(t in this._panes)oe(this._panes[t]);return this._layers=[],this._panes=[],delete this._mapPane,delete this._renderer,this},createPane:function(t,e){var i=ne("div","leaflet-pane"+(t?" leaflet-"+t.replace("Pane","")+"-pane":""),e||this._mapPane);return t&&(this._panes[t]=i),i},getCenter:function(){return this._checkIfLoaded(),this._lastCenter&&!this._moved()?this._lastCenter.clone():this.layerPointToLatLng(this._getCenterLayerPoint())},getZoom:function(){return this._zoom},getBounds:function(){var t=this.getPixelBounds();return new O(this.unproject(t.getBottomLeft()),this.unproject(t.getTopRight()))},getMinZoom:function(){return void 0===this.options.minZoom?this._layersMinZoom||0:this.options.minZoom},getMaxZoom:function(){return void 0===this.options.maxZoom?void 0===this._layersMaxZoom?1/0:this._layersMaxZoom:this.options.maxZoom},getBoundsZoom:function(t,e,i){t=N(t),i=$(i||[0,0]);var n=this.getZoom()||0,o=this.getMinZoom(),s=this.getMaxZoom(),r=t.getNorthWest(),a=t.getSouthEast(),l=this.getSize().subtract(i),h=B(this.project(a,n),this.project(r,n)).getSize(),c=$t.any3d?this.options.zoomSnap:1,d=l.x/h.x,p=l.y/h.y,u=e?Math.max(d,p):Math.min(d,p);return n=this.getScaleZoom(u,n),c&&(n=Math.round(n/(c/100))*(c/100),n=e?Math.ceil(n/c)*c:Math.floor(n/c)*c),Math.max(o,Math.min(s,n))},getSize:function(){return this._size&&!this._sizeChanged||(this._size=new E(this._container.clientWidth||0,this._container.clientHeight||0),this._sizeChanged=!1),this._size.clone()},getPixelBounds:function(t,e){var i=this._getTopLeftPoint(t,e);return new I(i,i.add(this.getSize()))},getPixelOrigin:function(){return this._checkIfLoaded(),this._pixelOrigin},getPixelWorldBounds:function(t){return this.options.crs.getProjectedBounds(void 0===t?this.getZoom():t)},getPane:function(t){return"string"==typeof t?this._panes[t]:t},getPanes:function(){return this._panes},getContainer:function(){return this._container},getZoomScale:function(t,e){var i=this.options.crs;return e=void 0===e?this._zoom:e,i.scale(t)/i.scale(e)},getScaleZoom:function(t,e){var i=this.options.crs,n=i.zoom(t*i.scale(e=void 0===e?this._zoom:e));return isNaN(n)?1/0:n},project:function(t,e){return e=void 0===e?this._zoom:e,this.options.crs.latLngToPoint(R(t),e)},unproject:function(t,e){return e=void 0===e?this._zoom:e,this.options.crs.pointToLatLng($(t),e)},layerPointToLatLng:function(t){var e=$(t).add(this.getPixelOrigin());return this.unproject(e)},latLngToLayerPoint:function(t){return this.project(R(t))._round()._subtract(this.getPixelOrigin())},wrapLatLng:function(t){return this.options.crs.wrapLatLng(R(t))},wrapLatLngBounds:function(t){return this.options.crs.wrapLatLngBounds(N(t))},distance:function(t,e){return this.options.crs.distance(R(t),R(e))},containerPointToLayerPoint:function(t){return $(t).subtract(this._getMapPanePos())},layerPointToContainerPoint:function(t){return $(t).add(this._getMapPanePos())},containerPointToLatLng:function(t){var e=this.containerPointToLayerPoint($(t));return this.layerPointToLatLng(e)},latLngToContainerPoint:function(t){return this.layerPointToContainerPoint(this.latLngToLayerPoint(R(t)))},mouseEventToContainerPoint:function(t){return Re(t,this._container)},mouseEventToLayerPoint:function(t){return this.containerPointToLayerPoint(this.mouseEventToContainerPoint(t))},mouseEventToLatLng:function(t){return this.layerPointToLatLng(this.mouseEventToLayerPoint(t))},_initContainer:function(t){var e=this._container=ee(t);if(!e)throw new Error("Map container not found.");if(e._leaflet_id)throw new Error("Map container is already initialized.");Le(e,"scroll",this._onScroll,this),this._containerId=s(e)},_initLayout:function(){var t=this._container;this._fadeAnimated=this.options.fadeAnimation&&$t.any3d,he(t,"leaflet-container"+($t.touch?" leaflet-touch":"")+($t.retina?" leaflet-retina":"")+($t.ielt9?" leaflet-oldie":"")+($t.safari?" leaflet-safari":"")+(this._fadeAnimated?" leaflet-fade-anim":""));var e=ie(t,"position");"absolute"!==e&&"relative"!==e&&"fixed"!==e&&"sticky"!==e&&(t.style.position="relative"),this._initPanes(),this._initControlPos&&this._initControlPos()},_initPanes:function(){var t=this._panes={};this._paneRenderers={},this._mapPane=this.createPane("mapPane",this._container),_e(this._mapPane,new E(0,0)),this.createPane("tilePane"),this.createPane("overlayPane"),this.createPane("shadowPane"),this.createPane("markerPane"),this.createPane("tooltipPane"),this.createPane("popupPane"),this.options.markerZoomAnimation||(he(t.markerPane,"leaflet-zoom-hide"),he(t.shadowPane,"leaflet-zoom-hide"))},_resetView:function(t,e,i){_e(this._mapPane,new E(0,0));var n=!this._loaded;this._loaded=!0,e=this._limitZoom(e),this.fire("viewprereset");var o=this._zoom!==e;this._moveStart(o,i)._move(t,e)._moveEnd(o),this.fire("viewreset"),n&&this.fire("load")},_moveStart:function(t,e){return t&&this.fire("zoomstart"),e||this.fire("movestart"),this},_move:function(t,e,i,n){void 0===e&&(e=this._zoom);var o=this._zoom!==e;return this._zoom=e,this._lastCenter=t,this._pixelOrigin=this._getNewPixelOrigin(t),n?i&&i.pinch&&this.fire("zoom",i):((o||i&&i.pinch)&&this.fire("zoom",i),this.fire("move",i)),this},_moveEnd:function(t){return t&&this.fire("zoomend"),this.fire("moveend")},_stop:function(){return M(this._flyToFrame),this._panAnim&&this._panAnim.stop(),this},_rawPanBy:function(t){_e(this._mapPane,this._getMapPanePos().subtract(t))},_getZoomSpan:function(){return this.getMaxZoom()-this.getMinZoom()},_panInsideMaxBounds:function(){this._enforcingBounds||this.panInsideBounds(this.options.maxBounds)},_checkIfLoaded:function(){if(!this._loaded)throw new Error("Set map center and zoom first.")},_initEvents:function(t){this._targets={},this._targets[s(this._container)]=this;var e=t?Te:Le;e(this._container,"click dblclick mousedown mouseup mouseover mouseout mousemove contextmenu keypress keydown keyup",this._handleDOMEvent,this),this.options.trackResize&&e(window,"resize",this._onResize,this),$t.any3d&&this.options.transform3DLimit&&(t?this.off:this.on).call(this,"moveend",this._onMoveEnd)},_onResize:function(){M(this._resizeRequest),this._resizeRequest=C(function(){this.invalidateSize({debounceMoveend:!0})},this)},_onScroll:function(){this._container.scrollTop=0,this._container.scrollLeft=0},_onMoveEnd:function(){var t=this._getMapPanePos();Math.max(Math.abs(t.x),Math.abs(t.y))>=this.options.transform3DLimit&&this._resetView(this.getCenter(),this.getZoom())},_findEventTargets:function(t,e){for(var i,n=[],o="mouseout"===e||"mouseover"===e,r=t.target||t.srcElement,a=!1;r;){if((i=this._targets[s(r)])&&("click"===e||"preclick"===e)&&this._draggableMoved(i)){a=!0;break}if(i&&i.listens(e,!0)){if(o&&!Fe(r,t))break;if(n.push(i),o)break}if(r===this._container)break;r=r.parentNode}return n.length||a||o||!this.listens(e,!0)||(n=[this]),n},_isClickDisabled:function(t){for(;t&&t!==this._container;){if(t._leaflet_disable_click)return!0;t=t.parentNode}},_handleDOMEvent:function(t){var e=t.target||t.srcElement;if(!(!this._loaded||e._leaflet_disable_events||"click"===t.type&&this._isClickDisabled(e))){var i=t.type;"mousedown"===i&&xe(e),this._fireDOMEvent(t,i)}},_mouseEvents:["click","dblclick","mouseover","mouseout","contextmenu"],_fireDOMEvent:function(t,i,n){if("click"===t.type){var o=e({},t);o.type="preclick",this._fireDOMEvent(o,o.type,n)}var s=this._findEventTargets(t,i);if(n){for(var r=[],a=0;a<n.length;a++)n[a].listens(i,!0)&&r.push(n[a]);s=r.concat(s)}if(s.length){"contextmenu"===i&&Oe(t);var l=s[0],h={originalEvent:t};if("keypress"!==t.type&&"keydown"!==t.type&&"keyup"!==t.type){var c=l.getLatLng&&(!l._radius||l._radius<=10);h.containerPoint=c?this.latLngToContainerPoint(l.getLatLng()):this.mouseEventToContainerPoint(t),h.layerPoint=this.containerPointToLayerPoint(h.containerPoint),h.latlng=c?l.getLatLng():this.layerPointToLatLng(h.layerPoint)}for(a=0;a<s.length;a++)if(s[a].fire(i,h,!0),h.originalEvent._stopped||!1===s[a].options.bubblingMouseEvents&&-1!==g(this._mouseEvents,i))return}},_draggableMoved:function(t){return(t=t.dragging&&t.dragging.enabled()?t:this).dragging&&t.dragging.moved()||this.boxZoom&&this.boxZoom.moved()},_clearHandlers:function(){for(var t=0,e=this._handlers.length;t<e;t++)this._handlers[t].disable()},whenReady:function(t,e){return this._loaded?t.call(e||this,{target:this}):this.on("load",t,e),this},_getMapPanePos:function(){return ge(this._mapPane)||new E(0,0)},_moved:function(){var t=this._getMapPanePos();return t&&!t.equals([0,0])},_getTopLeftPoint:function(t,e){return(t&&void 0!==e?this._getNewPixelOrigin(t,e):this.getPixelOrigin()).subtract(this._getMapPanePos())},_getNewPixelOrigin:function(t,e){var i=this.getSize()._divideBy(2);return this.project(t,e)._subtract(i)._add(this._getMapPanePos())._round()},_latLngToNewLayerPoint:function(t,e,i){var n=this._getNewPixelOrigin(i,e);return this.project(t,e)._subtract(n)},_latLngBoundsToNewLayerBounds:function(t,e,i){var n=this._getNewPixelOrigin(i,e);return B([this.project(t.getSouthWest(),e)._subtract(n),this.project(t.getNorthWest(),e)._subtract(n),this.project(t.getSouthEast(),e)._subtract(n),this.project(t.getNorthEast(),e)._subtract(n)])},_getCenterLayerPoint:function(){return this.containerPointToLayerPoint(this.getSize()._divideBy(2))},_getCenterOffset:function(t){return this.latLngToLayerPoint(t).subtract(this._getCenterLayerPoint())},_limitCenter:function(t,e,i){if(!i)return t;var n=this.project(t,e),o=this.getSize().divideBy(2),s=new I(n.subtract(o),n.add(o)),r=this._getBoundsOffset(s,i,e);return Math.abs(r.x)<=1&&Math.abs(r.y)<=1?t:this.unproject(n.add(r),e)},_limitOffset:function(t,e){if(!e)return t;var i=this.getPixelBounds(),n=new I(i.min.add(t),i.max.add(t));return t.add(this._getBoundsOffset(n,e))},_getBoundsOffset:function(t,e,i){var n=B(this.project(e.getNorthEast(),i),this.project(e.getSouthWest(),i)),o=n.min.subtract(t.min),s=n.max.subtract(t.max);return new E(this._rebound(o.x,-s.x),this._rebound(o.y,-s.y))},_rebound:function(t,e){return t+e>0?Math.round(t-e)/2:Math.max(0,Math.ceil(t))-Math.max(0,Math.floor(e))},_limitZoom:function(t){var e=this.getMinZoom(),i=this.getMaxZoom(),n=$t.any3d?this.options.zoomSnap:1;return n&&(t=Math.round(t/n)*n),Math.max(e,Math.min(i,t))},_onPanTransitionStep:function(){this.fire("move")},_onPanTransitionEnd:function(){ce(this._mapPane,"leaflet-pan-anim"),this.fire("moveend")},_tryAnimatedPan:function(t,e){var i=this._getCenterOffset(t)._trunc();return!(!0!==(e&&e.animate)&&!this.getSize().contains(i))&&(this.panBy(i,e),!0)},_createAnimProxy:function(){var t=this._proxy=ne("div","leaflet-proxy leaflet-zoom-animated");this._panes.mapPane.appendChild(t),this.on("zoomanim",function(t){var e=Xt,i=this._proxy.style[e];fe(this._proxy,this.project(t.center,t.zoom),this.getZoomScale(t.zoom,1)),i===this._proxy.style[e]&&this._animatingZoom&&this._onZoomTransitionEnd()},this),this.on("load moveend",this._animMoveEnd,this),this._on("unload",this._destroyAnimProxy,this)},_destroyAnimProxy:function(){oe(this._proxy),this.off("load moveend",this._animMoveEnd,this),delete this._proxy},_animMoveEnd:function(){var t=this.getCenter(),e=this.getZoom();fe(this._proxy,this.project(t,e),this.getZoomScale(e,1))},_catchTransitionEnd:function(t){this._animatingZoom&&t.propertyName.indexOf("transform")>=0&&this._onZoomTransitionEnd()},_nothingToAnimate:function(){return!this._container.getElementsByClassName("leaflet-zoom-animated").length},_tryAnimatedZoom:function(t,e,i){if(this._animatingZoom)return!0;if(i=i||{},!this._zoomAnimated||!1===i.animate||this._nothingToAnimate()||Math.abs(e-this._zoom)>this.options.zoomAnimationThreshold)return!1;var n=this.getZoomScale(e),o=this._getCenterOffset(t)._divideBy(1-1/n);return!(!0!==i.animate&&!this.getSize().contains(o))&&(C(function(){this._moveStart(!0,i.noMoveStart||!1)._animateZoom(t,e,!0)},this),!0)},_animateZoom:function(t,e,i,o){this._mapPane&&(i&&(this._animatingZoom=!0,this._animateToCenter=t,this._animateToZoom=e,he(this._mapPane,"leaflet-zoom-anim")),this.fire("zoomanim",{center:t,zoom:e,noUpdate:o}),this._tempFireZoomEvent||(this._tempFireZoomEvent=this._zoom!==this._animateToZoom),this._move(this._animateToCenter,this._animateToZoom,void 0,!0),setTimeout(n(this._onZoomTransitionEnd,this),250))},_onZoomTransitionEnd:function(){this._animatingZoom&&(this._mapPane&&ce(this._mapPane,"leaflet-zoom-anim"),this._animatingZoom=!1,this._move(this._animateToCenter,this._animateToZoom,void 0,!0),this._tempFireZoomEvent&&this.fire("zoom"),delete this._tempFireZoomEvent,this.fire("move"),this._moveEnd(!0))}});var qe=T.extend({options:{position:"topright"},initialize:function(t){p(this,t)},getPosition:function(){return this.options.position},setPosition:function(t){var e=this._map;return e&&e.removeControl(this),this.options.position=t,e&&e.addControl(this),this},getContainer:function(){return this._container},addTo:function(t){this.remove(),this._map=t;var e=this._container=this.onAdd(t),i=this.getPosition(),n=t._controlCorners[i];return he(e,"leaflet-control"),-1!==i.indexOf("bottom")?n.insertBefore(e,n.firstChild):n.appendChild(e),this._map.on("unload",this.remove,this),this},remove:function(){return this._map?(oe(this._container),this.onRemove&&this.onRemove(this._map),this._map.off("unload",this.remove,this),this._map=null,this):this},_refocusOnMap:function(t){this._map&&t&&t.screenX>0&&t.screenY>0&&this._map.getContainer().focus()}}),Ve=function(t){return new qe(t)};We.include({addControl:function(t){return t.addTo(this),this},removeControl:function(t){return t.remove(),this},_initControlPos:function(){var t=this._controlCorners={},e="leaflet-",i=this._controlContainer=ne("div",e+"control-container",this._container);function n(n,o){t[n+o]=ne("div",e+n+" "+e+o,i)}n("top","left"),n("top","right"),n("bottom","left"),n("bottom","right")},_clearControlPos:function(){for(var t in this._controlCorners)oe(this._controlCorners[t]);oe(this._controlContainer),delete this._controlCorners,delete this._controlContainer}});var Ge=qe.extend({options:{collapsed:!0,position:"topright",autoZIndex:!0,hideSingleBase:!1,sortLayers:!1,sortFunction:function(t,e,i,n){return i<n?-1:n<i?1:0}},initialize:function(t,e,i){for(var n in p(this,i),this._layerControlInputs=[],this._layers=[],this._lastZIndex=0,this._handlingClick=!1,this._preventClick=!1,t)this._addLayer(t[n],n);for(n in e)this._addLayer(e[n],n,!0)},onAdd:function(t){this._initLayout(),this._update(),this._map=t,t.on("zoomend",this._checkDisabledLayers,this);for(var e=0;e<this._layers.length;e++)this._layers[e].layer.on("add remove",this._onLayerChange,this);return this._container},addTo:function(t){return qe.prototype.addTo.call(this,t),this._expandIfNotCollapsed()},onRemove:function(){this._map.off("zoomend",this._checkDisabledLayers,this);for(var t=0;t<this._layers.length;t++)this._layers[t].layer.off("add remove",this._onLayerChange,this)},addBaseLayer:function(t,e){return this._addLayer(t,e),this._map?this._update():this},addOverlay:function(t,e){return this._addLayer(t,e,!0),this._map?this._update():this},removeLayer:function(t){t.off("add remove",this._onLayerChange,this);var e=this._getLayer(s(t));return e&&this._layers.splice(this._layers.indexOf(e),1),this._map?this._update():this},expand:function(){he(this._container,"leaflet-control-layers-expanded"),this._section.style.height=null;var t=this._map.getSize().y-(this._container.offsetTop+50);return t<this._section.clientHeight?(he(this._section,"leaflet-control-layers-scrollbar"),this._section.style.height=t+"px"):ce(this._section,"leaflet-control-layers-scrollbar"),this._checkDisabledLayers(),this},collapse:function(){return ce(this._container,"leaflet-control-layers-expanded"),this},_initLayout:function(){var t="leaflet-control-layers",e=this._container=ne("div",t),i=this.options.collapsed;e.setAttribute("aria-haspopup",!0),Be(e),Ie(e);var n=this._section=ne("section",t+"-list");i&&(this._map.on("click",this.collapse,this),Le(e,{mouseenter:this._expandSafely,mouseleave:this.collapse},this));var o=this._layersLink=ne("a",t+"-toggle",e);o.href="#",o.title="Layers",o.setAttribute("role","button"),Le(o,{keydown:function(t){13===t.keyCode&&this._expandSafely()},click:function(t){Oe(t),this._expandSafely()}},this),i||this.expand(),this._baseLayersList=ne("div",t+"-base",n),this._separator=ne("div",t+"-separator",n),this._overlaysList=ne("div",t+"-overlays",n),e.appendChild(n)},_getLayer:function(t){for(var e=0;e<this._layers.length;e++)if(this._layers[e]&&s(this._layers[e].layer)===t)return this._layers[e]},_addLayer:function(t,e,i){this._map&&t.on("add remove",this._onLayerChange,this),this._layers.push({layer:t,name:e,overlay:i}),this.options.sortLayers&&this._layers.sort(n(function(t,e){return this.options.sortFunction(t.layer,e.layer,t.name,e.name)},this)),this.options.autoZIndex&&t.setZIndex&&(this._lastZIndex++,t.setZIndex(this._lastZIndex)),this._expandIfNotCollapsed()},_update:function(){if(!this._container)return this;se(this._baseLayersList),se(this._overlaysList),this._layerControlInputs=[];var t,e,i,n,o=0;for(i=0;i<this._layers.length;i++)this._addItem(n=this._layers[i]),e=e||n.overlay,t=t||!n.overlay,o+=n.overlay?0:1;return this.options.hideSingleBase&&(this._baseLayersList.style.display=(t=t&&o>1)?"":"none"),this._separator.style.display=e&&t?"":"none",this},_onLayerChange:function(t){this._handlingClick||this._update();var e=this._getLayer(s(t.target)),i=e.overlay?"add"===t.type?"overlayadd":"overlayremove":"add"===t.type?"baselayerchange":null;i&&this._map.fire(i,e)},_createRadioElement:function(t,e){var i='<input type="radio" class="leaflet-control-layers-selector" name="'+t+'"'+(e?' checked="checked"':"")+"/>",n=document.createElement("div");return n.innerHTML=i,n.firstChild},_addItem:function(t){var e,i=document.createElement("label"),n=this._map.hasLayer(t.layer);t.overlay?((e=document.createElement("input")).type="checkbox",e.className="leaflet-control-layers-selector",e.defaultChecked=n):e=this._createRadioElement("leaflet-base-layers_"+s(this),n),this._layerControlInputs.push(e),e.layerId=s(t.layer),Le(e,"click",this._onInputClick,this);var o=document.createElement("span");o.innerHTML=" "+t.name;var r=document.createElement("span");return i.appendChild(r),r.appendChild(e),r.appendChild(o),(t.overlay?this._overlaysList:this._baseLayersList).appendChild(i),this._checkDisabledLayers(),i},_onInputClick:function(){if(!this._preventClick){var t,e,i=this._layerControlInputs,n=[],o=[];this._handlingClick=!0;for(var s=i.length-1;s>=0;s--)e=this._getLayer((t=i[s]).layerId).layer,t.checked?n.push(e):t.checked||o.push(e);for(s=0;s<o.length;s++)this._map.hasLayer(o[s])&&this._map.removeLayer(o[s]);for(s=0;s<n.length;s++)this._map.hasLayer(n[s])||this._map.addLayer(n[s]);this._handlingClick=!1,this._refocusOnMap()}},_checkDisabledLayers:function(){for(var t,e,i=this._layerControlInputs,n=this._map.getZoom(),o=i.length-1;o>=0;o--)e=this._getLayer((t=i[o]).layerId).layer,t.disabled=void 0!==e.options.minZoom&&n<e.options.minZoom||void 0!==e.options.maxZoom&&n>e.options.maxZoom},_expandIfNotCollapsed:function(){return this._map&&!this.options.collapsed&&this.expand(),this},_expandSafely:function(){var t=this._section;this._preventClick=!0,Le(t,"click",Oe),this.expand();var e=this;setTimeout(function(){Te(t,"click",Oe),e._preventClick=!1})}}),Ke=qe.extend({options:{position:"topleft",zoomInText:'<span aria-hidden="true">+</span>',zoomInTitle:"Zoom in",zoomOutText:'<span aria-hidden="true">&#x2212;</span>',zoomOutTitle:"Zoom out"},onAdd:function(t){var e="leaflet-control-zoom",i=ne("div",e+" leaflet-bar"),n=this.options;return this._zoomInButton=this._createButton(n.zoomInText,n.zoomInTitle,e+"-in",i,this._zoomIn),this._zoomOutButton=this._createButton(n.zoomOutText,n.zoomOutTitle,e+"-out",i,this._zoomOut),this._updateDisabled(),t.on("zoomend zoomlevelschange",this._updateDisabled,this),i},onRemove:function(t){t.off("zoomend zoomlevelschange",this._updateDisabled,this)},disable:function(){return this._disabled=!0,this._updateDisabled(),this},enable:function(){return this._disabled=!1,this._updateDisabled(),this},_zoomIn:function(t){!this._disabled&&this._map._zoom<this._map.getMaxZoom()&&this._map.zoomIn(this._map.options.zoomDelta*(t.shiftKey?3:1))},_zoomOut:function(t){!this._disabled&&this._map._zoom>this._map.getMinZoom()&&this._map.zoomOut(this._map.options.zoomDelta*(t.shiftKey?3:1))},_createButton:function(t,e,i,n,o){var s=ne("a",i,n);return s.innerHTML=t,s.href="#",s.title=e,s.setAttribute("role","button"),s.setAttribute("aria-label",e),Be(s),Le(s,"click",Ne),Le(s,"click",o,this),Le(s,"click",this._refocusOnMap,this),s},_updateDisabled:function(){var t=this._map,e="leaflet-disabled";ce(this._zoomInButton,e),ce(this._zoomOutButton,e),this._zoomInButton.setAttribute("aria-disabled","false"),this._zoomOutButton.setAttribute("aria-disabled","false"),(this._disabled||t._zoom===t.getMinZoom())&&(he(this._zoomOutButton,e),this._zoomOutButton.setAttribute("aria-disabled","true")),(this._disabled||t._zoom===t.getMaxZoom())&&(he(this._zoomInButton,e),this._zoomInButton.setAttribute("aria-disabled","true"))}});We.mergeOptions({zoomControl:!0}),We.addInitHook(function(){this.options.zoomControl&&(this.zoomControl=new Ke,this.addControl(this.zoomControl))});var Je=qe.extend({options:{position:"bottomleft",maxWidth:100,metric:!0,imperial:!0},onAdd:function(t){var e="leaflet-control-scale",i=ne("div",e),n=this.options;return this._addScales(n,e+"-line",i),t.on(n.updateWhenIdle?"moveend":"move",this._update,this),t.whenReady(this._update,this),i},onRemove:function(t){t.off(this.options.updateWhenIdle?"moveend":"move",this._update,this)},_addScales:function(t,e,i){t.metric&&(this._mScale=ne("div",e,i)),t.imperial&&(this._iScale=ne("div",e,i))},_update:function(){var t=this._map,e=t.getSize().y/2,i=t.distance(t.containerPointToLatLng([0,e]),t.containerPointToLatLng([this.options.maxWidth,e]));this._updateScales(i)},_updateScales:function(t){this.options.metric&&t&&this._updateMetric(t),this.options.imperial&&t&&this._updateImperial(t)},_updateMetric:function(t){var e=this._getRoundNum(t);this._updateScale(this._mScale,e<1e3?e+" m":e/1e3+" km",e/t)},_updateImperial:function(t){var e,i,n,o=3.2808399*t;o>5280?(i=this._getRoundNum(e=o/5280),this._updateScale(this._iScale,i+" mi",i/e)):(n=this._getRoundNum(o),this._updateScale(this._iScale,n+" ft",n/o))},_updateScale:function(t,e,i){t.style.width=Math.round(this.options.maxWidth*i)+"px",t.innerHTML=e},_getRoundNum:function(t){var e=Math.pow(10,(Math.floor(t)+"").length-1),i=t/e;return e*(i=i>=10?10:i>=5?5:i>=3?3:i>=2?2:1)}}),Ye=qe.extend({options:{position:"bottomright",prefix:'<a href="https://leafletjs.com" title="A JavaScript library for interactive maps">'+($t.inlineSvg?'<svg aria-hidden="true" xmlns="http://www.w3.org/2000/svg" width="12" height="8" viewBox="0 0 12 8" class="leaflet-attribution-flag"><path fill="#4C7BE1" d="M0 0h12v4H0z"/><path fill="#FFD500" d="M0 4h12v3H0z"/><path fill="#E0BC00" d="M0 7h12v1H0z"/></svg> ':"")+"Leaflet</a>"},initialize:function(t){p(this,t),this._attributions={}},onAdd:function(t){for(var e in t.attributionControl=this,this._container=ne("div","leaflet-control-attribution"),Be(this._container),t._layers)t._layers[e].getAttribution&&this.addAttribution(t._layers[e].getAttribution());return this._update(),t.on("layeradd",this._addAttribution,this),this._container},onRemove:function(t){t.off("layeradd",this._addAttribution,this)},_addAttribution:function(t){t.layer.getAttribution&&(this.addAttribution(t.layer.getAttribution()),t.layer.once("remove",function(){this.removeAttribution(t.layer.getAttribution())},this))},setPrefix:function(t){return this.options.prefix=t,this._update(),this},addAttribution:function(t){return t?(this._attributions[t]||(this._attributions[t]=0),this._attributions[t]++,this._update(),this):this},removeAttribution:function(t){return t?(this._attributions[t]&&(this._attributions[t]--,this._update()),this):this},_update:function(){if(this._map){var t=[];for(var e in this._attributions)this._attributions[e]&&t.push(e);var i=[];this.options.prefix&&i.push(this.options.prefix),t.length&&i.push(t.join(", ")),this._container.innerHTML=i.join(' <span aria-hidden="true">|</span> ')}}});We.mergeOptions({attributionControl:!0}),We.addInitHook(function(){this.options.attributionControl&&(new Ye).addTo(this)});qe.Layers=Ge,qe.Zoom=Ke,qe.Scale=Je,qe.Attribution=Ye,Ve.layers=function(t,e,i){return new Ge(t,e,i)},Ve.zoom=function(t){return new Ke(t)},Ve.scale=function(t){return new Je(t)},Ve.attribution=function(t){return new Ye(t)};var Xe=T.extend({initialize:function(t){this._map=t},enable:function(){return this._enabled||(this._enabled=!0,this.addHooks()),this},disable:function(){return this._enabled?(this._enabled=!1,this.removeHooks(),this):this},enabled:function(){return!!this._enabled}});Xe.addTo=function(t,e){return t.addHandler(e,this),this};var Qe={Events:A},ti=$t.touch?"touchstart mousedown":"mousedown",ei=P.extend({options:{clickTolerance:3},initialize:function(t,e,i,n){p(this,n),this._element=t,this._dragStartTarget=e||t,this._preventOutline=i},enable:function(){this._enabled||(Le(this._dragStartTarget,ti,this._onDown,this),this._enabled=!0)},disable:function(){this._enabled&&(ei._dragging===this&&this.finishDrag(!0),Te(this._dragStartTarget,ti,this._onDown,this),this._enabled=!1,this._moved=!1)},_onDown:function(t){if(this._enabled&&(this._moved=!1,!le(this._element,"leaflet-zoom-anim")))if(t.touches&&1!==t.touches.length)ei._dragging===this&&this.finishDrag();else if(!(ei._dragging||t.shiftKey||1!==t.which&&1!==t.button&&!t.touches||(ei._dragging=this,this._preventOutline&&xe(this._element),ye(),Vt(),this._moving))){this.fire("down");var e=t.touches?t.touches[0]:t,i=ke(this._element);this._startPoint=new E(e.clientX,e.clientY),this._startPos=ge(this._element),this._parentScale=Ce(i);var n="mousedown"===t.type;Le(document,n?"mousemove":"touchmove",this._onMove,this),Le(document,n?"mouseup":"touchend touchcancel",this._onUp,this)}},_onMove:function(t){if(this._enabled)if(t.touches&&t.touches.length>1)this._moved=!0;else{var e=t.touches&&1===t.touches.length?t.touches[0]:t,i=new E(e.clientX,e.clientY)._subtract(this._startPoint);(i.x||i.y)&&(Math.abs(i.x)+Math.abs(i.y)<this.options.clickTolerance||(i.x/=this._parentScale.x,i.y/=this._parentScale.y,Oe(t),this._moved||(this.fire("dragstart"),this._moved=!0,he(document.body,"leaflet-dragging"),this._lastTarget=t.target||t.srcElement,window.SVGElementInstance&&this._lastTarget instanceof window.SVGElementInstance&&(this._lastTarget=this._lastTarget.correspondingUseElement),he(this._lastTarget,"leaflet-drag-target")),this._newPos=this._startPos.add(i),this._moving=!0,this._lastEvent=t,this._updatePosition()))}},_updatePosition:function(){var t={originalEvent:this._lastEvent};this.fire("predrag",t),_e(this._element,this._newPos),this.fire("drag",t)},_onUp:function(){this._enabled&&this.finishDrag()},finishDrag:function(t){ce(document.body,"leaflet-dragging"),this._lastTarget&&(ce(this._lastTarget,"leaflet-drag-target"),this._lastTarget=null),Te(document,"mousemove touchmove",this._onMove,this),Te(document,"mouseup touchend touchcancel",this._onUp,this),be(),Gt();var e=this._moved&&this._moving;this._moving=!1,ei._dragging=!1,e&&this.fire("dragend",{noInertia:t,distance:this._newPos.distanceTo(this._startPos)})}});function ii(t,e,i){var n,o,s,r,a,l,h,c,d,p=[1,4,2,8];for(o=0,h=t.length;o<h;o++)t[o]._code=pi(t[o],e);for(r=0;r<4;r++){for(c=p[r],n=[],o=0,s=(h=t.length)-1;o<h;s=o++)l=t[s],(a=t[o])._code&c?l._code&c||((d=di(l,a,c,e,i))._code=pi(d,e),n.push(d)):(l._code&c&&((d=di(l,a,c,e,i))._code=pi(d,e),n.push(d)),n.push(a));t=n}return t}function ni(t,e){var i,n,o,s,r,a,l,h;if(!t||0===t.length)throw new Error("latlngs not passed");fi(t)||(console.warn("latlngs are not flat! Only the first ring will be used"),t=t[0]);var c=R([0,0]),d=N(t);d.getNorthWest().distanceTo(d.getSouthWest())*d.getNorthEast().distanceTo(d.getNorthWest())<1700&&(c=oi(t));var p=t.length,u=[];for(i=0;i<p;i++){var m=R(t[i]);u.push(e.project(R([m.lat-c.lat,m.lng-c.lng])))}for(a=l=h=0,i=0,n=p-1;i<p;n=i++)l+=((o=u[i]).x+(s=u[n]).x)*(r=o.y*s.x-s.y*o.x),h+=(o.y+s.y)*r,a+=3*r;var f=e.unproject($(0===a?u[0]:[l/a,h/a]));return R([f.lat+c.lat,f.lng+c.lng])}function oi(t){for(var e=0,i=0,n=0,o=0;o<t.length;o++){var s=R(t[o]);e+=s.lat,i+=s.lng,n++}return R([e/n,i/n])}var si,ri={__proto__:null,clipPolygon:ii,polygonCenter:ni,centroid:oi};function ai(t,e){if(!e||!t.length)return t.slice();var i=e*e;return t=function(t,e){for(var i=[t[0]],n=1,o=0,s=t.length;n<s;n++)ui(t[n],t[o])>e&&(i.push(t[n]),o=n);o<s-1&&i.push(t[s-1]);return i}(t,i),t=function(t,e){var i=t.length,n=new(typeof Uint8Array!=void 0+""?Uint8Array:Array)(i);n[0]=n[i-1]=1,hi(t,n,e,0,i-1);var o,s=[];for(o=0;o<i;o++)n[o]&&s.push(t[o]);return s}(t,i),t}function li(t,e,i){return Math.sqrt(mi(t,e,i,!0))}function hi(t,e,i,n,o){var s,r,a,l=0;for(r=n+1;r<=o-1;r++)(a=mi(t[r],t[n],t[o],!0))>l&&(s=r,l=a);l>i&&(e[s]=1,hi(t,e,i,n,s),hi(t,e,i,s,o))}function ci(t,e,i,n,o){var s,r,a,l=n?si:pi(t,i),h=pi(e,i);for(si=h;;){if(!(l|h))return[t,e];if(l&h)return!1;a=pi(r=di(t,e,s=l||h,i,o),i),s===l?(t=r,l=a):(e=r,h=a)}}function di(t,e,i,n,o){var s,r,a=e.x-t.x,l=e.y-t.y,h=n.min,c=n.max;return 8&i?(s=t.x+a*(c.y-t.y)/l,r=c.y):4&i?(s=t.x+a*(h.y-t.y)/l,r=h.y):2&i?(s=c.x,r=t.y+l*(c.x-t.x)/a):1&i&&(s=h.x,r=t.y+l*(h.x-t.x)/a),new E(s,r,o)}function pi(t,e){var i=0;return t.x<e.min.x?i|=1:t.x>e.max.x&&(i|=2),t.y<e.min.y?i|=4:t.y>e.max.y&&(i|=8),i}function ui(t,e){var i=e.x-t.x,n=e.y-t.y;return i*i+n*n}function mi(t,e,i,n){var o,s=e.x,r=e.y,a=i.x-s,l=i.y-r,h=a*a+l*l;return h>0&&((o=((t.x-s)*a+(t.y-r)*l)/h)>1?(s=i.x,r=i.y):o>0&&(s+=a*o,r+=l*o)),a=t.x-s,l=t.y-r,n?a*a+l*l:new E(s,r)}function fi(t){return!_(t[0])||"object"!=typeof t[0][0]&&void 0!==t[0][0]}function _i(t){return console.warn("Deprecated use of _flat, please use L.LineUtil.isFlat instead."),fi(t)}function gi(t,e){var i,n,o,s,r,a,l,h;if(!t||0===t.length)throw new Error("latlngs not passed");fi(t)||(console.warn("latlngs are not flat! Only the first ring will be used"),t=t[0]);var c=R([0,0]),d=N(t);d.getNorthWest().distanceTo(d.getSouthWest())*d.getNorthEast().distanceTo(d.getNorthWest())<1700&&(c=oi(t));var p=t.length,u=[];for(i=0;i<p;i++){var m=R(t[i]);u.push(e.project(R([m.lat-c.lat,m.lng-c.lng])))}for(i=0,n=0;i<p-1;i++)n+=u[i].distanceTo(u[i+1])/2;if(0===n)h=u[0];else for(i=0,s=0;i<p-1;i++)if((s+=o=(r=u[i]).distanceTo(a=u[i+1]))>n){h=[a.x-(l=(s-n)/o)*(a.x-r.x),a.y-l*(a.y-r.y)];break}var f=e.unproject($(h));return R([f.lat+c.lat,f.lng+c.lng])}var vi={__proto__:null,simplify:ai,pointToSegmentDistance:li,closestPointOnSegment:function(t,e,i){return mi(t,e,i)},clipSegment:ci,_getEdgeIntersection:di,_getBitCode:pi,_sqClosestPointOnSegment:mi,isFlat:fi,_flat:_i,polylineCenter:gi},yi={project:function(t){return new E(t.lng,t.lat)},unproject:function(t){return new Z(t.y,t.x)},bounds:new I([-180,-90],[180,90])},bi={R:6378137,R_MINOR:6356752.314245179,bounds:new I([-20037508.34279,-15496570.73972],[20037508.34279,18764656.23138]),project:function(t){var e=Math.PI/180,i=this.R,n=t.lat*e,o=this.R_MINOR/i,s=Math.sqrt(1-o*o),r=s*Math.sin(n),a=Math.tan(Math.PI/4-n/2)/Math.pow((1-r)/(1+r),s/2);return n=-i*Math.log(Math.max(a,1e-10)),new E(t.lng*e*i,n)},unproject:function(t){for(var e,i=180/Math.PI,n=this.R,o=this.R_MINOR/n,s=Math.sqrt(1-o*o),r=Math.exp(-t.y/n),a=Math.PI/2-2*Math.atan(r),l=0,h=.1;l<15&&Math.abs(h)>1e-7;l++)e=s*Math.sin(a),e=Math.pow((1-e)/(1+e),s/2),a+=h=Math.PI/2-2*Math.atan(r*e)-a;return new Z(a*i,t.x*i/n)}},xi={__proto__:null,LonLat:yi,Mercator:bi,SphericalMercator:j},wi=e({},H,{code:"EPSG:3395",projection:bi,transformation:function(){var t=.5/(Math.PI*bi.R);return W(t,.5,-t,.5)}()}),ki=e({},H,{code:"EPSG:4326",projection:yi,transformation:W(1/180,1,-1/180,.5)}),Ci=e({},D,{projection:yi,transformation:W(1,0,-1,0),scale:function(t){return Math.pow(2,t)},zoom:function(t){return Math.log(t)/Math.LN2},distance:function(t,e){var i=e.lng-t.lng,n=e.lat-t.lat;return Math.sqrt(i*i+n*n)},infinite:!0});D.Earth=H,D.EPSG3395=wi,D.EPSG3857=q,D.EPSG900913=V,D.EPSG4326=ki,D.Simple=Ci;var Mi=P.extend({options:{pane:"overlayPane",attribution:null,bubblingMouseEvents:!0},addTo:function(t){return t.addLayer(this),this},remove:function(){return this.removeFrom(this._map||this._mapToAdd)},removeFrom:function(t){return t&&t.removeLayer(this),this},getPane:function(t){return this._map.getPane(t?this.options[t]||t:this.options.pane)},addInteractiveTarget:function(t){return this._map._targets[s(t)]=this,this},removeInteractiveTarget:function(t){return delete this._map._targets[s(t)],this},getAttribution:function(){return this.options.attribution},_layerAdd:function(t){var e=t.target;if(e.hasLayer(this)){if(this._map=e,this._zoomAnimated=e._zoomAnimated,this.getEvents){var i=this.getEvents();e.on(i,this),this.once("remove",function(){e.off(i,this)},this)}this.onAdd(e),this.fire("add"),e.fire("layeradd",{layer:this})}}});We.include({addLayer:function(t){if(!t._layerAdd)throw new Error("The provided object is not a Layer.");var e=s(t);return this._layers[e]||(this._layers[e]=t,t._mapToAdd=this,t.beforeAdd&&t.beforeAdd(this),this.whenReady(t._layerAdd,t)),this},removeLayer:function(t){var e=s(t);return this._layers[e]?(this._loaded&&t.onRemove(this),delete this._layers[e],this._loaded&&(this.fire("layerremove",{layer:t}),t.fire("remove")),t._map=t._mapToAdd=null,this):this},hasLayer:function(t){return s(t)in this._layers},eachLayer:function(t,e){for(var i in this._layers)t.call(e,this._layers[i]);return this},_addLayers:function(t){for(var e=0,i=(t=t?_(t)?t:[t]:[]).length;e<i;e++)this.addLayer(t[e])},_addZoomLimit:function(t){isNaN(t.options.maxZoom)&&isNaN(t.options.minZoom)||(this._zoomBoundLayers[s(t)]=t,this._updateZoomLevels())},_removeZoomLimit:function(t){var e=s(t);this._zoomBoundLayers[e]&&(delete this._zoomBoundLayers[e],this._updateZoomLevels())},_updateZoomLevels:function(){var t=1/0,e=-1/0,i=this._getZoomSpan();for(var n in this._zoomBoundLayers){var o=this._zoomBoundLayers[n].options;t=void 0===o.minZoom?t:Math.min(t,o.minZoom),e=void 0===o.maxZoom?e:Math.max(e,o.maxZoom)}this._layersMaxZoom=e===-1/0?void 0:e,this._layersMinZoom=t===1/0?void 0:t,i!==this._getZoomSpan()&&this.fire("zoomlevelschange"),void 0===this.options.maxZoom&&this._layersMaxZoom&&this.getZoom()>this._layersMaxZoom&&this.setZoom(this._layersMaxZoom),void 0===this.options.minZoom&&this._layersMinZoom&&this.getZoom()<this._layersMinZoom&&this.setZoom(this._layersMinZoom)}});var Li=Mi.extend({initialize:function(t,e){var i,n;if(p(this,e),this._layers={},t)for(i=0,n=t.length;i<n;i++)this.addLayer(t[i])},addLayer:function(t){var e=this.getLayerId(t);return this._layers[e]=t,this._map&&this._map.addLayer(t),this},removeLayer:function(t){var e=t in this._layers?t:this.getLayerId(t);return this._map&&this._layers[e]&&this._map.removeLayer(this._layers[e]),delete this._layers[e],this},hasLayer:function(t){return("number"==typeof t?t:this.getLayerId(t))in this._layers},clearLayers:function(){return this.eachLayer(this.removeLayer,this)},invoke:function(t){var e,i,n=Array.prototype.slice.call(arguments,1);for(e in this._layers)(i=this._layers[e])[t]&&i[t].apply(i,n);return this},onAdd:function(t){this.eachLayer(t.addLayer,t)},onRemove:function(t){this.eachLayer(t.removeLayer,t)},eachLayer:function(t,e){for(var i in this._layers)t.call(e,this._layers[i]);return this},getLayer:function(t){return this._layers[t]},getLayers:function(){var t=[];return this.eachLayer(t.push,t),t},setZIndex:function(t){return this.invoke("setZIndex",t)},getLayerId:function(t){return s(t)}}),Si=Li.extend({addLayer:function(t){return this.hasLayer(t)?this:(t.addEventParent(this),Li.prototype.addLayer.call(this,t),this.fire("layeradd",{layer:t}))},removeLayer:function(t){return this.hasLayer(t)?(t in this._layers&&(t=this._layers[t]),t.removeEventParent(this),Li.prototype.removeLayer.call(this,t),this.fire("layerremove",{layer:t})):this},setStyle:function(t){return this.invoke("setStyle",t)},bringToFront:function(){return this.invoke("bringToFront")},bringToBack:function(){return this.invoke("bringToBack")},getBounds:function(){var t=new O;for(var e in this._layers){var i=this._layers[e];t.extend(i.getBounds?i.getBounds():i.getLatLng())}return t}}),Ti=T.extend({options:{popupAnchor:[0,0],tooltipAnchor:[0,0],crossOrigin:!1},initialize:function(t){p(this,t)},createIcon:function(t){return this._createIcon("icon",t)},createShadow:function(t){return this._createIcon("shadow",t)},_createIcon:function(t,e){var i=this._getIconUrl(t);if(!i){if("icon"===t)throw new Error("iconUrl not set in Icon options (see the docs).");return null}var n=this._createImg(i,e&&"IMG"===e.tagName?e:null);return this._setIconStyles(n,t),(this.options.crossOrigin||""===this.options.crossOrigin)&&(n.crossOrigin=!0===this.options.crossOrigin?"":this.options.crossOrigin),n},_setIconStyles:function(t,e){var i=this.options,n=i[e+"Size"];"number"==typeof n&&(n=[n,n]);var o=$(n),s=$("shadow"===e&&i.shadowAnchor||i.iconAnchor||o&&o.divideBy(2,!0));t.className="leaflet-marker-"+e+" "+(i.className||""),s&&(t.style.marginLeft=-s.x+"px",t.style.marginTop=-s.y+"px"),o&&(t.style.width=o.x+"px",t.style.height=o.y+"px")},_createImg:function(t,e){return(e=e||document.createElement("img")).src=t,e},_getIconUrl:function(t){return $t.retina&&this.options[t+"RetinaUrl"]||this.options[t+"Url"]}});var Ai=Ti.extend({options:{iconUrl:"marker-icon.png",iconRetinaUrl:"marker-icon-2x.png",shadowUrl:"marker-shadow.png",iconSize:[25,41],iconAnchor:[12,41],popupAnchor:[1,-34],tooltipAnchor:[16,-28],shadowSize:[41,41]},_getIconUrl:function(t){return"string"!=typeof Ai.imagePath&&(Ai.imagePath=this._detectIconPath()),(this.options.imagePath||Ai.imagePath)+Ti.prototype._getIconUrl.call(this,t)},_stripUrl:function(t){var e=function(t,e,i){var n=e.exec(t);return n&&n[i]};return(t=e(t,/^url\((['"])?(.+)\1\)$/,2))&&e(t,/^(.*)marker-icon\.png$/,1)},_detectIconPath:function(){var t=ne("div","leaflet-default-icon-path",document.body),e=ie(t,"background-image")||ie(t,"backgroundImage");if(document.body.removeChild(t),e=this._stripUrl(e))return e;var i=document.querySelector('link[href$="leaflet.css"]');return i?i.href.substring(0,i.href.length-11-1):""}}),Pi=Xe.extend({initialize:function(t){this._marker=t},addHooks:function(){var t=this._marker._icon;this._draggable||(this._draggable=new ei(t,t,!0)),this._draggable.on({dragstart:this._onDragStart,predrag:this._onPreDrag,drag:this._onDrag,dragend:this._onDragEnd},this).enable(),he(t,"leaflet-marker-draggable")},removeHooks:function(){this._draggable.off({dragstart:this._onDragStart,predrag:this._onPreDrag,drag:this._onDrag,dragend:this._onDragEnd},this).disable(),this._marker._icon&&ce(this._marker._icon,"leaflet-marker-draggable")},moved:function(){return this._draggable&&this._draggable._moved},_adjustPan:function(t){var e=this._marker,i=e._map,n=this._marker.options.autoPanSpeed,o=this._marker.options.autoPanPadding,s=ge(e._icon),r=i.getPixelBounds(),a=i.getPixelOrigin(),l=B(r.min._subtract(a).add(o),r.max._subtract(a).subtract(o));if(!l.contains(s)){var h=$((Math.max(l.max.x,s.x)-l.max.x)/(r.max.x-l.max.x)-(Math.min(l.min.x,s.x)-l.min.x)/(r.min.x-l.min.x),(Math.max(l.max.y,s.y)-l.max.y)/(r.max.y-l.max.y)-(Math.min(l.min.y,s.y)-l.min.y)/(r.min.y-l.min.y)).multiplyBy(n);i.panBy(h,{animate:!1}),this._draggable._newPos._add(h),this._draggable._startPos._add(h),_e(e._icon,this._draggable._newPos),this._onDrag(t),this._panRequest=C(this._adjustPan.bind(this,t))}},_onDragStart:function(){this._oldLatLng=this._marker.getLatLng(),this._marker.closePopup&&this._marker.closePopup(),this._marker.fire("movestart").fire("dragstart")},_onPreDrag:function(t){this._marker.options.autoPan&&(M(this._panRequest),this._panRequest=C(this._adjustPan.bind(this,t)))},_onDrag:function(t){var e=this._marker,i=e._shadow,n=ge(e._icon),o=e._map.layerPointToLatLng(n);i&&_e(i,n),e._latlng=o,t.latlng=o,t.oldLatLng=this._oldLatLng,e.fire("move",t).fire("drag",t)},_onDragEnd:function(t){M(this._panRequest),delete this._oldLatLng,this._marker.fire("moveend").fire("dragend",t)}}),Ei=Mi.extend({options:{icon:new Ai,interactive:!0,keyboard:!0,title:"",alt:"Marker",zIndexOffset:0,opacity:1,riseOnHover:!1,riseOffset:250,pane:"markerPane",shadowPane:"shadowPane",bubblingMouseEvents:!1,autoPanOnFocus:!0,draggable:!1,autoPan:!1,autoPanPadding:[50,50],autoPanSpeed:10},initialize:function(t,e){p(this,e),this._latlng=R(t)},onAdd:function(t){this._zoomAnimated=this._zoomAnimated&&t.options.markerZoomAnimation,this._zoomAnimated&&t.on("zoomanim",this._animateZoom,this),this._initIcon(),this.update()},onRemove:function(t){this.dragging&&this.dragging.enabled()&&(this.options.draggable=!0,this.dragging.removeHooks()),delete this.dragging,this._zoomAnimated&&t.off("zoomanim",this._animateZoom,this),this._removeIcon(),this._removeShadow()},getEvents:function(){return{zoom:this.update,viewreset:this.update}},getLatLng:function(){return this._latlng},setLatLng:function(t){var e=this._latlng;return this._latlng=R(t),this.update(),this.fire("move",{oldLatLng:e,latlng:this._latlng})},setZIndexOffset:function(t){return this.options.zIndexOffset=t,this.update()},getIcon:function(){return this.options.icon},setIcon:function(t){return this.options.icon=t,this._map&&(this._initIcon(),this.update()),this._popup&&this.bindPopup(this._popup,this._popup.options),this},getElement:function(){return this._icon},update:function(){if(this._icon&&this._map){var t=this._map.latLngToLayerPoint(this._latlng).round();this._setPos(t)}return this},_initIcon:function(){var t=this.options,e="leaflet-zoom-"+(this._zoomAnimated?"animated":"hide"),i=t.icon.createIcon(this._icon),n=!1;i!==this._icon&&(this._icon&&this._removeIcon(),n=!0,t.title&&(i.title=t.title),"IMG"===i.tagName&&(i.alt=t.alt||"")),he(i,e),t.keyboard&&(i.tabIndex="0",i.setAttribute("role","button")),this._icon=i,t.riseOnHover&&this.on({mouseover:this._bringToFront,mouseout:this._resetZIndex}),this.options.autoPanOnFocus&&Le(i,"focus",this._panOnFocus,this);var o=t.icon.createShadow(this._shadow),s=!1;o!==this._shadow&&(this._removeShadow(),s=!0),o&&(he(o,e),o.alt=""),this._shadow=o,t.opacity<1&&this._updateOpacity(),n&&this.getPane().appendChild(this._icon),this._initInteraction(),o&&s&&this.getPane(t.shadowPane).appendChild(this._shadow)},_removeIcon:function(){this.options.riseOnHover&&this.off({mouseover:this._bringToFront,mouseout:this._resetZIndex}),this.options.autoPanOnFocus&&Te(this._icon,"focus",this._panOnFocus,this),oe(this._icon),this.removeInteractiveTarget(this._icon),this._icon=null},_removeShadow:function(){this._shadow&&oe(this._shadow),this._shadow=null},_setPos:function(t){this._icon&&_e(this._icon,t),this._shadow&&_e(this._shadow,t),this._zIndex=t.y+this.options.zIndexOffset,this._resetZIndex()},_updateZIndex:function(t){this._icon&&(this._icon.style.zIndex=this._zIndex+t)},_animateZoom:function(t){var e=this._map._latLngToNewLayerPoint(this._latlng,t.zoom,t.center).round();this._setPos(e)},_initInteraction:function(){if(this.options.interactive&&(he(this._icon,"leaflet-interactive"),this.addInteractiveTarget(this._icon),Pi)){var t=this.options.draggable;this.dragging&&(t=this.dragging.enabled(),this.dragging.disable()),this.dragging=new Pi(this),t&&this.dragging.enable()}},setOpacity:function(t){return this.options.opacity=t,this._map&&this._updateOpacity(),this},_updateOpacity:function(){var t=this.options.opacity;this._icon&&ue(this._icon,t),this._shadow&&ue(this._shadow,t)},_bringToFront:function(){this._updateZIndex(this.options.riseOffset)},_resetZIndex:function(){this._updateZIndex(0)},_panOnFocus:function(){var t=this._map;if(t){var e=this.options.icon.options,i=e.iconSize?$(e.iconSize):$(0,0),n=e.iconAnchor?$(e.iconAnchor):$(0,0);t.panInside(this._latlng,{paddingTopLeft:n,paddingBottomRight:i.subtract(n)})}},_getPopupAnchor:function(){return this.options.icon.options.popupAnchor},_getTooltipAnchor:function(){return this.options.icon.options.tooltipAnchor}});var zi=Mi.extend({options:{stroke:!0,color:"#3388ff",weight:3,opacity:1,lineCap:"round",lineJoin:"round",dashArray:null,dashOffset:null,fill:!1,fillColor:null,fillOpacity:.2,fillRule:"evenodd",interactive:!0,bubblingMouseEvents:!0},beforeAdd:function(t){this._renderer=t.getRenderer(this)},onAdd:function(){this._renderer._initPath(this),this._reset(),this._renderer._addPath(this)},onRemove:function(){this._renderer._removePath(this)},redraw:function(){return this._map&&this._renderer._updatePath(this),this},setStyle:function(t){return p(this,t),this._renderer&&(this._renderer._updateStyle(this),this.options.stroke&&t&&Object.prototype.hasOwnProperty.call(t,"weight")&&this._updateBounds()),this},bringToFront:function(){return this._renderer&&this._renderer._bringToFront(this),this},bringToBack:function(){return this._renderer&&this._renderer._bringToBack(this),this},getElement:function(){return this._path},_reset:function(){this._project(),this._update()},_clickTolerance:function(){return(this.options.stroke?this.options.weight/2:0)+(this._renderer.options.tolerance||0)}}),$i=zi.extend({options:{fill:!0,radius:10},initialize:function(t,e){p(this,e),this._latlng=R(t),this._radius=this.options.radius},setLatLng:function(t){var e=this._latlng;return this._latlng=R(t),this.redraw(),this.fire("move",{oldLatLng:e,latlng:this._latlng})},getLatLng:function(){return this._latlng},setRadius:function(t){return this.options.radius=this._radius=t,this.redraw()},getRadius:function(){return this._radius},setStyle:function(t){var e=t&&t.radius||this._radius;return zi.prototype.setStyle.call(this,t),this.setRadius(e),this},_project:function(){this._point=this._map.latLngToLayerPoint(this._latlng),this._updateBounds()},_updateBounds:function(){var t=this._radius,e=this._radiusY||t,i=this._clickTolerance(),n=[t+i,e+i];this._pxBounds=new I(this._point.subtract(n),this._point.add(n))},_update:function(){this._map&&this._updatePath()},_updatePath:function(){this._renderer._updateCircle(this)},_empty:function(){return this._radius&&!this._renderer._bounds.intersects(this._pxBounds)},_containsPoint:function(t){return t.distanceTo(this._point)<=this._radius+this._clickTolerance()}});var Ii=$i.extend({initialize:function(t,i,n){if("number"==typeof i&&(i=e({},n,{radius:i})),p(this,i),this._latlng=R(t),isNaN(this.options.radius))throw new Error("Circle radius cannot be NaN");this._mRadius=this.options.radius},setRadius:function(t){return this._mRadius=t,this.redraw()},getRadius:function(){return this._mRadius},getBounds:function(){var t=[this._radius,this._radiusY||this._radius];return new O(this._map.layerPointToLatLng(this._point.subtract(t)),this._map.layerPointToLatLng(this._point.add(t)))},setStyle:zi.prototype.setStyle,_project:function(){var t=this._latlng.lng,e=this._latlng.lat,i=this._map,n=i.options.crs;if(n.distance===H.distance){var o=Math.PI/180,s=this._mRadius/H.R/o,r=i.project([e+s,t]),a=i.project([e-s,t]),l=r.add(a).divideBy(2),h=i.unproject(l).lat,c=Math.acos((Math.cos(s*o)-Math.sin(e*o)*Math.sin(h*o))/(Math.cos(e*o)*Math.cos(h*o)))/o;(isNaN(c)||0===c)&&(c=s/Math.cos(Math.PI/180*e)),this._point=l.subtract(i.getPixelOrigin()),this._radius=isNaN(c)?0:l.x-i.project([h,t-c]).x,this._radiusY=l.y-r.y}else{var d=n.unproject(n.project(this._latlng).subtract([this._mRadius,0]));this._point=i.latLngToLayerPoint(this._latlng),this._radius=this._point.x-i.latLngToLayerPoint(d).x}this._updateBounds()}});var Bi=zi.extend({options:{smoothFactor:1,noClip:!1},initialize:function(t,e){p(this,e),this._setLatLngs(t)},getLatLngs:function(){return this._latlngs},setLatLngs:function(t){return this._setLatLngs(t),this.redraw()},isEmpty:function(){return!this._latlngs.length},closestLayerPoint:function(t){for(var e,i,n=1/0,o=null,s=mi,r=0,a=this._parts.length;r<a;r++)for(var l=this._parts[r],h=1,c=l.length;h<c;h++){var d=s(t,e=l[h-1],i=l[h],!0);d<n&&(n=d,o=s(t,e,i))}return o&&(o.distance=Math.sqrt(n)),o},getCenter:function(){if(!this._map)throw new Error("Must add layer to map before using getCenter()");return gi(this._defaultShape(),this._map.options.crs)},getBounds:function(){return this._bounds},addLatLng:function(t,e){return e=e||this._defaultShape(),t=R(t),e.push(t),this._bounds.extend(t),this.redraw()},_setLatLngs:function(t){this._bounds=new O,this._latlngs=this._convertLatLngs(t)},_defaultShape:function(){return fi(this._latlngs)?this._latlngs:this._latlngs[0]},_convertLatLngs:function(t){for(var e=[],i=fi(t),n=0,o=t.length;n<o;n++)i?(e[n]=R(t[n]),this._bounds.extend(e[n])):e[n]=this._convertLatLngs(t[n]);return e},_project:function(){var t=new I;this._rings=[],this._projectLatlngs(this._latlngs,this._rings,t),this._bounds.isValid()&&t.isValid()&&(this._rawPxBounds=t,this._updateBounds())},_updateBounds:function(){var t=this._clickTolerance(),e=new E(t,t);this._rawPxBounds&&(this._pxBounds=new I([this._rawPxBounds.min.subtract(e),this._rawPxBounds.max.add(e)]))},_projectLatlngs:function(t,e,i){var n,o,s=t.length;if(t[0]instanceof Z){for(o=[],n=0;n<s;n++)o[n]=this._map.latLngToLayerPoint(t[n]),i.extend(o[n]);e.push(o)}else for(n=0;n<s;n++)this._projectLatlngs(t[n],e,i)},_clipPoints:function(){var t=this._renderer._bounds;if(this._parts=[],this._pxBounds&&this._pxBounds.intersects(t))if(this.options.noClip)this._parts=this._rings;else{var e,i,n,o,s,r,a,l=this._parts;for(e=0,n=0,o=this._rings.length;e<o;e++)for(i=0,s=(a=this._rings[e]).length;i<s-1;i++)(r=ci(a[i],a[i+1],t,i,!0))&&(l[n]=l[n]||[],l[n].push(r[0]),r[1]===a[i+1]&&i!==s-2||(l[n].push(r[1]),n++))}},_simplifyPoints:function(){for(var t=this._parts,e=this.options.smoothFactor,i=0,n=t.length;i<n;i++)t[i]=ai(t[i],e)},_update:function(){this._map&&(this._clipPoints(),this._simplifyPoints(),this._updatePath())},_updatePath:function(){this._renderer._updatePoly(this)},_containsPoint:function(t,e){var i,n,o,s,r,a,l=this._clickTolerance();if(!this._pxBounds||!this._pxBounds.contains(t))return!1;for(i=0,s=this._parts.length;i<s;i++)for(n=0,o=(r=(a=this._parts[i]).length)-1;n<r;o=n++)if((e||0!==n)&&li(t,a[o],a[n])<=l)return!0;return!1}});Bi._flat=_i;var Oi=Bi.extend({options:{fill:!0},isEmpty:function(){return!this._latlngs.length||!this._latlngs[0].length},getCenter:function(){if(!this._map)throw new Error("Must add layer to map before using getCenter()");return ni(this._defaultShape(),this._map.options.crs)},_convertLatLngs:function(t){var e=Bi.prototype._convertLatLngs.call(this,t),i=e.length;return i>=2&&e[0]instanceof Z&&e[0].equals(e[i-1])&&e.pop(),e},_setLatLngs:function(t){Bi.prototype._setLatLngs.call(this,t),fi(this._latlngs)&&(this._latlngs=[this._latlngs])},_defaultShape:function(){return fi(this._latlngs[0])?this._latlngs[0]:this._latlngs[0][0]},_clipPoints:function(){var t=this._renderer._bounds,e=this.options.weight,i=new E(e,e);if(t=new I(t.min.subtract(i),t.max.add(i)),this._parts=[],this._pxBounds&&this._pxBounds.intersects(t))if(this.options.noClip)this._parts=this._rings;else for(var n,o=0,s=this._rings.length;o<s;o++)(n=ii(this._rings[o],t,!0)).length&&this._parts.push(n)},_updatePath:function(){this._renderer._updatePoly(this,!0)},_containsPoint:function(t){var e,i,n,o,s,r,a,l,h=!1;if(!this._pxBounds||!this._pxBounds.contains(t))return!1;for(o=0,a=this._parts.length;o<a;o++)for(s=0,r=(l=(e=this._parts[o]).length)-1;s<l;r=s++)(i=e[s]).y>t.y!=(n=e[r]).y>t.y&&t.x<(n.x-i.x)*(t.y-i.y)/(n.y-i.y)+i.x&&(h=!h);return h||Bi.prototype._containsPoint.call(this,t,!0)}});var Ni=Si.extend({initialize:function(t,e){p(this,e),this._layers={},t&&this.addData(t)},addData:function(t){var e,i,n,o=_(t)?t:t.features;if(o){for(e=0,i=o.length;e<i;e++)((n=o[e]).geometries||n.geometry||n.features||n.coordinates)&&this.addData(n);return this}var s=this.options;if(s.filter&&!s.filter(t))return this;var r=Zi(t,s);return r?(r.feature=Wi(t),r.defaultOptions=r.options,this.resetStyle(r),s.onEachFeature&&s.onEachFeature(t,r),this.addLayer(r)):this},resetStyle:function(t){return void 0===t?this.eachLayer(this.resetStyle,this):(t.options=e({},t.defaultOptions),this._setLayerStyle(t,this.options.style),this)},setStyle:function(t){return this.eachLayer(function(e){this._setLayerStyle(e,t)},this)},_setLayerStyle:function(t,e){t.setStyle&&("function"==typeof e&&(e=e(t.feature)),t.setStyle(e))}});function Zi(t,e){var i,n,o,s,r="Feature"===t.type?t.geometry:t,a=r?r.coordinates:null,l=[],h=e&&e.pointToLayer,c=e&&e.coordsToLatLng||Di;if(!a&&!r)return null;switch(r.type){case"Point":return Ri(h,t,i=c(a),e);case"MultiPoint":for(o=0,s=a.length;o<s;o++)i=c(a[o]),l.push(Ri(h,t,i,e));return new Si(l);case"LineString":case"MultiLineString":return n=Hi(a,"LineString"===r.type?0:1,c),new Bi(n,e);case"Polygon":case"MultiPolygon":return n=Hi(a,"Polygon"===r.type?1:2,c),new Oi(n,e);case"GeometryCollection":for(o=0,s=r.geometries.length;o<s;o++){var d=Zi({geometry:r.geometries[o],type:"Feature",properties:t.properties},e);d&&l.push(d)}return new Si(l);case"FeatureCollection":for(o=0,s=r.features.length;o<s;o++){var p=Zi(r.features[o],e);p&&l.push(p)}return new Si(l);default:throw new Error("Invalid GeoJSON object.")}}function Ri(t,e,i,n){return t?t(e,i):new Ei(i,n&&n.markersInheritOptions&&n)}function Di(t){return new Z(t[1],t[0],t[2])}function Hi(t,e,i){for(var n,o=[],s=0,r=t.length;s<r;s++)n=e?Hi(t[s],e-1,i):(i||Di)(t[s]),o.push(n);return o}function Fi(t,e){return void 0!==(t=R(t)).alt?[h(t.lng,e),h(t.lat,e),h(t.alt,e)]:[h(t.lng,e),h(t.lat,e)]}function ji(t,e,i,n){for(var o=[],s=0,r=t.length;s<r;s++)o.push(e?ji(t[s],fi(t[s])?0:e-1,i,n):Fi(t[s],n));return!e&&i&&o.length>0&&o.push(o[0].slice()),o}function Ui(t,i){return t.feature?e({},t.feature,{geometry:i}):Wi(i)}function Wi(t){return"Feature"===t.type||"FeatureCollection"===t.type?t:{type:"Feature",properties:{},geometry:t}}var qi={toGeoJSON:function(t){return Ui(this,{type:"Point",coordinates:Fi(this.getLatLng(),t)})}};function Vi(t,e){return new Ni(t,e)}Ei.include(qi),Ii.include(qi),$i.include(qi),Bi.include({toGeoJSON:function(t){var e=!fi(this._latlngs);return Ui(this,{type:(e?"Multi":"")+"LineString",coordinates:ji(this._latlngs,e?1:0,!1,t)})}}),Oi.include({toGeoJSON:function(t){var e=!fi(this._latlngs),i=e&&!fi(this._latlngs[0]),n=ji(this._latlngs,i?2:e?1:0,!0,t);return e||(n=[n]),Ui(this,{type:(i?"Multi":"")+"Polygon",coordinates:n})}}),Li.include({toMultiPoint:function(t){var e=[];return this.eachLayer(function(i){e.push(i.toGeoJSON(t).geometry.coordinates)}),Ui(this,{type:"MultiPoint",coordinates:e})},toGeoJSON:function(t){var e=this.feature&&this.feature.geometry&&this.feature.geometry.type;if("MultiPoint"===e)return this.toMultiPoint(t);var i="GeometryCollection"===e,n=[];return this.eachLayer(function(e){if(e.toGeoJSON){var o=e.toGeoJSON(t);if(i)n.push(o.geometry);else{var s=Wi(o);"FeatureCollection"===s.type?n.push.apply(n,s.features):n.push(s)}}}),i?Ui(this,{geometries:n,type:"GeometryCollection"}):{type:"FeatureCollection",features:n}}});var Gi=Vi,Ki=Mi.extend({options:{opacity:1,alt:"",interactive:!1,crossOrigin:!1,errorOverlayUrl:"",zIndex:1,className:""},initialize:function(t,e,i){this._url=t,this._bounds=N(e),p(this,i)},onAdd:function(){this._image||(this._initImage(),this.options.opacity<1&&this._updateOpacity()),this.options.interactive&&(he(this._image,"leaflet-interactive"),this.addInteractiveTarget(this._image)),this.getPane().appendChild(this._image),this._reset()},onRemove:function(){oe(this._image),this.options.interactive&&this.removeInteractiveTarget(this._image)},setOpacity:function(t){return this.options.opacity=t,this._image&&this._updateOpacity(),this},setStyle:function(t){return t.opacity&&this.setOpacity(t.opacity),this},bringToFront:function(){return this._map&&re(this._image),this},bringToBack:function(){return this._map&&ae(this._image),this},setUrl:function(t){return this._url=t,this._image&&(this._image.src=t),this},setBounds:function(t){return this._bounds=N(t),this._map&&this._reset(),this},getEvents:function(){var t={zoom:this._reset,viewreset:this._reset};return this._zoomAnimated&&(t.zoomanim=this._animateZoom),t},setZIndex:function(t){return this.options.zIndex=t,this._updateZIndex(),this},getBounds:function(){return this._bounds},getElement:function(){return this._image},_initImage:function(){var t="IMG"===this._url.tagName,e=this._image=t?this._url:ne("img");he(e,"leaflet-image-layer"),this._zoomAnimated&&he(e,"leaflet-zoom-animated"),this.options.className&&he(e,this.options.className),e.onselectstart=l,e.onmousemove=l,e.onload=n(this.fire,this,"load"),e.onerror=n(this._overlayOnError,this,"error"),(this.options.crossOrigin||""===this.options.crossOrigin)&&(e.crossOrigin=!0===this.options.crossOrigin?"":this.options.crossOrigin),this.options.zIndex&&this._updateZIndex(),t?this._url=e.src:(e.src=this._url,e.alt=this.options.alt)},_animateZoom:function(t){var e=this._map.getZoomScale(t.zoom),i=this._map._latLngBoundsToNewLayerBounds(this._bounds,t.zoom,t.center).min;fe(this._image,i,e)},_reset:function(){var t=this._image,e=new I(this._map.latLngToLayerPoint(this._bounds.getNorthWest()),this._map.latLngToLayerPoint(this._bounds.getSouthEast())),i=e.getSize();_e(t,e.min),t.style.width=i.x+"px",t.style.height=i.y+"px"},_updateOpacity:function(){ue(this._image,this.options.opacity)},_updateZIndex:function(){this._image&&null!=this.options.zIndex&&(this._image.style.zIndex=this.options.zIndex)},_overlayOnError:function(){this.fire("error");var t=this.options.errorOverlayUrl;t&&this._url!==t&&(this._url=t,this._image.src=t)},getCenter:function(){return this._bounds.getCenter()}}),Ji=Ki.extend({options:{autoplay:!0,loop:!0,keepAspectRatio:!0,muted:!1,playsInline:!0},_initImage:function(){var t="VIDEO"===this._url.tagName,e=this._image=t?this._url:ne("video");if(he(e,"leaflet-image-layer"),this._zoomAnimated&&he(e,"leaflet-zoom-animated"),this.options.className&&he(e,this.options.className),e.onselectstart=l,e.onmousemove=l,e.onloadeddata=n(this.fire,this,"load"),t){for(var i=e.getElementsByTagName("source"),o=[],s=0;s<i.length;s++)o.push(i[s].src);this._url=i.length>0?o:[e.src]}else{_(this._url)||(this._url=[this._url]),!this.options.keepAspectRatio&&Object.prototype.hasOwnProperty.call(e.style,"objectFit")&&(e.style.objectFit="fill"),e.autoplay=!!this.options.autoplay,e.loop=!!this.options.loop,e.muted=!!this.options.muted,e.playsInline=!!this.options.playsInline;for(var r=0;r<this._url.length;r++){var a=ne("source");a.src=this._url[r],e.appendChild(a)}}}});var Yi=Ki.extend({_initImage:function(){var t=this._image=this._url;he(t,"leaflet-image-layer"),this._zoomAnimated&&he(t,"leaflet-zoom-animated"),this.options.className&&he(t,this.options.className),t.onselectstart=l,t.onmousemove=l}});var Xi=Mi.extend({options:{interactive:!1,offset:[0,0],className:"",pane:void 0,content:""},initialize:function(t,e){t&&(t instanceof Z||_(t))?(this._latlng=R(t),p(this,e)):(p(this,t),this._source=e),this.options.content&&(this._content=this.options.content)},openOn:function(t){return(t=arguments.length?t:this._source._map).hasLayer(this)||t.addLayer(this),this},close:function(){return this._map&&this._map.removeLayer(this),this},toggle:function(t){return this._map?this.close():(arguments.length?this._source=t:t=this._source,this._prepareOpen(),this.openOn(t._map)),this},onAdd:function(t){this._zoomAnimated=t._zoomAnimated,this._container||this._initLayout(),t._fadeAnimated&&ue(this._container,0),clearTimeout(this._removeTimeout),this.getPane().appendChild(this._container),this.update(),t._fadeAnimated&&ue(this._container,1),this.bringToFront(),this.options.interactive&&(he(this._container,"leaflet-interactive"),this.addInteractiveTarget(this._container))},onRemove:function(t){t._fadeAnimated?(ue(this._container,0),this._removeTimeout=setTimeout(n(oe,void 0,this._container),200)):oe(this._container),this.options.interactive&&(ce(this._container,"leaflet-interactive"),this.removeInteractiveTarget(this._container))},getLatLng:function(){return this._latlng},setLatLng:function(t){return this._latlng=R(t),this._map&&(this._updatePosition(),this._adjustPan()),this},getContent:function(){return this._content},setContent:function(t){return this._content=t,this.update(),this},getElement:function(){return this._container},update:function(){this._map&&(this._container.style.visibility="hidden",this._updateContent(),this._updateLayout(),this._updatePosition(),this._container.style.visibility="",this._adjustPan())},getEvents:function(){var t={zoom:this._updatePosition,viewreset:this._updatePosition};return this._zoomAnimated&&(t.zoomanim=this._animateZoom),t},isOpen:function(){return!!this._map&&this._map.hasLayer(this)},bringToFront:function(){return this._map&&re(this._container),this},bringToBack:function(){return this._map&&ae(this._container),this},_prepareOpen:function(t){var e=this._source;if(!e._map)return!1;if(e instanceof Si){e=null;var i=this._source._layers;for(var n in i)if(i[n]._map){e=i[n];break}if(!e)return!1;this._source=e}if(!t)if(e.getCenter)t=e.getCenter();else if(e.getLatLng)t=e.getLatLng();else{if(!e.getBounds)throw new Error("Unable to get source layer LatLng.");t=e.getBounds().getCenter()}return this.setLatLng(t),this._map&&this.update(),!0},_updateContent:function(){if(this._content){var t=this._contentNode,e="function"==typeof this._content?this._content(this._source||this):this._content;if("string"==typeof e)t.innerHTML=e;else{for(;t.hasChildNodes();)t.removeChild(t.firstChild);t.appendChild(e)}this.fire("contentupdate")}},_updatePosition:function(){if(this._map){var t=this._map.latLngToLayerPoint(this._latlng),e=$(this.options.offset),i=this._getAnchor();this._zoomAnimated?_e(this._container,t.add(i)):e=e.add(t).add(i);var n=this._containerBottom=-e.y,o=this._containerLeft=-Math.round(this._containerWidth/2)+e.x;this._container.style.bottom=n+"px",this._container.style.left=o+"px"}},_getAnchor:function(){return[0,0]}});We.include({_initOverlay:function(t,e,i,n){var o=e;return o instanceof t||(o=new t(n).setContent(e)),i&&o.setLatLng(i),o}}),Mi.include({_initOverlay:function(t,e,i,n){var o=i;return o instanceof t?(p(o,n),o._source=this):(o=e&&!n?e:new t(n,this)).setContent(i),o}});var Qi=Xi.extend({options:{pane:"popupPane",offset:[0,7],maxWidth:300,minWidth:50,maxHeight:null,autoPan:!0,autoPanPaddingTopLeft:null,autoPanPaddingBottomRight:null,autoPanPadding:[5,5],keepInView:!1,closeButton:!0,autoClose:!0,closeOnEscapeKey:!0,className:""},openOn:function(t){return!(t=arguments.length?t:this._source._map).hasLayer(this)&&t._popup&&t._popup.options.autoClose&&t.removeLayer(t._popup),t._popup=this,Xi.prototype.openOn.call(this,t)},onAdd:function(t){Xi.prototype.onAdd.call(this,t),t.fire("popupopen",{popup:this}),this._source&&(this._source.fire("popupopen",{popup:this},!0),this._source instanceof zi||this._source.on("preclick",$e))},onRemove:function(t){Xi.prototype.onRemove.call(this,t),t.fire("popupclose",{popup:this}),this._source&&(this._source.fire("popupclose",{popup:this},!0),this._source instanceof zi||this._source.off("preclick",$e))},getEvents:function(){var t=Xi.prototype.getEvents.call(this);return(void 0!==this.options.closeOnClick?this.options.closeOnClick:this._map.options.closePopupOnClick)&&(t.preclick=this.close),this.options.keepInView&&(t.moveend=this._adjustPan),t},_initLayout:function(){var t="leaflet-popup",e=this._container=ne("div",t+" "+(this.options.className||"")+" leaflet-zoom-animated"),i=this._wrapper=ne("div",t+"-content-wrapper",e);if(this._contentNode=ne("div",t+"-content",i),Be(e),Ie(this._contentNode),Le(e,"contextmenu",$e),this._tipContainer=ne("div",t+"-tip-container",e),this._tip=ne("div",t+"-tip",this._tipContainer),this.options.closeButton){var n=this._closeButton=ne("a",t+"-close-button",e);n.setAttribute("role","button"),n.setAttribute("aria-label","Close popup"),n.href="#close",n.innerHTML='<span aria-hidden="true">&#215;</span>',Le(n,"click",function(t){Oe(t),this.close()},this)}},_updateLayout:function(){var t=this._contentNode,e=t.style;e.width="",e.whiteSpace="nowrap";var i=t.offsetWidth;i=Math.min(i,this.options.maxWidth),i=Math.max(i,this.options.minWidth),e.width=i+1+"px",e.whiteSpace="",e.height="";var n=this.options.maxHeight,o="leaflet-popup-scrolled";n&&t.offsetHeight>n?(e.height=n+"px",he(t,o)):ce(t,o),this._containerWidth=this._container.offsetWidth},_animateZoom:function(t){var e=this._map._latLngToNewLayerPoint(this._latlng,t.zoom,t.center),i=this._getAnchor();_e(this._container,e.add(i))},_adjustPan:function(){if(this.options.autoPan)if(this._map._panAnim&&this._map._panAnim.stop(),this._autopanning)this._autopanning=!1;else{var t=this._map,e=parseInt(ie(this._container,"marginBottom"),10)||0,i=this._container.offsetHeight+e,n=this._containerWidth,o=new E(this._containerLeft,-i-this._containerBottom);o._add(ge(this._container));var s=t.layerPointToContainerPoint(o),r=$(this.options.autoPanPadding),a=$(this.options.autoPanPaddingTopLeft||r),l=$(this.options.autoPanPaddingBottomRight||r),h=t.getSize(),c=0,d=0;s.x+n+l.x>h.x&&(c=s.x+n-h.x+l.x),s.x-c-a.x<0&&(c=s.x-a.x),s.y+i+l.y>h.y&&(d=s.y+i-h.y+l.y),s.y-d-a.y<0&&(d=s.y-a.y),(c||d)&&(this.options.keepInView&&(this._autopanning=!0),t.fire("autopanstart").panBy([c,d]))}},_getAnchor:function(){return $(this._source&&this._source._getPopupAnchor?this._source._getPopupAnchor():[0,0])}});We.mergeOptions({closePopupOnClick:!0}),We.include({openPopup:function(t,e,i){return this._initOverlay(Qi,t,e,i).openOn(this),this},closePopup:function(t){return(t=arguments.length?t:this._popup)&&t.close(),this}}),Mi.include({bindPopup:function(t,e){return this._popup=this._initOverlay(Qi,this._popup,t,e),this._popupHandlersAdded||(this.on({click:this._openPopup,keypress:this._onKeyPress,remove:this.closePopup,move:this._movePopup}),this._popupHandlersAdded=!0),this},unbindPopup:function(){return this._popup&&(this.off({click:this._openPopup,keypress:this._onKeyPress,remove:this.closePopup,move:this._movePopup}),this._popupHandlersAdded=!1,this._popup=null),this},openPopup:function(t){return this._popup&&(this instanceof Si||(this._popup._source=this),this._popup._prepareOpen(t||this._latlng)&&this._popup.openOn(this._map)),this},closePopup:function(){return this._popup&&this._popup.close(),this},togglePopup:function(){return this._popup&&this._popup.toggle(this),this},isPopupOpen:function(){return!!this._popup&&this._popup.isOpen()},setPopupContent:function(t){return this._popup&&this._popup.setContent(t),this},getPopup:function(){return this._popup},_openPopup:function(t){if(this._popup&&this._map){Ne(t);var e=t.layer||t.target;this._popup._source!==e||e instanceof zi?(this._popup._source=e,this.openPopup(t.latlng)):this._map.hasLayer(this._popup)?this.closePopup():this.openPopup(t.latlng)}},_movePopup:function(t){this._popup.setLatLng(t.latlng)},_onKeyPress:function(t){13===t.originalEvent.keyCode&&this._openPopup(t)}});var tn=Xi.extend({options:{pane:"tooltipPane",offset:[0,0],direction:"auto",permanent:!1,sticky:!1,opacity:.9},onAdd:function(t){Xi.prototype.onAdd.call(this,t),this.setOpacity(this.options.opacity),t.fire("tooltipopen",{tooltip:this}),this._source&&(this.addEventParent(this._source),this._source.fire("tooltipopen",{tooltip:this},!0))},onRemove:function(t){Xi.prototype.onRemove.call(this,t),t.fire("tooltipclose",{tooltip:this}),this._source&&(this.removeEventParent(this._source),this._source.fire("tooltipclose",{tooltip:this},!0))},getEvents:function(){var t=Xi.prototype.getEvents.call(this);return this.options.permanent||(t.preclick=this.close),t},_initLayout:function(){this._contentNode=this._container=ne("div","leaflet-tooltip "+(this.options.className||"")+" leaflet-zoom-"+(this._zoomAnimated?"animated":"hide")),this._container.setAttribute("role","tooltip"),this._container.setAttribute("id","leaflet-tooltip-"+s(this))},_updateLayout:function(){},_adjustPan:function(){},_setPosition:function(t){var e,i,n=this._map,o=this._container,s=n.latLngToContainerPoint(n.getCenter()),r=n.layerPointToContainerPoint(t),a=this.options.direction,l=o.offsetWidth,h=o.offsetHeight,c=$(this.options.offset),d=this._getAnchor();"top"===a?(e=l/2,i=h):"bottom"===a?(e=l/2,i=0):"center"===a?(e=l/2,i=h/2):"right"===a?(e=0,i=h/2):"left"===a?(e=l,i=h/2):r.x<s.x?(a="right",e=0,i=h/2):(a="left",e=l+2*(c.x+d.x),i=h/2),t=t.subtract($(e,i,!0)).add(c).add(d),ce(o,"leaflet-tooltip-right"),ce(o,"leaflet-tooltip-left"),ce(o,"leaflet-tooltip-top"),ce(o,"leaflet-tooltip-bottom"),he(o,"leaflet-tooltip-"+a),_e(o,t)},_updatePosition:function(){var t=this._map.latLngToLayerPoint(this._latlng);this._setPosition(t)},setOpacity:function(t){this.options.opacity=t,this._container&&ue(this._container,t)},_animateZoom:function(t){var e=this._map._latLngToNewLayerPoint(this._latlng,t.zoom,t.center);this._setPosition(e)},_getAnchor:function(){return $(this._source&&this._source._getTooltipAnchor&&!this.options.sticky?this._source._getTooltipAnchor():[0,0])}});We.include({openTooltip:function(t,e,i){return this._initOverlay(tn,t,e,i).openOn(this),this},closeTooltip:function(t){return t.close(),this}}),Mi.include({bindTooltip:function(t,e){return this._tooltip&&this.isTooltipOpen()&&this.unbindTooltip(),this._tooltip=this._initOverlay(tn,this._tooltip,t,e),this._initTooltipInteractions(),this._tooltip.options.permanent&&this._map&&this._map.hasLayer(this)&&this.openTooltip(),this},unbindTooltip:function(){return this._tooltip&&(this._initTooltipInteractions(!0),this.closeTooltip(),this._tooltip=null),this},_initTooltipInteractions:function(t){if(t||!this._tooltipHandlersAdded){var e=t?"off":"on",i={remove:this.closeTooltip,move:this._moveTooltip};this._tooltip.options.permanent?i.add=this._openTooltip:(i.mouseover=this._openTooltip,i.mouseout=this.closeTooltip,i.click=this._openTooltip,this._map?this._addFocusListeners():i.add=this._addFocusListeners),this._tooltip.options.sticky&&(i.mousemove=this._moveTooltip),this[e](i),this._tooltipHandlersAdded=!t}},openTooltip:function(t){return this._tooltip&&(this instanceof Si||(this._tooltip._source=this),this._tooltip._prepareOpen(t)&&(this._tooltip.openOn(this._map),this.getElement?this._setAriaDescribedByOnLayer(this):this.eachLayer&&this.eachLayer(this._setAriaDescribedByOnLayer,this))),this},closeTooltip:function(){if(this._tooltip)return this._tooltip.close()},toggleTooltip:function(){return this._tooltip&&this._tooltip.toggle(this),this},isTooltipOpen:function(){return this._tooltip.isOpen()},setTooltipContent:function(t){return this._tooltip&&this._tooltip.setContent(t),this},getTooltip:function(){return this._tooltip},_addFocusListeners:function(){this.getElement?this._addFocusListenersOnLayer(this):this.eachLayer&&this.eachLayer(this._addFocusListenersOnLayer,this)},_addFocusListenersOnLayer:function(t){var e="function"==typeof t.getElement&&t.getElement();e&&(Le(e,"focus",function(){this._tooltip._source=t,this.openTooltip()},this),Le(e,"blur",this.closeTooltip,this))},_setAriaDescribedByOnLayer:function(t){var e="function"==typeof t.getElement&&t.getElement();e&&e.setAttribute("aria-describedby",this._tooltip._container.id)},_openTooltip:function(t){if(this._tooltip&&this._map)if(this._map.dragging&&this._map.dragging.moving()&&!this._openOnceFlag){this._openOnceFlag=!0;var e=this;this._map.once("moveend",function(){e._openOnceFlag=!1,e._openTooltip(t)})}else this._tooltip._source=t.layer||t.target,this.openTooltip(this._tooltip.options.sticky?t.latlng:void 0)},_moveTooltip:function(t){var e,i,n=t.latlng;this._tooltip.options.sticky&&t.originalEvent&&(e=this._map.mouseEventToContainerPoint(t.originalEvent),i=this._map.containerPointToLayerPoint(e),n=this._map.layerPointToLatLng(i)),this._tooltip.setLatLng(n)}});var en=Ti.extend({options:{iconSize:[12,12],html:!1,bgPos:null,className:"leaflet-div-icon"},createIcon:function(t){var e=t&&"DIV"===t.tagName?t:document.createElement("div"),i=this.options;if(i.html instanceof Element?(se(e),e.appendChild(i.html)):e.innerHTML=!1!==i.html?i.html:"",i.bgPos){var n=$(i.bgPos);e.style.backgroundPosition=-n.x+"px "+-n.y+"px"}return this._setIconStyles(e,"icon"),e},createShadow:function(){return null}});Ti.Default=Ai;var nn=Mi.extend({options:{tileSize:256,opacity:1,updateWhenIdle:$t.mobile,updateWhenZooming:!0,updateInterval:200,zIndex:1,bounds:null,minZoom:0,maxZoom:void 0,maxNativeZoom:void 0,minNativeZoom:void 0,noWrap:!1,pane:"tilePane",className:"",keepBuffer:2},initialize:function(t){p(this,t)},onAdd:function(){this._initContainer(),this._levels={},this._tiles={},this._resetView()},beforeAdd:function(t){t._addZoomLimit(this)},onRemove:function(t){this._removeAllTiles(),oe(this._container),t._removeZoomLimit(this),this._container=null,this._tileZoom=void 0},bringToFront:function(){return this._map&&(re(this._container),this._setAutoZIndex(Math.max)),this},bringToBack:function(){return this._map&&(ae(this._container),this._setAutoZIndex(Math.min)),this},getContainer:function(){return this._container},setOpacity:function(t){return this.options.opacity=t,this._updateOpacity(),this},setZIndex:function(t){return this.options.zIndex=t,this._updateZIndex(),this},isLoading:function(){return this._loading},redraw:function(){if(this._map){this._removeAllTiles();var t=this._clampZoom(this._map.getZoom());t!==this._tileZoom&&(this._tileZoom=t,this._updateLevels()),this._update()}return this},getEvents:function(){var t={viewprereset:this._invalidateAll,viewreset:this._resetView,zoom:this._resetView,moveend:this._onMoveEnd};return this.options.updateWhenIdle||(this._onMove||(this._onMove=r(this._onMoveEnd,this.options.updateInterval,this)),t.move=this._onMove),this._zoomAnimated&&(t.zoomanim=this._animateZoom),t},createTile:function(){return document.createElement("div")},getTileSize:function(){var t=this.options.tileSize;return t instanceof E?t:new E(t,t)},_updateZIndex:function(){this._container&&null!=this.options.zIndex&&(this._container.style.zIndex=this.options.zIndex)},_setAutoZIndex:function(t){for(var e,i=this.getPane().children,n=-t(-1/0,1/0),o=0,s=i.length;o<s;o++)e=i[o].style.zIndex,i[o]!==this._container&&e&&(n=t(n,+e));isFinite(n)&&(this.options.zIndex=n+t(-1,1),this._updateZIndex())},_updateOpacity:function(){if(this._map&&!$t.ielt9){ue(this._container,this.options.opacity);var t=+new Date,e=!1,i=!1;for(var n in this._tiles){var o=this._tiles[n];if(o.current&&o.loaded){var s=Math.min(1,(t-o.loaded)/200);ue(o.el,s),s<1?e=!0:(o.active?i=!0:this._onOpaqueTile(o),o.active=!0)}}i&&!this._noPrune&&this._pruneTiles(),e&&(M(this._fadeFrame),this._fadeFrame=C(this._updateOpacity,this))}},_onOpaqueTile:l,_initContainer:function(){this._container||(this._container=ne("div","leaflet-layer "+(this.options.className||"")),this._updateZIndex(),this.options.opacity<1&&this._updateOpacity(),this.getPane().appendChild(this._container))},_updateLevels:function(){var t=this._tileZoom,e=this.options.maxZoom;if(void 0!==t){for(var i in this._levels)i=Number(i),this._levels[i].el.children.length||i===t?(this._levels[i].el.style.zIndex=e-Math.abs(t-i),this._onUpdateLevel(i)):(oe(this._levels[i].el),this._removeTilesAtZoom(i),this._onRemoveLevel(i),delete this._levels[i]);var n=this._levels[t],o=this._map;return n||((n=this._levels[t]={}).el=ne("div","leaflet-tile-container leaflet-zoom-animated",this._container),n.el.style.zIndex=e,n.origin=o.project(o.unproject(o.getPixelOrigin()),t).round(),n.zoom=t,this._setZoomTransform(n,o.getCenter(),o.getZoom()),this._onCreateLevel(n)),this._level=n,n}},_onUpdateLevel:l,_onRemoveLevel:l,_onCreateLevel:l,_pruneTiles:function(){if(this._map){var t,e,i=this._map.getZoom();if(i>this.options.maxZoom||i<this.options.minZoom)this._removeAllTiles();else{for(t in this._tiles)(e=this._tiles[t]).retain=e.current;for(t in this._tiles)if((e=this._tiles[t]).current&&!e.active){var n=e.coords;this._retainParent(n.x,n.y,n.z,n.z-5)||this._retainChildren(n.x,n.y,n.z,n.z+2)}for(t in this._tiles)this._tiles[t].retain||this._removeTile(t)}}},_removeTilesAtZoom:function(t){for(var e in this._tiles)this._tiles[e].coords.z===t&&this._removeTile(e)},_removeAllTiles:function(){for(var t in this._tiles)this._removeTile(t)},_invalidateAll:function(){for(var t in this._levels)oe(this._levels[t].el),this._onRemoveLevel(Number(t)),delete this._levels[t];this._removeAllTiles(),this._tileZoom=void 0},_retainParent:function(t,e,i,n){var o=Math.floor(t/2),s=Math.floor(e/2),r=i-1,a=new E(+o,+s);a.z=+r;var l=this._tileCoordsToKey(a),h=this._tiles[l];return h&&h.active?(h.retain=!0,!0):(h&&h.loaded&&(h.retain=!0),r>n&&this._retainParent(o,s,r,n))},_retainChildren:function(t,e,i,n){for(var o=2*t;o<2*t+2;o++)for(var s=2*e;s<2*e+2;s++){var r=new E(o,s);r.z=i+1;var a=this._tileCoordsToKey(r),l=this._tiles[a];l&&l.active?l.retain=!0:(l&&l.loaded&&(l.retain=!0),i+1<n&&this._retainChildren(o,s,i+1,n))}},_resetView:function(t){var e=t&&(t.pinch||t.flyTo);this._setView(this._map.getCenter(),this._map.getZoom(),e,e)},_animateZoom:function(t){this._setView(t.center,t.zoom,!0,t.noUpdate)},_clampZoom:function(t){var e=this.options;return void 0!==e.minNativeZoom&&t<e.minNativeZoom?e.minNativeZoom:void 0!==e.maxNativeZoom&&e.maxNativeZoom<t?e.maxNativeZoom:t},_setView:function(t,e,i,n){var o=Math.round(e);o=void 0!==this.options.maxZoom&&o>this.options.maxZoom||void 0!==this.options.minZoom&&o<this.options.minZoom?void 0:this._clampZoom(o),n&&!(this.options.updateWhenZooming&&o!==this._tileZoom)||(this._tileZoom=o,this._abortLoading&&this._abortLoading(),this._updateLevels(),this._resetGrid(),void 0!==o&&this._update(t),i||this._pruneTiles(),this._noPrune=!!i),this._setZoomTransforms(t,e)},_setZoomTransforms:function(t,e){for(var i in this._levels)this._setZoomTransform(this._levels[i],t,e)},_setZoomTransform:function(t,e,i){var n=this._map.getZoomScale(i,t.zoom),o=t.origin.multiplyBy(n).subtract(this._map._getNewPixelOrigin(e,i)).round();$t.any3d?fe(t.el,o,n):_e(t.el,o)},_resetGrid:function(){var t=this._map,e=t.options.crs,i=this._tileSize=this.getTileSize(),n=this._tileZoom,o=this._map.getPixelWorldBounds(this._tileZoom);o&&(this._globalTileRange=this._pxBoundsToTileRange(o)),this._wrapX=e.wrapLng&&!this.options.noWrap&&[Math.floor(t.project([0,e.wrapLng[0]],n).x/i.x),Math.ceil(t.project([0,e.wrapLng[1]],n).x/i.y)],this._wrapY=e.wrapLat&&!this.options.noWrap&&[Math.floor(t.project([e.wrapLat[0],0],n).y/i.x),Math.ceil(t.project([e.wrapLat[1],0],n).y/i.y)]},_onMoveEnd:function(){this._map&&!this._map._animatingZoom&&this._update()},_getTiledPixelBounds:function(t){var e=this._map,i=e._animatingZoom?Math.max(e._animateToZoom,e.getZoom()):e.getZoom(),n=e.getZoomScale(i,this._tileZoom),o=e.project(t,this._tileZoom).floor(),s=e.getSize().divideBy(2*n);return new I(o.subtract(s),o.add(s))},_update:function(t){var e=this._map;if(e){var i=this._clampZoom(e.getZoom());if(void 0===t&&(t=e.getCenter()),void 0!==this._tileZoom){var n=this._getTiledPixelBounds(t),o=this._pxBoundsToTileRange(n),s=o.getCenter(),r=[],a=this.options.keepBuffer,l=new I(o.getBottomLeft().subtract([a,-a]),o.getTopRight().add([a,-a]));if(!(isFinite(o.min.x)&&isFinite(o.min.y)&&isFinite(o.max.x)&&isFinite(o.max.y)))throw new Error("Attempted to load an infinite number of tiles");for(var h in this._tiles){var c=this._tiles[h].coords;c.z===this._tileZoom&&l.contains(new E(c.x,c.y))||(this._tiles[h].current=!1)}if(Math.abs(i-this._tileZoom)>1)this._setView(t,i);else{for(var d=o.min.y;d<=o.max.y;d++)for(var p=o.min.x;p<=o.max.x;p++){var u=new E(p,d);if(u.z=this._tileZoom,this._isValidTile(u)){var m=this._tiles[this._tileCoordsToKey(u)];m?m.current=!0:r.push(u)}}if(r.sort(function(t,e){return t.distanceTo(s)-e.distanceTo(s)}),0!==r.length){this._loading||(this._loading=!0,this.fire("loading"));var f=document.createDocumentFragment();for(p=0;p<r.length;p++)this._addTile(r[p],f);this._level.el.appendChild(f)}}}}},_isValidTile:function(t){var e=this._map.options.crs;if(!e.infinite){var i=this._globalTileRange;if(!e.wrapLng&&(t.x<i.min.x||t.x>i.max.x)||!e.wrapLat&&(t.y<i.min.y||t.y>i.max.y))return!1}if(!this.options.bounds)return!0;var n=this._tileCoordsToBounds(t);return N(this.options.bounds).overlaps(n)},_keyToBounds:function(t){return this._tileCoordsToBounds(this._keyToTileCoords(t))},_tileCoordsToNwSe:function(t){var e=this._map,i=this.getTileSize(),n=t.scaleBy(i),o=n.add(i);return[e.unproject(n,t.z),e.unproject(o,t.z)]},_tileCoordsToBounds:function(t){var e=this._tileCoordsToNwSe(t),i=new O(e[0],e[1]);return this.options.noWrap||(i=this._map.wrapLatLngBounds(i)),i},_tileCoordsToKey:function(t){return t.x+":"+t.y+":"+t.z},_keyToTileCoords:function(t){var e=t.split(":"),i=new E(+e[0],+e[1]);return i.z=+e[2],i},_removeTile:function(t){var e=this._tiles[t];e&&(oe(e.el),delete this._tiles[t],this.fire("tileunload",{tile:e.el,coords:this._keyToTileCoords(t)}))},_initTile:function(t){he(t,"leaflet-tile");var e=this.getTileSize();t.style.width=e.x+"px",t.style.height=e.y+"px",t.onselectstart=l,t.onmousemove=l,$t.ielt9&&this.options.opacity<1&&ue(t,this.options.opacity)},_addTile:function(t,e){var i=this._getTilePos(t),o=this._tileCoordsToKey(t),s=this.createTile(this._wrapCoords(t),n(this._tileReady,this,t));this._initTile(s),this.createTile.length<2&&C(n(this._tileReady,this,t,null,s)),_e(s,i),this._tiles[o]={el:s,coords:t,current:!0},e.appendChild(s),this.fire("tileloadstart",{tile:s,coords:t})},_tileReady:function(t,e,i){e&&this.fire("tileerror",{error:e,tile:i,coords:t});var o=this._tileCoordsToKey(t);(i=this._tiles[o])&&(i.loaded=+new Date,this._map._fadeAnimated?(ue(i.el,0),M(this._fadeFrame),this._fadeFrame=C(this._updateOpacity,this)):(i.active=!0,this._pruneTiles()),e||(he(i.el,"leaflet-tile-loaded"),this.fire("tileload",{tile:i.el,coords:t})),this._noTilesToLoad()&&(this._loading=!1,this.fire("load"),$t.ielt9||!this._map._fadeAnimated?C(this._pruneTiles,this):setTimeout(n(this._pruneTiles,this),250)))},_getTilePos:function(t){return t.scaleBy(this.getTileSize()).subtract(this._level.origin)},_wrapCoords:function(t){var e=new E(this._wrapX?a(t.x,this._wrapX):t.x,this._wrapY?a(t.y,this._wrapY):t.y);return e.z=t.z,e},_pxBoundsToTileRange:function(t){var e=this.getTileSize();return new I(t.min.unscaleBy(e).floor(),t.max.unscaleBy(e).ceil().subtract([1,1]))},_noTilesToLoad:function(){for(var t in this._tiles)if(!this._tiles[t].loaded)return!1;return!0}});var on=nn.extend({options:{minZoom:0,maxZoom:18,subdomains:"abc",errorTileUrl:"",zoomOffset:0,tms:!1,zoomReverse:!1,detectRetina:!1,crossOrigin:!1,referrerPolicy:!1},initialize:function(t,e){this._url=t,(e=p(this,e)).detectRetina&&$t.retina&&e.maxZoom>0?(e.tileSize=Math.floor(e.tileSize/2),e.zoomReverse?(e.zoomOffset--,e.minZoom=Math.min(e.maxZoom,e.minZoom+1)):(e.zoomOffset++,e.maxZoom=Math.max(e.minZoom,e.maxZoom-1)),e.minZoom=Math.max(0,e.minZoom)):e.zoomReverse?e.minZoom=Math.min(e.maxZoom,e.minZoom):e.maxZoom=Math.max(e.minZoom,e.maxZoom),"string"==typeof e.subdomains&&(e.subdomains=e.subdomains.split("")),this.on("tileunload",this._onTileRemove)},setUrl:function(t,e){return this._url===t&&void 0===e&&(e=!0),this._url=t,e||this.redraw(),this},createTile:function(t,e){var i=document.createElement("img");return Le(i,"load",n(this._tileOnLoad,this,e,i)),Le(i,"error",n(this._tileOnError,this,e,i)),(this.options.crossOrigin||""===this.options.crossOrigin)&&(i.crossOrigin=!0===this.options.crossOrigin?"":this.options.crossOrigin),"string"==typeof this.options.referrerPolicy&&(i.referrerPolicy=this.options.referrerPolicy),i.alt="",i.src=this.getTileUrl(t),i},getTileUrl:function(t){var i={r:$t.retina?"@2x":"",s:this._getSubdomain(t),x:t.x,y:t.y,z:this._getZoomForUrl()};if(this._map&&!this._map.options.crs.infinite){var n=this._globalTileRange.max.y-t.y;this.options.tms&&(i.y=n),i["-y"]=n}return f(this._url,e(i,this.options))},_tileOnLoad:function(t,e){$t.ielt9?setTimeout(n(t,this,null,e),0):t(null,e)},_tileOnError:function(t,e,i){var n=this.options.errorTileUrl;n&&e.getAttribute("src")!==n&&(e.src=n),t(i,e)},_onTileRemove:function(t){t.tile.onload=null},_getZoomForUrl:function(){var t=this._tileZoom;return this.options.zoomReverse&&(t=this.options.maxZoom-t),t+this.options.zoomOffset},_getSubdomain:function(t){var e=Math.abs(t.x+t.y)%this.options.subdomains.length;return this.options.subdomains[e]},_abortLoading:function(){var t,e;for(t in this._tiles)if(this._tiles[t].coords.z!==this._tileZoom&&((e=this._tiles[t].el).onload=l,e.onerror=l,!e.complete)){e.src=v;var i=this._tiles[t].coords;oe(e),delete this._tiles[t],this.fire("tileabort",{tile:e,coords:i})}},_removeTile:function(t){var e=this._tiles[t];if(e)return e.el.setAttribute("src",v),nn.prototype._removeTile.call(this,t)},_tileReady:function(t,e,i){if(this._map&&(!i||i.getAttribute("src")!==v))return nn.prototype._tileReady.call(this,t,e,i)}});function sn(t,e){return new on(t,e)}var rn=on.extend({defaultWmsParams:{service:"WMS",request:"GetMap",layers:"",styles:"",format:"image/jpeg",transparent:!1,version:"1.1.1"},options:{crs:null,uppercase:!1},initialize:function(t,i){this._url=t;var n=e({},this.defaultWmsParams);for(var o in i)o in this.options||(n[o]=i[o]);var s=(i=p(this,i)).detectRetina&&$t.retina?2:1,r=this.getTileSize();n.width=r.x*s,n.height=r.y*s,this.wmsParams=n},onAdd:function(t){this._crs=this.options.crs||t.options.crs,this._wmsVersion=parseFloat(this.wmsParams.version),this.wmsParams[this._wmsVersion>=1.3?"crs":"srs"]=this._crs.code,on.prototype.onAdd.call(this,t)},getTileUrl:function(t){var e=this._tileCoordsToNwSe(t),i=this._crs,n=B(i.project(e[0]),i.project(e[1])),o=n.min,s=n.max,r=(this._wmsVersion>=1.3&&this._crs===ki?[o.y,o.x,s.y,s.x]:[o.x,o.y,s.x,s.y]).join(","),a=on.prototype.getTileUrl.call(this,t);return a+u(this.wmsParams,a,this.options.uppercase)+(this.options.uppercase?"&BBOX=":"&bbox=")+r},setParams:function(t,i){return e(this.wmsParams,t),i||this.redraw(),this}});on.WMS=rn,sn.wms=function(t,e){return new rn(t,e)};var an=Mi.extend({options:{padding:.1},initialize:function(t){p(this,t),s(this),this._layers=this._layers||{}},onAdd:function(){this._container||(this._initContainer(),he(this._container,"leaflet-zoom-animated")),this.getPane().appendChild(this._container),this._update(),this.on("update",this._updatePaths,this)},onRemove:function(){this.off("update",this._updatePaths,this),this._destroyContainer()},getEvents:function(){var t={viewreset:this._reset,zoom:this._onZoom,moveend:this._update,zoomend:this._onZoomEnd};return this._zoomAnimated&&(t.zoomanim=this._onAnimZoom),t},_onAnimZoom:function(t){this._updateTransform(t.center,t.zoom)},_onZoom:function(){this._updateTransform(this._map.getCenter(),this._map.getZoom())},_updateTransform:function(t,e){var i=this._map.getZoomScale(e,this._zoom),n=this._map.getSize().multiplyBy(.5+this.options.padding),o=this._map.project(this._center,e),s=n.multiplyBy(-i).add(o).subtract(this._map._getNewPixelOrigin(t,e));$t.any3d?fe(this._container,s,i):_e(this._container,s)},_reset:function(){for(var t in this._update(),this._updateTransform(this._center,this._zoom),this._layers)this._layers[t]._reset()},_onZoomEnd:function(){for(var t in this._layers)this._layers[t]._project()},_updatePaths:function(){for(var t in this._layers)this._layers[t]._update()},_update:function(){var t=this.options.padding,e=this._map.getSize(),i=this._map.containerPointToLayerPoint(e.multiplyBy(-t)).round();this._bounds=new I(i,i.add(e.multiplyBy(1+2*t)).round()),this._center=this._map.getCenter(),this._zoom=this._map.getZoom()}}),ln=an.extend({options:{tolerance:0},getEvents:function(){var t=an.prototype.getEvents.call(this);return t.viewprereset=this._onViewPreReset,t},_onViewPreReset:function(){this._postponeUpdatePaths=!0},onAdd:function(){an.prototype.onAdd.call(this),this._draw()},_initContainer:function(){var t=this._container=document.createElement("canvas");Le(t,"mousemove",this._onMouseMove,this),Le(t,"click dblclick mousedown mouseup contextmenu",this._onClick,this),Le(t,"mouseout",this._handleMouseOut,this),t._leaflet_disable_events=!0,this._ctx=t.getContext("2d")},_destroyContainer:function(){M(this._redrawRequest),delete this._ctx,oe(this._container),Te(this._container),delete this._container},_updatePaths:function(){if(!this._postponeUpdatePaths){for(var t in this._redrawBounds=null,this._layers)this._layers[t]._update();this._redraw()}},_update:function(){if(!this._map._animatingZoom||!this._bounds){an.prototype._update.call(this);var t=this._bounds,e=this._container,i=t.getSize(),n=$t.retina?2:1;_e(e,t.min),e.width=n*i.x,e.height=n*i.y,e.style.width=i.x+"px",e.style.height=i.y+"px",$t.retina&&this._ctx.scale(2,2),this._ctx.translate(-t.min.x,-t.min.y),this.fire("update")}},_reset:function(){an.prototype._reset.call(this),this._postponeUpdatePaths&&(this._postponeUpdatePaths=!1,this._updatePaths())},_initPath:function(t){this._updateDashArray(t),this._layers[s(t)]=t;var e=t._order={layer:t,prev:this._drawLast,next:null};this._drawLast&&(this._drawLast.next=e),this._drawLast=e,this._drawFirst=this._drawFirst||this._drawLast},_addPath:function(t){this._requestRedraw(t)},_removePath:function(t){var e=t._order,i=e.next,n=e.prev;i?i.prev=n:this._drawLast=n,n?n.next=i:this._drawFirst=i,delete t._order,delete this._layers[s(t)],this._requestRedraw(t)},_updatePath:function(t){this._extendRedrawBounds(t),t._project(),t._update(),this._requestRedraw(t)},_updateStyle:function(t){this._updateDashArray(t),this._requestRedraw(t)},_updateDashArray:function(t){if("string"==typeof t.options.dashArray){var e,i,n=t.options.dashArray.split(/[, ]+/),o=[];for(i=0;i<n.length;i++){if(e=Number(n[i]),isNaN(e))return;o.push(e)}t.options._dashArray=o}else t.options._dashArray=t.options.dashArray},_requestRedraw:function(t){this._map&&(this._extendRedrawBounds(t),this._redrawRequest=this._redrawRequest||C(this._redraw,this))},_extendRedrawBounds:function(t){if(t._pxBounds){var e=(t.options.weight||0)+1;this._redrawBounds=this._redrawBounds||new I,this._redrawBounds.extend(t._pxBounds.min.subtract([e,e])),this._redrawBounds.extend(t._pxBounds.max.add([e,e]))}},_redraw:function(){this._redrawRequest=null,this._redrawBounds&&(this._redrawBounds.min._floor(),this._redrawBounds.max._ceil()),this._clear(),this._draw(),this._redrawBounds=null},_clear:function(){var t=this._redrawBounds;if(t){var e=t.getSize();this._ctx.clearRect(t.min.x,t.min.y,e.x,e.y)}else this._ctx.save(),this._ctx.setTransform(1,0,0,1,0,0),this._ctx.clearRect(0,0,this._container.width,this._container.height),this._ctx.restore()},_draw:function(){var t,e=this._redrawBounds;if(this._ctx.save(),e){var i=e.getSize();this._ctx.beginPath(),this._ctx.rect(e.min.x,e.min.y,i.x,i.y),this._ctx.clip()}this._drawing=!0;for(var n=this._drawFirst;n;n=n.next)t=n.layer,(!e||t._pxBounds&&t._pxBounds.intersects(e))&&t._updatePath();this._drawing=!1,this._ctx.restore()},_updatePoly:function(t,e){if(this._drawing){var i,n,o,s,r=t._parts,a=r.length,l=this._ctx;if(a){for(l.beginPath(),i=0;i<a;i++){for(n=0,o=r[i].length;n<o;n++)l[n?"lineTo":"moveTo"]((s=r[i][n]).x,s.y);e&&l.closePath()}this._fillStroke(l,t)}}},_updateCircle:function(t){if(this._drawing&&!t._empty()){var e=t._point,i=this._ctx,n=Math.max(Math.round(t._radius),1),o=(Math.max(Math.round(t._radiusY),1)||n)/n;1!==o&&(i.save(),i.scale(1,o)),i.beginPath(),i.arc(e.x,e.y/o,n,0,2*Math.PI,!1),1!==o&&i.restore(),this._fillStroke(i,t)}},_fillStroke:function(t,e){var i=e.options;i.fill&&(t.globalAlpha=i.fillOpacity,t.fillStyle=i.fillColor||i.color,t.fill(i.fillRule||"evenodd")),i.stroke&&0!==i.weight&&(t.setLineDash&&t.setLineDash(e.options&&e.options._dashArray||[]),t.globalAlpha=i.opacity,t.lineWidth=i.weight,t.strokeStyle=i.color,t.lineCap=i.lineCap,t.lineJoin=i.lineJoin,t.stroke())},_onClick:function(t){for(var e,i,n=this._map.mouseEventToLayerPoint(t),o=this._drawFirst;o;o=o.next)(e=o.layer).options.interactive&&e._containsPoint(n)&&("click"!==t.type&&"preclick"!==t.type||!this._map._draggableMoved(e))&&(i=e);this._fireEvent(!!i&&[i],t)},_onMouseMove:function(t){if(this._map&&!this._map.dragging.moving()&&!this._map._animatingZoom){var e=this._map.mouseEventToLayerPoint(t);this._handleMouseHover(t,e)}},_handleMouseOut:function(t){var e=this._hoveredLayer;e&&(ce(this._container,"leaflet-interactive"),this._fireEvent([e],t,"mouseout"),this._hoveredLayer=null,this._mouseHoverThrottled=!1)},_handleMouseHover:function(t,e){if(!this._mouseHoverThrottled){for(var i,o,s=this._drawFirst;s;s=s.next)(i=s.layer).options.interactive&&i._containsPoint(e)&&(o=i);o!==this._hoveredLayer&&(this._handleMouseOut(t),o&&(he(this._container,"leaflet-interactive"),this._fireEvent([o],t,"mouseover"),this._hoveredLayer=o)),this._fireEvent(!!this._hoveredLayer&&[this._hoveredLayer],t),this._mouseHoverThrottled=!0,setTimeout(n(function(){this._mouseHoverThrottled=!1},this),32)}},_fireEvent:function(t,e,i){this._map._fireDOMEvent(e,i||e.type,t)},_bringToFront:function(t){var e=t._order;if(e){var i=e.next,n=e.prev;i&&(i.prev=n,n?n.next=i:i&&(this._drawFirst=i),e.prev=this._drawLast,this._drawLast.next=e,e.next=null,this._drawLast=e,this._requestRedraw(t))}},_bringToBack:function(t){var e=t._order;if(e){var i=e.next,n=e.prev;n&&(n.next=i,i?i.prev=n:n&&(this._drawLast=n),e.prev=null,e.next=this._drawFirst,this._drawFirst.prev=e,this._drawFirst=e,this._requestRedraw(t))}}});function hn(t){return $t.canvas?new ln(t):null}var cn=function(){try{return document.namespaces.add("lvml","urn:schemas-microsoft-com:vml"),function(t){return document.createElement("<lvml:"+t+' class="lvml">')}}catch(t){}return function(t){return document.createElement("<"+t+' xmlns="urn:schemas-microsoft.com:vml" class="lvml">')}}(),dn={_initContainer:function(){this._container=ne("div","leaflet-vml-container")},_update:function(){this._map._animatingZoom||(an.prototype._update.call(this),this.fire("update"))},_initPath:function(t){var e=t._container=cn("shape");he(e,"leaflet-vml-shape "+(this.options.className||"")),e.coordsize="1 1",t._path=cn("path"),e.appendChild(t._path),this._updateStyle(t),this._layers[s(t)]=t},_addPath:function(t){var e=t._container;this._container.appendChild(e),t.options.interactive&&t.addInteractiveTarget(e)},_removePath:function(t){var e=t._container;oe(e),t.removeInteractiveTarget(e),delete this._layers[s(t)]},_updateStyle:function(t){var e=t._stroke,i=t._fill,n=t.options,o=t._container;o.stroked=!!n.stroke,o.filled=!!n.fill,n.stroke?(e||(e=t._stroke=cn("stroke")),o.appendChild(e),e.weight=n.weight+"px",e.color=n.color,e.opacity=n.opacity,e.dashStyle=n.dashArray?_(n.dashArray)?n.dashArray.join(" "):n.dashArray.replace(/( *, *)/g," "):"",e.endcap=n.lineCap.replace("butt","flat"),e.joinstyle=n.lineJoin):e&&(o.removeChild(e),t._stroke=null),n.fill?(i||(i=t._fill=cn("fill")),o.appendChild(i),i.color=n.fillColor||n.color,i.opacity=n.fillOpacity):i&&(o.removeChild(i),t._fill=null)},_updateCircle:function(t){var e=t._point.round(),i=Math.round(t._radius),n=Math.round(t._radiusY||i);this._setPath(t,t._empty()?"M0 0":"AL "+e.x+","+e.y+" "+i+","+n+" 0,23592600")},_setPath:function(t,e){t._path.v=e},_bringToFront:function(t){re(t._container)},_bringToBack:function(t){ae(t._container)}},pn=$t.vml?cn:G,un=an.extend({_initContainer:function(){this._container=pn("svg"),this._container.setAttribute("pointer-events","none"),this._rootGroup=pn("g"),this._container.appendChild(this._rootGroup)},_destroyContainer:function(){oe(this._container),Te(this._container),delete this._container,delete this._rootGroup,delete this._svgSize},_update:function(){if(!this._map._animatingZoom||!this._bounds){an.prototype._update.call(this);var t=this._bounds,e=t.getSize(),i=this._container;this._svgSize&&this._svgSize.equals(e)||(this._svgSize=e,i.setAttribute("width",e.x),i.setAttribute("height",e.y)),_e(i,t.min),i.setAttribute("viewBox",[t.min.x,t.min.y,e.x,e.y].join(" ")),this.fire("update")}},_initPath:function(t){var e=t._path=pn("path");t.options.className&&he(e,t.options.className),t.options.interactive&&he(e,"leaflet-interactive"),this._updateStyle(t),this._layers[s(t)]=t},_addPath:function(t){this._rootGroup||this._initContainer(),this._rootGroup.appendChild(t._path),t.addInteractiveTarget(t._path)},_removePath:function(t){oe(t._path),t.removeInteractiveTarget(t._path),delete this._layers[s(t)]},_updatePath:function(t){t._project(),t._update()},_updateStyle:function(t){var e=t._path,i=t.options;e&&(i.stroke?(e.setAttribute("stroke",i.color),e.setAttribute("stroke-opacity",i.opacity),e.setAttribute("stroke-width",i.weight),e.setAttribute("stroke-linecap",i.lineCap),e.setAttribute("stroke-linejoin",i.lineJoin),i.dashArray?e.setAttribute("stroke-dasharray",i.dashArray):e.removeAttribute("stroke-dasharray"),i.dashOffset?e.setAttribute("stroke-dashoffset",i.dashOffset):e.removeAttribute("stroke-dashoffset")):e.setAttribute("stroke","none"),i.fill?(e.setAttribute("fill",i.fillColor||i.color),e.setAttribute("fill-opacity",i.fillOpacity),e.setAttribute("fill-rule",i.fillRule||"evenodd")):e.setAttribute("fill","none"))},_updatePoly:function(t,e){this._setPath(t,K(t._parts,e))},_updateCircle:function(t){var e=t._point,i=Math.max(Math.round(t._radius),1),n="a"+i+","+(Math.max(Math.round(t._radiusY),1)||i)+" 0 1,0 ",o=t._empty()?"M0 0":"M"+(e.x-i)+","+e.y+n+2*i+",0 "+n+2*-i+",0 ";this._setPath(t,o)},_setPath:function(t,e){t._path.setAttribute("d",e)},_bringToFront:function(t){re(t._path)},_bringToBack:function(t){ae(t._path)}});function mn(t){return $t.svg||$t.vml?new un(t):null}$t.vml&&un.include(dn),We.include({getRenderer:function(t){var e=t.options.renderer||this._getPaneRenderer(t.options.pane)||this.options.renderer||this._renderer;return e||(e=this._renderer=this._createRenderer()),this.hasLayer(e)||this.addLayer(e),e},_getPaneRenderer:function(t){if("overlayPane"===t||void 0===t)return!1;var e=this._paneRenderers[t];return void 0===e&&(e=this._createRenderer({pane:t}),this._paneRenderers[t]=e),e},_createRenderer:function(t){return this.options.preferCanvas&&hn(t)||mn(t)}});var fn=Oi.extend({initialize:function(t,e){Oi.prototype.initialize.call(this,this._boundsToLatLngs(t),e)},setBounds:function(t){return this.setLatLngs(this._boundsToLatLngs(t))},_boundsToLatLngs:function(t){return[(t=N(t)).getSouthWest(),t.getNorthWest(),t.getNorthEast(),t.getSouthEast()]}});un.create=pn,un.pointsToPath=K,Ni.geometryToLayer=Zi,Ni.coordsToLatLng=Di,Ni.coordsToLatLngs=Hi,Ni.latLngToCoords=Fi,Ni.latLngsToCoords=ji,Ni.getFeature=Ui,Ni.asFeature=Wi,We.mergeOptions({boxZoom:!0});var _n=Xe.extend({initialize:function(t){this._map=t,this._container=t._container,this._pane=t._panes.overlayPane,this._resetStateTimeout=0,t.on("unload",this._destroy,this)},addHooks:function(){Le(this._container,"mousedown",this._onMouseDown,this)},removeHooks:function(){Te(this._container,"mousedown",this._onMouseDown,this)},moved:function(){return this._moved},_destroy:function(){oe(this._pane),delete this._pane},_resetState:function(){this._resetStateTimeout=0,this._moved=!1},_clearDeferredResetState:function(){0!==this._resetStateTimeout&&(clearTimeout(this._resetStateTimeout),this._resetStateTimeout=0)},_onMouseDown:function(t){if(!t.shiftKey||1!==t.which&&1!==t.button)return!1;this._clearDeferredResetState(),this._resetState(),Vt(),ye(),this._startPoint=this._map.mouseEventToContainerPoint(t),Le(document,{contextmenu:Ne,mousemove:this._onMouseMove,mouseup:this._onMouseUp,keydown:this._onKeyDown},this)},_onMouseMove:function(t){this._moved||(this._moved=!0,this._box=ne("div","leaflet-zoom-box",this._container),he(this._container,"leaflet-crosshair"),this._map.fire("boxzoomstart")),this._point=this._map.mouseEventToContainerPoint(t);var e=new I(this._point,this._startPoint),i=e.getSize();_e(this._box,e.min),this._box.style.width=i.x+"px",this._box.style.height=i.y+"px"},_finish:function(){this._moved&&(oe(this._box),ce(this._container,"leaflet-crosshair")),Gt(),be(),Te(document,{contextmenu:Ne,mousemove:this._onMouseMove,mouseup:this._onMouseUp,keydown:this._onKeyDown},this)},_onMouseUp:function(t){if((1===t.which||1===t.button)&&(this._finish(),this._moved)){this._clearDeferredResetState(),this._resetStateTimeout=setTimeout(n(this._resetState,this),0);var e=new O(this._map.containerPointToLatLng(this._startPoint),this._map.containerPointToLatLng(this._point));this._map.fitBounds(e).fire("boxzoomend",{boxZoomBounds:e})}},_onKeyDown:function(t){27===t.keyCode&&(this._finish(),this._clearDeferredResetState(),this._resetState())}});We.addInitHook("addHandler","boxZoom",_n),We.mergeOptions({doubleClickZoom:!0});var gn=Xe.extend({addHooks:function(){this._map.on("dblclick",this._onDoubleClick,this)},removeHooks:function(){this._map.off("dblclick",this._onDoubleClick,this)},_onDoubleClick:function(t){var e=this._map,i=e.getZoom(),n=e.options.zoomDelta,o=t.originalEvent.shiftKey?i-n:i+n;"center"===e.options.doubleClickZoom?e.setZoom(o):e.setZoomAround(t.containerPoint,o)}});We.addInitHook("addHandler","doubleClickZoom",gn),We.mergeOptions({dragging:!0,inertia:!0,inertiaDeceleration:3400,inertiaMaxSpeed:1/0,easeLinearity:.2,worldCopyJump:!1,maxBoundsViscosity:0});var vn=Xe.extend({addHooks:function(){if(!this._draggable){var t=this._map;this._draggable=new ei(t._mapPane,t._container),this._draggable.on({dragstart:this._onDragStart,drag:this._onDrag,dragend:this._onDragEnd},this),this._draggable.on("predrag",this._onPreDragLimit,this),t.options.worldCopyJump&&(this._draggable.on("predrag",this._onPreDragWrap,this),t.on("zoomend",this._onZoomEnd,this),t.whenReady(this._onZoomEnd,this))}he(this._map._container,"leaflet-grab leaflet-touch-drag"),this._draggable.enable(),this._positions=[],this._times=[]},removeHooks:function(){ce(this._map._container,"leaflet-grab"),ce(this._map._container,"leaflet-touch-drag"),this._draggable.disable()},moved:function(){return this._draggable&&this._draggable._moved},moving:function(){return this._draggable&&this._draggable._moving},_onDragStart:function(){var t=this._map;if(t._stop(),this._map.options.maxBounds&&this._map.options.maxBoundsViscosity){var e=N(this._map.options.maxBounds);this._offsetLimit=B(this._map.latLngToContainerPoint(e.getNorthWest()).multiplyBy(-1),this._map.latLngToContainerPoint(e.getSouthEast()).multiplyBy(-1).add(this._map.getSize())),this._viscosity=Math.min(1,Math.max(0,this._map.options.maxBoundsViscosity))}else this._offsetLimit=null;t.fire("movestart").fire("dragstart"),t.options.inertia&&(this._positions=[],this._times=[])},_onDrag:function(t){if(this._map.options.inertia){var e=this._lastTime=+new Date,i=this._lastPos=this._draggable._absPos||this._draggable._newPos;this._positions.push(i),this._times.push(e),this._prunePositions(e)}this._map.fire("move",t).fire("drag",t)},_prunePositions:function(t){for(;this._positions.length>1&&t-this._times[0]>50;)this._positions.shift(),this._times.shift()},_onZoomEnd:function(){var t=this._map.getSize().divideBy(2),e=this._map.latLngToLayerPoint([0,0]);this._initialWorldOffset=e.subtract(t).x,this._worldWidth=this._map.getPixelWorldBounds().getSize().x},_viscousLimit:function(t,e){return t-(t-e)*this._viscosity},_onPreDragLimit:function(){if(this._viscosity&&this._offsetLimit){var t=this._draggable._newPos.subtract(this._draggable._startPos),e=this._offsetLimit;t.x<e.min.x&&(t.x=this._viscousLimit(t.x,e.min.x)),t.y<e.min.y&&(t.y=this._viscousLimit(t.y,e.min.y)),t.x>e.max.x&&(t.x=this._viscousLimit(t.x,e.max.x)),t.y>e.max.y&&(t.y=this._viscousLimit(t.y,e.max.y)),this._draggable._newPos=this._draggable._startPos.add(t)}},_onPreDragWrap:function(){var t=this._worldWidth,e=Math.round(t/2),i=this._initialWorldOffset,n=this._draggable._newPos.x,o=(n-e+i)%t+e-i,s=(n+e+i)%t-e-i,r=Math.abs(o+i)<Math.abs(s+i)?o:s;this._draggable._absPos=this._draggable._newPos.clone(),this._draggable._newPos.x=r},_onDragEnd:function(t){var e=this._map,i=e.options,n=!i.inertia||t.noInertia||this._times.length<2;if(e.fire("dragend",t),n)e.fire("moveend");else{this._prunePositions(+new Date);var o=this._lastPos.subtract(this._positions[0]),s=i.easeLinearity,r=o.multiplyBy(s/((this._lastTime-this._times[0])/1e3)),a=r.distanceTo([0,0]),l=Math.min(i.inertiaMaxSpeed,a),h=r.multiplyBy(l/a),c=l/(i.inertiaDeceleration*s),d=h.multiplyBy(-c/2).round();d.x||d.y?(d=e._limitOffset(d,e.options.maxBounds),C(function(){e.panBy(d,{duration:c,easeLinearity:s,noMoveStart:!0,animate:!0})})):e.fire("moveend")}}});We.addInitHook("addHandler","dragging",vn),We.mergeOptions({keyboard:!0,keyboardPanDelta:80});var yn=Xe.extend({keyCodes:{left:[37],right:[39],down:[40],up:[38],zoomIn:[187,107,61,171],zoomOut:[189,109,54,173]},initialize:function(t){this._map=t,this._setPanDelta(t.options.keyboardPanDelta),this._setZoomDelta(t.options.zoomDelta)},addHooks:function(){var t=this._map._container;t.tabIndex<=0&&(t.tabIndex="0"),Le(t,{focus:this._onFocus,blur:this._onBlur,mousedown:this._onMouseDown},this),this._map.on({focus:this._addHooks,blur:this._removeHooks},this)},removeHooks:function(){this._removeHooks(),Te(this._map._container,{focus:this._onFocus,blur:this._onBlur,mousedown:this._onMouseDown},this),this._map.off({focus:this._addHooks,blur:this._removeHooks},this)},_onMouseDown:function(){if(!this._focused){var t=document.body,e=document.documentElement,i=t.scrollTop||e.scrollTop,n=t.scrollLeft||e.scrollLeft;this._map._container.focus(),window.scrollTo(n,i)}},_onFocus:function(){this._focused=!0,this._map.fire("focus")},_onBlur:function(){this._focused=!1,this._map.fire("blur")},_setPanDelta:function(t){var e,i,n=this._panKeys={},o=this.keyCodes;for(e=0,i=o.left.length;e<i;e++)n[o.left[e]]=[-1*t,0];for(e=0,i=o.right.length;e<i;e++)n[o.right[e]]=[t,0];for(e=0,i=o.down.length;e<i;e++)n[o.down[e]]=[0,t];for(e=0,i=o.up.length;e<i;e++)n[o.up[e]]=[0,-1*t]},_setZoomDelta:function(t){var e,i,n=this._zoomKeys={},o=this.keyCodes;for(e=0,i=o.zoomIn.length;e<i;e++)n[o.zoomIn[e]]=t;for(e=0,i=o.zoomOut.length;e<i;e++)n[o.zoomOut[e]]=-t},_addHooks:function(){Le(document,"keydown",this._onKeyDown,this)},_removeHooks:function(){Te(document,"keydown",this._onKeyDown,this)},_onKeyDown:function(t){if(!(t.altKey||t.ctrlKey||t.metaKey)){var e,i=t.keyCode,n=this._map;if(i in this._panKeys){if(!n._panAnim||!n._panAnim._inProgress)if(e=this._panKeys[i],t.shiftKey&&(e=$(e).multiplyBy(3)),n.options.maxBounds&&(e=n._limitOffset($(e),n.options.maxBounds)),n.options.worldCopyJump){var o=n.wrapLatLng(n.unproject(n.project(n.getCenter()).add(e)));n.panTo(o)}else n.panBy(e)}else if(i in this._zoomKeys)n.setZoom(n.getZoom()+(t.shiftKey?3:1)*this._zoomKeys[i]);else{if(27!==i||!n._popup||!n._popup.options.closeOnEscapeKey)return;n.closePopup()}Ne(t)}}});We.addInitHook("addHandler","keyboard",yn),We.mergeOptions({scrollWheelZoom:!0,wheelDebounceTime:40,wheelPxPerZoomLevel:60});var bn=Xe.extend({addHooks:function(){Le(this._map._container,"wheel",this._onWheelScroll,this),this._delta=0},removeHooks:function(){Te(this._map._container,"wheel",this._onWheelScroll,this)},_onWheelScroll:function(t){var e=He(t),i=this._map.options.wheelDebounceTime;this._delta+=e,this._lastMousePos=this._map.mouseEventToContainerPoint(t),this._startTime||(this._startTime=+new Date);var o=Math.max(i-(+new Date-this._startTime),0);clearTimeout(this._timer),this._timer=setTimeout(n(this._performZoom,this),o),Ne(t)},_performZoom:function(){var t=this._map,e=t.getZoom(),i=this._map.options.zoomSnap||0;t._stop();var n=4*Math.log(2/(1+Math.exp(-Math.abs(this._delta/(4*this._map.options.wheelPxPerZoomLevel)))))/Math.LN2,o=i?Math.ceil(n/i)*i:n,s=t._limitZoom(e+(this._delta>0?o:-o))-e;this._delta=0,this._startTime=null,s&&("center"===t.options.scrollWheelZoom?t.setZoom(e+s):t.setZoomAround(this._lastMousePos,e+s))}});We.addInitHook("addHandler","scrollWheelZoom",bn);We.mergeOptions({tapHold:$t.touchNative&&$t.safari&&$t.mobile,tapTolerance:15});var xn=Xe.extend({addHooks:function(){Le(this._map._container,"touchstart",this._onDown,this)},removeHooks:function(){Te(this._map._container,"touchstart",this._onDown,this)},_onDown:function(t){if(clearTimeout(this._holdTimeout),1===t.touches.length){var e=t.touches[0];this._startPos=this._newPos=new E(e.clientX,e.clientY),this._holdTimeout=setTimeout(n(function(){this._cancel(),this._isTapValid()&&(Le(document,"touchend",Oe),Le(document,"touchend touchcancel",this._cancelClickPrevent),this._simulateEvent("contextmenu",e))},this),600),Le(document,"touchend touchcancel contextmenu",this._cancel,this),Le(document,"touchmove",this._onMove,this)}},_cancelClickPrevent:function t(){Te(document,"touchend",Oe),Te(document,"touchend touchcancel",t)},_cancel:function(){clearTimeout(this._holdTimeout),Te(document,"touchend touchcancel contextmenu",this._cancel,this),Te(document,"touchmove",this._onMove,this)},_onMove:function(t){var e=t.touches[0];this._newPos=new E(e.clientX,e.clientY)},_isTapValid:function(){return this._newPos.distanceTo(this._startPos)<=this._map.options.tapTolerance},_simulateEvent:function(t,e){var i=new MouseEvent(t,{bubbles:!0,cancelable:!0,view:window,screenX:e.screenX,screenY:e.screenY,clientX:e.clientX,clientY:e.clientY});i._simulated=!0,e.target.dispatchEvent(i)}});We.addInitHook("addHandler","tapHold",xn),We.mergeOptions({touchZoom:$t.touch,bounceAtZoomLimits:!0});var wn=Xe.extend({addHooks:function(){he(this._map._container,"leaflet-touch-zoom"),Le(this._map._container,"touchstart",this._onTouchStart,this)},removeHooks:function(){ce(this._map._container,"leaflet-touch-zoom"),Te(this._map._container,"touchstart",this._onTouchStart,this)},_onTouchStart:function(t){var e=this._map;if(t.touches&&2===t.touches.length&&!e._animatingZoom&&!this._zooming){var i=e.mouseEventToContainerPoint(t.touches[0]),n=e.mouseEventToContainerPoint(t.touches[1]);this._centerPoint=e.getSize()._divideBy(2),this._startLatLng=e.containerPointToLatLng(this._centerPoint),"center"!==e.options.touchZoom&&(this._pinchStartLatLng=e.containerPointToLatLng(i.add(n)._divideBy(2))),this._startDist=i.distanceTo(n),this._startZoom=e.getZoom(),this._moved=!1,this._zooming=!0,e._stop(),Le(document,"touchmove",this._onTouchMove,this),Le(document,"touchend touchcancel",this._onTouchEnd,this),Oe(t)}},_onTouchMove:function(t){if(t.touches&&2===t.touches.length&&this._zooming){var e=this._map,i=e.mouseEventToContainerPoint(t.touches[0]),o=e.mouseEventToContainerPoint(t.touches[1]),s=i.distanceTo(o)/this._startDist;if(this._zoom=e.getScaleZoom(s,this._startZoom),!e.options.bounceAtZoomLimits&&(this._zoom<e.getMinZoom()&&s<1||this._zoom>e.getMaxZoom()&&s>1)&&(this._zoom=e._limitZoom(this._zoom)),"center"===e.options.touchZoom){if(this._center=this._startLatLng,1===s)return}else{var r=i._add(o)._divideBy(2)._subtract(this._centerPoint);if(1===s&&0===r.x&&0===r.y)return;this._center=e.unproject(e.project(this._pinchStartLatLng,this._zoom).subtract(r),this._zoom)}this._moved||(e._moveStart(!0,!1),this._moved=!0),M(this._animRequest);var a=n(e._move,e,this._center,this._zoom,{pinch:!0,round:!1},void 0);this._animRequest=C(a,this,!0),Oe(t)}},_onTouchEnd:function(){this._moved&&this._zooming?(this._zooming=!1,M(this._animRequest),Te(document,"touchmove",this._onTouchMove,this),Te(document,"touchend touchcancel",this._onTouchEnd,this),this._map.options.zoomAnimation?this._map._animateZoom(this._center,this._map._limitZoom(this._zoom),!0,this._map.options.zoomSnap):this._map._resetView(this._center,this._map._limitZoom(this._zoom))):this._zooming=!1}});We.addInitHook("addHandler","touchZoom",wn),We.BoxZoom=_n,We.DoubleClickZoom=gn,We.Drag=vn,We.Keyboard=yn,We.ScrollWheelZoom=bn,We.TapHold=xn,We.TouchZoom=wn;var kn=Object.freeze({__proto__:null,Bounds:I,Browser:$t,CRS:D,Canvas:ln,Circle:Ii,CircleMarker:$i,Class:T,Control:qe,DivIcon:en,DivOverlay:Xi,DomEvent:je,DomUtil:Me,Draggable:ei,Evented:P,FeatureGroup:Si,GeoJSON:Ni,GridLayer:nn,Handler:Xe,Icon:Ti,ImageOverlay:Ki,LatLng:Z,LatLngBounds:O,Layer:Mi,LayerGroup:Li,LineUtil:vi,Map:We,Marker:Ei,Mixin:Qe,Path:zi,Point:E,PolyUtil:ri,Polygon:Oi,Polyline:Bi,Popup:Qi,PosAnimation:Ue,Projection:xi,Rectangle:fn,Renderer:an,SVG:un,SVGOverlay:Yi,TileLayer:on,Tooltip:tn,Transformation:U,Util:S,VideoOverlay:Ji,bind:n,bounds:B,canvas:hn,circle:function(t,e,i){return new Ii(t,e,i)},circleMarker:function(t,e){return new $i(t,e)},control:Ve,divIcon:function(t){return new en(t)},extend:e,featureGroup:function(t,e){return new Si(t,e)},geoJSON:Vi,geoJson:Gi,gridLayer:function(t){return new nn(t)},icon:function(t){return new Ti(t)},imageOverlay:function(t,e,i){return new Ki(t,e,i)},latLng:R,latLngBounds:N,layerGroup:function(t,e){return new Li(t,e)},map:function(t,e){return new We(t,e)},marker:function(t,e){return new Ei(t,e)},point:$,polygon:function(t,e){return new Oi(t,e)},polyline:function(t,e){return new Bi(t,e)},popup:function(t,e){return new Qi(t,e)},rectangle:function(t,e){return new fn(t,e)},setOptions:p,stamp:s,svg:mn,svgOverlay:function(t,e,i){return new Yi(t,e,i)},tileLayer:sn,tooltip:function(t,e){return new tn(t,e)},transformation:W,version:"1.9.4",videoOverlay:function(t,e,i){return new Ji(t,e,i)}});const Cn=globalThis,Mn=kn;function Ln(){"L"in Cn||(Cn.L={...Mn,noConflict(){return Cn.L=void 0,this}})}let Sn;function Tn(){return Sn??Cn.L}Ln();const An=globalThis,Pn=An.ShadowRoot&&(void 0===An.ShadyCSS||An.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,En=Symbol(),zn=new WeakMap;let $n=class{constructor(t,e,i){if(this._$cssResult$=!0,i!==En)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=t,this.t=e}get styleSheet(){let t=this.o;const e=this.t;if(Pn&&void 0===t){const i=void 0!==e&&1===e.length;i&&(t=zn.get(e)),void 0===t&&((this.o=t=new CSSStyleSheet).replaceSync(this.cssText),i&&zn.set(e,t))}return t}toString(){return this.cssText}};const In=(t,...e)=>{const i=1===t.length?t[0]:e.reduce((e,i,n)=>e+(t=>{if(!0===t._$cssResult$)return t.cssText;if("number"==typeof t)return t;throw Error("Value passed to 'css' function must be a 'css' function result: "+t+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(i)+t[n+1],t[0]);return new $n(i,t,En)},Bn=Pn?t=>t:t=>t instanceof CSSStyleSheet?(t=>{let e="";for(const i of t.cssRules)e+=i.cssText;return(t=>new $n("string"==typeof t?t:t+"",void 0,En))(e)})(t):t,{is:On,defineProperty:Nn,getOwnPropertyDescriptor:Zn,getOwnPropertyNames:Rn,getOwnPropertySymbols:Dn,getPrototypeOf:Hn}=Object,Fn=globalThis,jn=Fn.trustedTypes,Un=jn?jn.emptyScript:"",Wn=Fn.reactiveElementPolyfillSupport,qn=(t,e)=>t,Vn={toAttribute(t,e){switch(e){case Boolean:t=t?Un:null;break;case Object:case Array:t=null==t?t:JSON.stringify(t)}return t},fromAttribute(t,e){let i=t;switch(e){case Boolean:i=null!==t;break;case Number:i=null===t?null:Number(t);break;case Object:case Array:try{i=JSON.parse(t)}catch(t){i=null}}return i}},Gn=(t,e)=>!On(t,e),Kn={attribute:!0,type:String,converter:Vn,reflect:!1,useDefault:!1,hasChanged:Gn};Symbol.metadata??=Symbol("metadata"),Fn.litPropertyMetadata??=new WeakMap;let Jn=class extends HTMLElement{static addInitializer(t){this._$Ei(),(this.l??=[]).push(t)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(t,e=Kn){if(e.state&&(e.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(t)&&((e=Object.create(e)).wrapped=!0),this.elementProperties.set(t,e),!e.noAccessor){const i=Symbol(),n=this.getPropertyDescriptor(t,i,e);void 0!==n&&Nn(this.prototype,t,n)}}static getPropertyDescriptor(t,e,i){const{get:n,set:o}=Zn(this.prototype,t)??{get(){return this[e]},set(t){this[e]=t}};return{get:n,set(e){const s=n?.call(this);o?.call(this,e),this.requestUpdate(t,s,i)},configurable:!0,enumerable:!0}}static getPropertyOptions(t){return this.elementProperties.get(t)??Kn}static _$Ei(){if(this.hasOwnProperty(qn("elementProperties")))return;const t=Hn(this);t.finalize(),void 0!==t.l&&(this.l=[...t.l]),this.elementProperties=new Map(t.elementProperties)}static finalize(){if(this.hasOwnProperty(qn("finalized")))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(qn("properties"))){const t=this.properties,e=[...Rn(t),...Dn(t)];for(const i of e)this.createProperty(i,t[i])}const t=this[Symbol.metadata];if(null!==t){const e=litPropertyMetadata.get(t);if(void 0!==e)for(const[t,i]of e)this.elementProperties.set(t,i)}this._$Eh=new Map;for(const[t,e]of this.elementProperties){const i=this._$Eu(t,e);void 0!==i&&this._$Eh.set(i,t)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(t){const e=[];if(Array.isArray(t)){const i=new Set(t.flat(1/0).reverse());for(const t of i)e.unshift(Bn(t))}else void 0!==t&&e.push(Bn(t));return e}static _$Eu(t,e){const i=e.attribute;return!1===i?void 0:"string"==typeof i?i:"string"==typeof t?t.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(t=>this.enableUpdating=t),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(t=>t(this))}addController(t){(this._$EO??=new Set).add(t),void 0!==this.renderRoot&&this.isConnected&&t.hostConnected?.()}removeController(t){this._$EO?.delete(t)}_$E_(){const t=new Map,e=this.constructor.elementProperties;for(const i of e.keys())this.hasOwnProperty(i)&&(t.set(i,this[i]),delete this[i]);t.size>0&&(this._$Ep=t)}createRenderRoot(){const t=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return((t,e)=>{if(Pn)t.adoptedStyleSheets=e.map(t=>t instanceof CSSStyleSheet?t:t.styleSheet);else for(const i of e){const e=document.createElement("style"),n=An.litNonce;void 0!==n&&e.setAttribute("nonce",n),e.textContent=i.cssText,t.appendChild(e)}})(t,this.constructor.elementStyles),t}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(t=>t.hostConnected?.())}enableUpdating(t){}disconnectedCallback(){this._$EO?.forEach(t=>t.hostDisconnected?.())}attributeChangedCallback(t,e,i){this._$AK(t,i)}_$ET(t,e){const i=this.constructor.elementProperties.get(t),n=this.constructor._$Eu(t,i);if(void 0!==n&&!0===i.reflect){const o=(void 0!==i.converter?.toAttribute?i.converter:Vn).toAttribute(e,i.type);this._$Em=t,null==o?this.removeAttribute(n):this.setAttribute(n,o),this._$Em=null}}_$AK(t,e){const i=this.constructor,n=i._$Eh.get(t);if(void 0!==n&&this._$Em!==n){const t=i.getPropertyOptions(n),o="function"==typeof t.converter?{fromAttribute:t.converter}:void 0!==t.converter?.fromAttribute?t.converter:Vn;this._$Em=n;const s=o.fromAttribute(e,t.type);this[n]=s??this._$Ej?.get(n)??s,this._$Em=null}}requestUpdate(t,e,i,n=!1,o){if(void 0!==t){const s=this.constructor;if(!1===n&&(o=this[t]),i??=s.getPropertyOptions(t),!((i.hasChanged??Gn)(o,e)||i.useDefault&&i.reflect&&o===this._$Ej?.get(t)&&!this.hasAttribute(s._$Eu(t,i))))return;this.C(t,e,i)}!1===this.isUpdatePending&&(this._$ES=this._$EP())}C(t,e,{useDefault:i,reflect:n,wrapped:o},s){i&&!(this._$Ej??=new Map).has(t)&&(this._$Ej.set(t,s??e??this[t]),!0!==o||void 0!==s)||(this._$AL.has(t)||(this.hasUpdated||i||(e=void 0),this._$AL.set(t,e)),!0===n&&this._$Em!==t&&(this._$Eq??=new Set).add(t))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(t){Promise.reject(t)}const t=this.scheduleUpdate();return null!=t&&await t,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(const[t,e]of this._$Ep)this[t]=e;this._$Ep=void 0}const t=this.constructor.elementProperties;if(t.size>0)for(const[e,i]of t){const{wrapped:t}=i,n=this[e];!0!==t||this._$AL.has(e)||void 0===n||this.C(e,void 0,i,n)}}let t=!1;const e=this._$AL;try{t=this.shouldUpdate(e),t?(this.willUpdate(e),this._$EO?.forEach(t=>t.hostUpdate?.()),this.update(e)):this._$EM()}catch(e){throw t=!1,this._$EM(),e}t&&this._$AE(e)}willUpdate(t){}_$AE(t){this._$EO?.forEach(t=>t.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(t)),this.updated(t)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(t){return!0}update(t){this._$Eq&&=this._$Eq.forEach(t=>this._$ET(t,this[t])),this._$EM()}updated(t){}firstUpdated(t){}};Jn.elementStyles=[],Jn.shadowRootOptions={mode:"open"},Jn[qn("elementProperties")]=new Map,Jn[qn("finalized")]=new Map,Wn?.({ReactiveElement:Jn}),(Fn.reactiveElementVersions??=[]).push("2.1.2");const Yn=globalThis,Xn=t=>t,Qn=Yn.trustedTypes,to=Qn?Qn.createPolicy("lit-html",{createHTML:t=>t}):void 0,eo="$lit$",io=`lit$${Math.random().toFixed(9).slice(2)}$`,no="?"+io,oo=`<${no}>`,so=document,ro=()=>so.createComment(""),ao=t=>null===t||"object"!=typeof t&&"function"!=typeof t,lo=Array.isArray,ho="[ \t\n\f\r]",co=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,po=/-->/g,uo=/>/g,mo=RegExp(`>|${ho}(?:([^\\s"'>=/]+)(${ho}*=${ho}*(?:[^ \t\n\f\r"'\`<>=]|("|')|))|$)`,"g"),fo=/'/g,_o=/"/g,go=/^(?:script|style|textarea|title)$/i,vo=(t=>(e,...i)=>({_$litType$:t,strings:e,values:i}))(1),yo=Symbol.for("lit-noChange"),bo=Symbol.for("lit-nothing"),xo=new WeakMap,wo=so.createTreeWalker(so,129);function ko(t,e){if(!lo(t)||!t.hasOwnProperty("raw"))throw Error("invalid template strings array");return void 0!==to?to.createHTML(e):e}class Co{constructor({strings:t,_$litType$:e},i){let n;this.parts=[];let o=0,s=0;const r=t.length-1,a=this.parts,[l,h]=((t,e)=>{const i=t.length-1,n=[];let o,s=2===e?"<svg>":3===e?"<math>":"",r=co;for(let e=0;e<i;e++){const i=t[e];let a,l,h=-1,c=0;for(;c<i.length&&(r.lastIndex=c,l=r.exec(i),null!==l);)c=r.lastIndex,r===co?"!--"===l[1]?r=po:void 0!==l[1]?r=uo:void 0!==l[2]?(go.test(l[2])&&(o=RegExp("</"+l[2],"g")),r=mo):void 0!==l[3]&&(r=mo):r===mo?">"===l[0]?(r=o??co,h=-1):void 0===l[1]?h=-2:(h=r.lastIndex-l[2].length,a=l[1],r=void 0===l[3]?mo:'"'===l[3]?_o:fo):r===_o||r===fo?r=mo:r===po||r===uo?r=co:(r=mo,o=void 0);const d=r===mo&&t[e+1].startsWith("/>")?" ":"";s+=r===co?i+oo:h>=0?(n.push(a),i.slice(0,h)+eo+i.slice(h)+io+d):i+io+(-2===h?e:d)}return[ko(t,s+(t[i]||"<?>")+(2===e?"</svg>":3===e?"</math>":"")),n]})(t,e);if(this.el=Co.createElement(l,i),wo.currentNode=this.el.content,2===e||3===e){const t=this.el.content.firstChild;t.replaceWith(...t.childNodes)}for(;null!==(n=wo.nextNode())&&a.length<r;){if(1===n.nodeType){if(n.hasAttributes())for(const t of n.getAttributeNames())if(t.endsWith(eo)){const e=h[s++],i=n.getAttribute(t).split(io),r=/([.?@])?(.*)/.exec(e);a.push({type:1,index:o,name:r[2],strings:i,ctor:"."===r[1]?Ao:"?"===r[1]?Po:"@"===r[1]?Eo:To}),n.removeAttribute(t)}else t.startsWith(io)&&(a.push({type:6,index:o}),n.removeAttribute(t));if(go.test(n.tagName)){const t=n.textContent.split(io),e=t.length-1;if(e>0){n.textContent=Qn?Qn.emptyScript:"";for(let i=0;i<e;i++)n.append(t[i],ro()),wo.nextNode(),a.push({type:2,index:++o});n.append(t[e],ro())}}}else if(8===n.nodeType)if(n.data===no)a.push({type:2,index:o});else{let t=-1;for(;-1!==(t=n.data.indexOf(io,t+1));)a.push({type:7,index:o}),t+=io.length-1}o++}}static createElement(t,e){const i=so.createElement("template");return i.innerHTML=t,i}}function Mo(t,e,i=t,n){if(e===yo)return e;let o=void 0!==n?i._$Co?.[n]:i._$Cl;const s=ao(e)?void 0:e._$litDirective$;return o?.constructor!==s&&(o?._$AO?.(!1),void 0===s?o=void 0:(o=new s(t),o._$AT(t,i,n)),void 0!==n?(i._$Co??=[])[n]=o:i._$Cl=o),void 0!==o&&(e=Mo(t,o._$AS(t,e.values),o,n)),e}class Lo{constructor(t,e){this._$AV=[],this._$AN=void 0,this._$AD=t,this._$AM=e}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(t){const{el:{content:e},parts:i}=this._$AD,n=(t?.creationScope??so).importNode(e,!0);wo.currentNode=n;let o=wo.nextNode(),s=0,r=0,a=i[0];for(;void 0!==a;){if(s===a.index){let e;2===a.type?e=new So(o,o.nextSibling,this,t):1===a.type?e=new a.ctor(o,a.name,a.strings,this,t):6===a.type&&(e=new zo(o,this,t)),this._$AV.push(e),a=i[++r]}s!==a?.index&&(o=wo.nextNode(),s++)}return wo.currentNode=so,n}p(t){let e=0;for(const i of this._$AV)void 0!==i&&(void 0!==i.strings?(i._$AI(t,i,e),e+=i.strings.length-2):i._$AI(t[e])),e++}}class So{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(t,e,i,n){this.type=2,this._$AH=bo,this._$AN=void 0,this._$AA=t,this._$AB=e,this._$AM=i,this.options=n,this._$Cv=n?.isConnected??!0}get parentNode(){let t=this._$AA.parentNode;const e=this._$AM;return void 0!==e&&11===t?.nodeType&&(t=e.parentNode),t}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(t,e=this){t=Mo(this,t,e),ao(t)?t===bo||null==t||""===t?(this._$AH!==bo&&this._$AR(),this._$AH=bo):t!==this._$AH&&t!==yo&&this._(t):void 0!==t._$litType$?this.$(t):void 0!==t.nodeType?this.T(t):(t=>lo(t)||"function"==typeof t?.[Symbol.iterator])(t)?this.k(t):this._(t)}O(t){return this._$AA.parentNode.insertBefore(t,this._$AB)}T(t){this._$AH!==t&&(this._$AR(),this._$AH=this.O(t))}_(t){this._$AH!==bo&&ao(this._$AH)?this._$AA.nextSibling.data=t:this.T(so.createTextNode(t)),this._$AH=t}$(t){const{values:e,_$litType$:i}=t,n="number"==typeof i?this._$AC(t):(void 0===i.el&&(i.el=Co.createElement(ko(i.h,i.h[0]),this.options)),i);if(this._$AH?._$AD===n)this._$AH.p(e);else{const t=new Lo(n,this),i=t.u(this.options);t.p(e),this.T(i),this._$AH=t}}_$AC(t){let e=xo.get(t.strings);return void 0===e&&xo.set(t.strings,e=new Co(t)),e}k(t){lo(this._$AH)||(this._$AH=[],this._$AR());const e=this._$AH;let i,n=0;for(const o of t)n===e.length?e.push(i=new So(this.O(ro()),this.O(ro()),this,this.options)):i=e[n],i._$AI(o),n++;n<e.length&&(this._$AR(i&&i._$AB.nextSibling,n),e.length=n)}_$AR(t=this._$AA.nextSibling,e){for(this._$AP?.(!1,!0,e);t!==this._$AB;){const e=Xn(t).nextSibling;Xn(t).remove(),t=e}}setConnected(t){void 0===this._$AM&&(this._$Cv=t,this._$AP?.(t))}}class To{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(t,e,i,n,o){this.type=1,this._$AH=bo,this._$AN=void 0,this.element=t,this.name=e,this._$AM=n,this.options=o,i.length>2||""!==i[0]||""!==i[1]?(this._$AH=Array(i.length-1).fill(new String),this.strings=i):this._$AH=bo}_$AI(t,e=this,i,n){const o=this.strings;let s=!1;if(void 0===o)t=Mo(this,t,e,0),s=!ao(t)||t!==this._$AH&&t!==yo,s&&(this._$AH=t);else{const n=t;let r,a;for(t=o[0],r=0;r<o.length-1;r++)a=Mo(this,n[i+r],e,r),a===yo&&(a=this._$AH[r]),s||=!ao(a)||a!==this._$AH[r],a===bo?t=bo:t!==bo&&(t+=(a??"")+o[r+1]),this._$AH[r]=a}s&&!n&&this.j(t)}j(t){t===bo?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,t??"")}}class Ao extends To{constructor(){super(...arguments),this.type=3}j(t){this.element[this.name]=t===bo?void 0:t}}let Po=class extends To{constructor(){super(...arguments),this.type=4}j(t){this.element.toggleAttribute(this.name,!!t&&t!==bo)}};class Eo extends To{constructor(t,e,i,n,o){super(t,e,i,n,o),this.type=5}_$AI(t,e=this){if((t=Mo(this,t,e,0)??bo)===yo)return;const i=this._$AH,n=t===bo&&i!==bo||t.capture!==i.capture||t.once!==i.once||t.passive!==i.passive,o=t!==bo&&(i===bo||n);n&&this.element.removeEventListener(this.name,this,i),o&&this.element.addEventListener(this.name,this,t),this._$AH=t}handleEvent(t){"function"==typeof this._$AH?this._$AH.call(this.options?.host??this.element,t):this._$AH.handleEvent(t)}}class zo{constructor(t,e,i){this.element=t,this.type=6,this._$AN=void 0,this._$AM=e,this.options=i}get _$AU(){return this._$AM._$AU}_$AI(t){Mo(this,t)}}const $o={I:So},Io=Yn.litHtmlPolyfillSupport;Io?.(Co,So),(Yn.litHtmlVersions??=[]).push("3.3.2");const Bo=globalThis;let Oo=class extends Jn{constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){const t=super.createRenderRoot();return this.renderOptions.renderBefore??=t.firstChild,t}update(t){const e=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(t),this._$Do=((t,e,i)=>{const n=i?.renderBefore??e;let o=n._$litPart$;if(void 0===o){const t=i?.renderBefore??null;n._$litPart$=o=new So(e.insertBefore(ro(),t),t,void 0,i??{})}return o._$AI(t),o})(e,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return yo}};Oo._$litElement$=!0,Oo.finalized=!0,Bo.litElementHydrateSupport?.({LitElement:Oo});const No=Bo.litElementPolyfillSupport;No?.({LitElement:Oo}),(Bo.litElementVersions??=[]).push("4.2.2");const Zo=t=>(e,i)=>{void 0!==i?i.addInitializer(()=>{customElements.define(t,e)}):customElements.define(t,e)},Ro={attribute:!0,type:String,converter:Vn,reflect:!1,hasChanged:Gn},Do=(t=Ro,e,i)=>{const{kind:n,metadata:o}=i;let s=globalThis.litPropertyMetadata.get(o);if(void 0===s&&globalThis.litPropertyMetadata.set(o,s=new Map),"setter"===n&&((t=Object.create(t)).wrapped=!0),s.set(i.name,t),"accessor"===n){const{name:n}=i;return{set(i){const o=e.get.call(this);e.set.call(this,i),this.requestUpdate(n,o,t,!0,i)},init(e){return void 0!==e&&this.C(n,void 0,t,e),e}}}if("setter"===n){const{name:n}=i;return function(i){const o=this[n];e.call(this,i),this.requestUpdate(n,o,t,!0,i)}}throw Error("Unsupported decorator location: "+n)};function Ho(t){return(e,i)=>"object"==typeof i?Do(t,e,i):((t,e,i)=>{const n=e.hasOwnProperty(i);return e.constructor.createProperty(i,t),n?Object.getOwnPropertyDescriptor(e,i):void 0})(t,e,i)}function Fo(t){return Ho({...t,state:!0,attribute:!1})}const jo=In`
  .area-level-overlay {
    position: absolute;
    inset: 0;
    z-index: 625;
    pointer-events: none;
  }
  .area-level-leaders {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    overflow: hidden;
  }
  .area-level-leaders line {
    stroke: #fff;
    stroke-width: 5px;
  }
  .area-level-leaders line:nth-child(even) {
    stroke: #111;
    stroke-width: 2px;
  }
  .area-level-badge,
  .area-level-row {
    cursor: pointer;
    font: inherit;
  }
  .area-level-badge {
    position: absolute;
    width: 44px;
    height: 44px;
    border: 0;
    padding: 0;
    background: none;
    color: #111;
    transform: translate(-50%, -50%);
    display: grid;
    place-items: center;
    pointer-events: auto;
  }
  .area-level-badge svg {
    background: #fff;
    border: 2px solid #111;
    border-radius: 5px;
    padding: 3px;
    box-sizing: content-box;
  }
  .area-level-badge[aria-pressed="true"] svg,
  .area-level-badge:focus-visible svg {
    outline: 3px solid #0076be;
    outline-offset: 1px;
  }
  .area-level-recovery:empty {
    display: none;
  }
  .area-level-recovery:not(:empty) {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 4px;
    padding: 8px;
    max-height: 148px;
    overflow-y: auto;
    overscroll-behavior: contain;
  }
  .area-level-recovery strong {
    flex-basis: 100%;
  }
  .area-level-row {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    min-height: 44px;
    max-width: 100%;
    text-align: start;
    overflow-wrap: anywhere;
  }
  .area-level-row[aria-pressed="true"] {
    outline: 2px solid currentColor;
    outline-offset: -3px;
  }
  .area-level-row:focus-visible { outline: 3px solid currentColor; outline-offset: -5px; }
  .area-level-row svg {
    flex-shrink: 0;
  }
  .area-level-selected {
    stroke-width: 4px;
    stroke-opacity: 1;
    filter: drop-shadow(0 0 1px white) drop-shadow(0 0 2px black);
  }
  .area-level-muted {
    opacity: 0.28;
  }
  @media (forced-colors: active) {
    .area-level-badge,
    .area-level-badge svg {
      color: CanvasText;
    }
    .area-level-badge svg {
      background: Canvas;
      border-color: CanvasText;
    }
    .area-level-badge[aria-pressed="true"] svg,
    .area-level-badge:focus-visible svg {
      outline-color: Highlight;
    }
    .area-level-leaders line {
      stroke: Canvas;
    }
    .area-level-leaders line:nth-child(even) {
      stroke: CanvasText;
    }
    .area-level-row:focus-visible { outline-color: Highlight; }
    .area-level-selected {
      stroke: Highlight;
    }
  }
`,Uo=In`
  :host {
    display: block;
  }

  ha-card {
    height: 100%;
    overflow: hidden;
    /* Narrow rules follow the card width, not the viewport (#129). */
    container-type: inline-size;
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
    /* Browsers without relative colours, such as older Cast devices, get this
       fixed pair, which is the pair of the default themes. */
    --badge-default: #141414;
    background: var(--badge-default);
    color: #ffffff;
    font-size: 13px;
    font-weight: 600;
    white-space: nowrap;
  }

  ha-card.theme-dark .incident-badge {
    --badge-default: #e1e1e1;
    color: #1c1c1c;
  }

  /* Inverse pill (#336). The fill is the theme text colour, made opaque. It goes
     through the pill's own color: a value that is not a colour, or currentColor,
     then gives the inherited colour instead of no fill. The line and the texts are
     computed from that same color. A theme can make every background colour
     transparent, so those are not used. By WCAG luminance of the fill, clipped to
     sRGB: white up to 0.179, black up to 0.228, then #1c1c1c. That is at least
     4.5:1 on every fill. */
  @supports (color: color(from currentColor srgb-linear clamp(0, (0.5 - r) * 1000000, 1) g b / 1)) {
    .incident-badge,
    ha-card.theme-dark .incident-badge {
      --badge-luminance: (0.2126 * clamp(0, r, 1) + 0.7152 * clamp(0, g, 1) + 0.0722 * clamp(0, b, 1));
      --badge-ink: calc(clamp(0, (0.179 - var(--badge-luminance)) * 1000000, 1) +
        clamp(0, (var(--badge-luminance) - 0.228) * 1000000, 0.0116122));
      --badge-text: color(from currentColor srgb-linear var(--badge-ink) var(--badge-ink) var(--badge-ink) / 1);
      color: var(--primary-text-color, var(--badge-default));
      background: rgb(from currentColor clamp(0, r, 255) clamp(0, g, 255) clamp(0, b, 255) / 1);
    }

    /* In a color property, currentColor is the inherited colour: the pill's. */
    .incident-badge .badge-count {
      color: var(--badge-text);
    }

    /* Softer than the count, but only where the fill leaves enough contrast. */
    .incident-badge .badge-new {
      opacity: 1;
      color: color(from currentColor srgb-linear var(--badge-ink) var(--badge-ink) var(--badge-ink) /
        clamp(0.9, 0.9 + min(var(--badge-luminance) - 0.12, 0.35 - var(--badge-luminance)) * 1000000, 1));
    }
  }

  .incident-badge ha-icon {
    --mdc-icon-size: 16px;
  }

  .badge-count {
    font-weight: 700;
  }

  /* Over map tiles of any colour, a line in the text colour keeps the badge edge
     visible (#336). */
  .map-wrapper:has(.leaflet-tile-pane > .leaflet-layer) > .incident-badge {
    outline: 1px solid var(--badge-text, currentColor);
    outline-offset: -1px;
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

  /* Reserve the left control column even when local/all and empty-state
     controls grow taller than a short map (#94). */
  .map-wrapper > .badge-top-left {
    top: 8px;
    left: 120px;
    max-width: calc(100% - 128px);
  }

  .map-wrapper > .badge-top-right {
    top: 8px;
    right: 8px;
  }

  .map-wrapper > .badge-bottom-left {
    bottom: 28px;
    left: 120px;
    max-width: calc(100% - 128px);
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
    border-left: 1px solid currentColor;
  }

  .source-status {
    padding: 4px 16px;
    font-size: 0.9em;
  }

  /* #134 grouped markers */
  ha-card:has(> .group-rail) {
    position: relative;
  }

  .group-rail {
    display: flex;
    flex: none;
    flex-wrap: wrap;
    justify-content: center;
    gap: 8px;
    padding: 6px;
  }

  .group-rail:empty {
    display: none;
  }

  .group-control,
  .group-action,
  .group-row {
    box-sizing: border-box;
    min-width: 44px;
    min-height: 44px;
    padding: 4px 8px;
    font: inherit;
    line-height: 1.25;
    color: var(--primary-text-color, #111);
    background: var(--ha-card-background, var(--card-background-color, #fff));
    border: 2px solid var(--secondary-text-color, #5d6873);
    border-radius: 8px;
    cursor: pointer;
    overflow-wrap: anywhere;
    touch-action: manipulation;
  }

  .group-control {
    flex: 1 1 6.5rem;
    max-width: 16rem;
    position: relative;
    z-index: 2;
    font-size: 0.85rem;
    border-left-width: 6px;
  }

  .group-control.group-person {
    border-left-style: double;
  }

  /* Keep the grouped warning level visible beside text even when points sit apart. */
  .group-control.group-warning-control > svg {
    display: block;
    margin: 0 auto;
  }

  .group-control span,
  .group-row span {
    display: block;
  }

  .group-title {
    font-weight: 700;
  }

  .group-panel {
    flex: none;
    max-height: 60vh;
    overflow: auto;
    padding: 8px;
    overflow-wrap: anywhere;
  }

  /* Focus must stop below the Home Assistant header. */
  .group-control,
  .group-panel button,
  .group-panel h3,
  .group-panel a,
  .group-panel .map-handoff-heading,
  ha-card:has(.group-panel) button[data-incident-id] {
    scroll-margin-top: calc(var(--header-height, 0px) + var(--safe-area-inset-top, 0px));
  }

  /* The handoff's pinned Cancel footer must not cover a focused link. */
  .group-panel:has(.map-handoff-panel) {
    scroll-padding-bottom: 5rem;
  }

  .group-panel:empty {
    display: none;
  }

  .group-bar {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }

  .group-panel h3 {
    margin: 8px 0;
    font-size: 1rem;
  }

  .group-panel ul {
    list-style: none;
    margin: 0;
    padding: 0;
  }

  .group-panel li {
    margin: 0 0 6px;
  }

  .group-row {
    display: block;
    width: 100%;
    text-align: left;
    border-left-width: 8px;
  }

  .group-control:focus-visible,
  .group-action:focus-visible,
  .group-row:focus-visible,
  .group-target:focus-visible,
  .group-panel h3:focus-visible {
    outline: 3px solid var(--primary-color, #1a3fb0);
    outline-offset: 2px;
  }

  .group-connectors {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    overflow: hidden;
    pointer-events: none;
    z-index: 1;
  }

  .group-target-icon {
    background: none;
    border: 0;
  }

  .group-target {
    display: block;
    position: relative;
    width: 100%;
    height: 100%;
    margin: 0;
    padding: 0;
    border: 0;
    border-radius: 4px;
    background: transparent;
    pointer-events: none;
  }

  .group-spot {
    position: absolute;
    width: 24px;
    height: 24px;
    margin: -12px 0 0 -12px;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    pointer-events: auto;
  }

  .group-spot::after {
    content: "";
    position: absolute;
    inset: 1px;
    border: 1px solid var(--group-edge, var(--primary-text-color, #111));
    border-radius: 50%;
    background: var(--group-fill, transparent);
    box-shadow: 0 0 0 1px var(--ha-card-background, #fff);
    pointer-events: none;
  }

  /* Keep the warning disc and its glyph in the same paint layer, above
     person squares, without changing the hit spots or their DOM order. */
  .group-spot.group-warning:not(.group-glyph-suppressed) {
    z-index: 1;
  }

  .group-spot.group-warning > svg {
    position: relative;
    z-index: 1;
    width: 14px;
    height: 14px;
    color: var(--group-ink, #fff);
    pointer-events: none;
  }

  .group-spot.group-glyph-suppressed::after {
    display: none;
  }

  .group-spot.group-person::after {
    inset: 3px;
    border-radius: 2px;
    background: var(--ha-card-background, #fff);
    border: 2px solid var(--primary-text-color, #111);
    box-shadow: 0 0 0 1px var(--ha-card-background, #fff);
  }

  .map-wrapper {
    position: relative;
    width: 100%;
    height: 300px;
    /* Popups size against the map height with cqh units (#129). */
    container-type: size;
    /* Own stacking context: Leaflet's panes and controls use z-index 400-1000
       and must not compete with page-level dialogs such as the sensor detail
       modal opened from tile card sensors (see #97). */
    isolation: isolate;
  }

  .map-external-toolbar:not([hidden]),
  .map-external-controls {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 6px;
    padding: 4px 8px;
  }

  .map-external-toolbar .leaflet-control,
  .map-external-attribution .leaflet-control {
    float: none;
    margin: 0;
  }

  .map-external-toolbar :is(.leaflet-control-zoom, .fit-control) {
    display: flex;
    flex-wrap: wrap;
    max-width: 100%;
  }

  .map-external-toolbar > .incident-badge {
    margin-inline-start: auto;
  }

  .map-external-toolbar .leaflet-control-zoom a {
    display: grid;
    place-items: center;
    min-width: 44px;
    min-height: 44px;
    font-size: 20px;
    background: var(--card-background-color, white);
    color: var(--primary-text-color, #212121);
  }

  /* Above the map, not over it: the notice stays until the settings change, and
     must not cover incidents (#351). */
  .basemap-status {
    /* Home Assistant's light warning colour alone has 1.9:1 on a white card. */
    --basemap-status-accent: color-mix(in srgb, var(--warning-color, #ffa600) 50%, var(--primary-text-color, #182630));
    display: grid;
    gap: 3px;
    margin-block: 4px;
    /* With the bar, the text starts where the card title starts. */
    padding: 4px 16px 4px 12px;
    border-inline-start: 4px solid var(--basemap-status-accent);
    color: var(--primary-text-color, #182630);
    font-size: 14px;
    line-height: 1.35;
  }

  .basemap-status ha-icon {
    --mdc-icon-size: 18px;
    color: var(--basemap-status-accent);
  }

  /* Experimental provider: warning and retry are outside the map, not over
     its incidents or controls. The neutral loading chip is noninteractive. */
  .ha-tile-error {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
    padding: 4px 12px;
    border-inline-start: 4px solid var(--warning-color, #a45600);
    background: var(--card-background-color, #fff);
    color: var(--primary-text-color, #182630);
    font-size: 14px;
  }

  .ha-tile-error span { flex: 1; }
  .ha-tile-error button {
    min-height: 44px;
    color: var(--primary-text-color, #182630);
    background: var(--card-background-color, #fff);
    border: 1px solid var(--divider-color, #9aa5ab);
    border-radius: 4px;
  }
  .ha-tile-error button:focus-visible { outline: 2px solid var(--primary-color, #005a9c); outline-offset: 2px; }

  /* Incidents that marker_min_zoom hides (#357). Attached under the map: it covers
     nothing, and the map stays in place when a zoom adds or removes it. It has the
     weight of the basemap notice, in the theme's information colour. A value that is
     not a colour gives the text colour: the bar and the icon inherit it. */
  .hidden-incidents {
    --hidden-incidents-accent: color-mix(in srgb, var(--info-color, #039be5) 45%, var(--primary-text-color, #182630));
    position: relative;
    display: flex;
    flex: none;
    align-items: center;
    gap: 8px;
    min-height: 52px;
    box-sizing: border-box;
    padding: 4px 12px;
    border-inline-start: 4px solid;
    border-inline-start-color: var(--hidden-incidents-accent);
    color: var(--primary-text-color, #182630);
    font-size: 14px;
    line-height: 1.3;
  }

  /* Hue from the information colour, lightness from the text colour, moved 20% to the
     middle. So the contrast follows the text, not the theme's choice of blue: 3:1 or
     more wherever the text has 4.5:1. "none" takes the part of the other colour. */
  @supports (color: color-mix(in oklch, oklch(from red calc(l + (0.6 - l) * 0.2) none none / 1), oklch(from red none min(c, 0.12) h / 1))) {
    .hidden-incidents {
      --hidden-incidents-accent: color-mix(in oklch,
        oklch(from var(--primary-text-color, #182630) calc(l + (0.6 - l) * 0.2) none none / 1),
        oklch(from var(--info-color, #039be5) none min(c, 0.12) h / 1));
    }
  }

  .hidden-incidents ha-icon {
    flex: none;
    --mdc-icon-size: 20px;
    color: var(--hidden-incidents-accent);
  }

  .hidden-incidents span {
    flex: 1;
    min-width: 0;
  }

  .hidden-incidents strong {
    font-weight: 500;
  }

  .hidden-incidents button {
    flex: none;
    min-width: 44px;
    min-height: 44px;
    padding: 0 12px;
    border: 1px solid currentColor;
    border-radius: 6px;
    background: none;
    color: inherit;
    font: inherit;
    font-weight: 600;
    cursor: pointer;
    touch-action: manipulation;
  }

  .hidden-incidents button[aria-busy] {
    border-style: dashed;
    cursor: progress;
  }

  .hidden-incidents button:focus-visible {
    outline: 3px solid currentColor;
    outline-offset: 2px;
  }

  /* A shortcut for keyboards and screen readers. With focus it takes the place of the text. */
  .hidden-incidents .hidden-incidents-go {
    position: absolute;
    inset-inline-start: 8px;
    top: 4px;
  }

  .hidden-incidents .hidden-incidents-go:not(:focus) {
    width: 1px;
    min-width: 0;
    height: 1px;
    min-height: 0;
    padding: 0;
    border: 0;
    overflow: hidden;
    clip-path: inset(50%);
    white-space: nowrap;
  }

  .hidden-incidents:has(.hidden-incidents-go:focus) :is(span, ha-icon) {
    visibility: hidden;
  }

  /* On a tall map the strip can be far from the empty middle, or below the screen. */
  .hidden-incidents-line {
    display: none;
  }

  @container (min-height: 480px) {
    .hidden-incidents-line {
      position: absolute;
      z-index: 690;
      inset: 0;
      display: block;
      width: fit-content;
      max-width: calc(100% - 24px);
      height: fit-content;
      margin: auto;
      color: var(--primary-text-color, #182630);
      font-size: 16px;
      line-height: 1.35;
      text-align: center;
      text-wrap: balance;
      pointer-events: none;
    }

    /* Map tiles can be any colour. */
    .map-wrapper:has(.leaflet-tile-pane > .leaflet-layer) .hidden-incidents-line {
      box-sizing: border-box;
      padding: 6px 10px;
      border-radius: 6px;
      background: var(--card-background-color, #fff);
    }
  }

  /* Map focus: inside the edge, because the card clips an outer ring. The second
     line keeps it visible over tiles of any colour. */
  .map-container:focus-visible {
    outline: none;
  }

  .map-wrapper:has(> .map-container:focus-visible)::after {
    content: "";
    position: absolute;
    z-index: 1200;
    inset: 0;
    border: 3px solid currentColor;
    border-radius: 0 0 var(--ha-card-border-radius, 12px) var(--ha-card-border-radius, 12px);
    color: var(--primary-text-color, #182630);
    box-shadow: inset 0 0 0 2px var(--card-background-color, #fff);
    pointer-events: none;
  }

  .ha-tile-loading {
    position: absolute;
    z-index: 700;
    left: 8px;
    bottom: 8px;
    max-width: calc(100% - 110px);
    padding: 3px 8px;
    border: 1px solid var(--divider-color, #9aa5ab);
    border-radius: 10px;
    background: var(--card-background-color, #fff);
    color: var(--primary-text-color, #182630);
    font-size: 12px;
    pointer-events: none;
  }
  .map-wrapper:has(.ha-tile-loading) > .badge-bottom-left { bottom: 52px; }

  /* Neutral, non-live label for a deliberate "no basemap" choice (#133).
     Bottom-left, clear of the top-left controls, bottom-right attribution and popups. */
  .basemap-neutral {
    position: absolute;
    z-index: 700;
    left: 8px;
    bottom: 8px;
    max-width: calc(100% - 110px);
    box-sizing: border-box;
    padding: 3px 8px;
    border: 1px solid var(--divider-color, #9aa5ab);
    border-radius: 10px;
    background: var(--card-background-color, #fff);
    color: var(--secondary-text-color, #334b59);
    font-size: 12px;
    line-height: 1.3;
    pointer-events: none;
  }

  /* A configured bottom-left badge moves above the label rather than overlapping it. */
  .map-wrapper:has(.basemap-neutral:not(.is-visually-hidden)) > .badge-bottom-left {
    bottom: 52px;
  }

  .basemap-neutral.is-visually-hidden {
    position: absolute;
    width: 1px;
    height: 1px;
    margin: -1px;
    padding: 0;
    overflow: hidden;
    clip: rect(0, 0, 0, 0);
    clip-path: inset(50%);
    white-space: nowrap;
    border: 0;
  }

  .basemap-status span {
    color: var(--secondary-text-color, #334b59);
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

  /* Leaflet adds leaflet-container to the existing #map element. */
  .map-container.leaflet-container {
    background: var(--secondary-background-color, #e2e2e2);
    height: 100% !important;
    width: 100% !important;
    border-radius: 0 0 var(--ha-card-border-radius, 12px)
      var(--ha-card-border-radius, 12px);
  }

  ha-card.theme-dark .map-container.leaflet-container {
    background: var(--secondary-background-color, #33424c) !important;
  }

  /* Loading state */
  .loading-container {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    height: 100%;
    box-sizing: border-box;
    overflow: auto;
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
    height: 100%;
    box-sizing: border-box;
    overflow: auto;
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

  /* Warning keyboard opener (#307): a real Leaflet marker that stays invisible and
     inert for pointer users, and shows a named severity chip with a full focus
     outline only while it holds keyboard focus. No permanent icon at any zoom. */
  .leaflet-marker-icon.incident-keyboard-opener {
    display: flex;
    align-items: center;
    justify-content: center;
    background: transparent;
    border: none;
    opacity: 0;
    pointer-events: none !important;
    overflow: visible;
  }

  .leaflet-marker-icon.incident-keyboard-opener:focus,
  .leaflet-marker-icon.incident-keyboard-opener:focus-visible {
    opacity: 1;
    pointer-events: auto !important;
    outline: 3px solid var(--primary-text-color, #212121);
    outline-offset: 5px;
    border-radius: 8px;
    box-shadow: 0 0 0 8px var(--card-background-color, #fff);
    z-index: 1000000 !important;
  }

  .incident-keyboard-opener-chip {
    display: block;
    max-width: 160px;
    padding: 6px 8px;
    border: 2px solid #fff;
    border-radius: 4px;
    font: 600 12px/1.2 Roboto, system-ui, sans-serif;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.3);
  }

  /* Incident pin edge (#336), painted inside the 40px disc. It has the symbol colour:
     on the plain light and dark maps the edge or the fill is at least 3:1, and
     overlapping pins stay apart. */
  .incident-pin {
    --pin-ring: 0 0 0 1px var(--pin-symbol);
    box-shadow: inset var(--pin-ring), 0 2px 6px rgba(0, 0, 0, 0.3);
  }

  /* The level colour goes through color: a configured value that is not a colour
     must not remove the whole edge. */
  .incident-pin-picture {
    position: relative;
    color: var(--pin-fill);
    box-shadow: inset var(--pin-ring), inset 0 0 0 4px currentColor, 0 2px 6px rgba(0, 0, 0, 0.3);
  }

  /* Map tiles can be any colour: a white line around a dark ring always shows one of them. */
  .map-container:has(.leaflet-tile-pane > .leaflet-layer) .incident-pin {
    --pin-ring: 0 0 0 1px #fff, inset 0 0 0 2px #212121;
  }

  .map-container:has(.leaflet-tile-pane > .leaflet-layer) .incident-pin-picture {
    box-shadow: inset var(--pin-ring), inset 0 0 0 5px currentColor, 0 2px 6px rgba(0, 0, 0, 0.3);
  }

  /* A dark edge disappears on a plain dark map and the pin looks smaller. There it
     sits outside the disc, so the level colour fills the whole 40px (#340). */
  ha-card.theme-dark .map-container:not(:has(.leaflet-tile-pane > .leaflet-layer)) .incident-pin-dark-edge {
    box-shadow: 0 0 0 1px var(--pin-symbol), 0 2px 6px rgba(0, 0, 0, 0.3);
  }

  ha-card.theme-dark .map-container:not(:has(.leaflet-tile-pane > .leaflet-layer)) .incident-pin-picture.incident-pin-dark-edge {
    box-shadow: 0 0 0 1px var(--pin-symbol), inset 0 0 0 3px currentColor, 0 2px 6px rgba(0, 0, 0, 0.3);
  }

  .incident-pin > svg {
    flex: none;
  }

  /* Level mark on a picture pin (#340): at the top right, because within a level the
     southern pin covers the lower part of the northern one, and inside the disc, so
     it stays on its own pin. */
  .level-mark {
    position: absolute;
    top: 3px;
    right: 3px;
    display: flex;
    align-items: center;
    justify-content: center;
    width: 22px;
    height: 22px;
    border-radius: 50%;
    background: var(--pin-fill);
    color: var(--pin-symbol);
    box-shadow: inset 0 0 0 1px var(--pin-symbol);
  }

  .map-container:has(.leaflet-tile-pane > .leaflet-layer) .level-mark {
    box-shadow: inset 0 0 0 1px #212121, 0 0 0 1px #fff;
  }

  /* Legend of the warning levels (#340): its own row, with the left padding and the
     icon column of the source status row. */
  .level-legend {
    padding: 0 16px;
    font-size: 0.9em;
    color: var(--primary-text-color, #212121);
  }

  .level-legend summary {
    display: flex;
    align-items: center;
    gap: 4px;
    min-height: 44px;
    list-style: none;
    cursor: pointer;
  }

  .level-legend summary::-webkit-details-marker {
    display: none;
  }

  .level-legend summary ha-icon {
    flex: none;
    width: 24px;
    height: 24px;
  }

  .level-legend[open] summary ha-icon {
    transform: rotate(90deg);
  }

  .level-legend summary:focus-visible {
    outline: 3px solid var(--primary-text-color, #212121);
    outline-offset: -3px;
    border-radius: 4px;
  }

  .level-legend ul {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(min(100%, 15rem), 1fr));
    gap: 8px 16px;
    margin: 0;
    padding: 0 0 12px;
    list-style: none;
  }

  .level-legend li {
    display: flex;
    align-items: flex-start;
    gap: 4px;
    line-height: 1.35;
  }

  .level-legend .incident-pin {
    flex: none;
    box-shadow: inset var(--pin-ring);
  }

  .legend-name {
    display: block;
    font-weight: 600;
  }

  /* Connectors of grouped markers cross this row behind its text. */
  .level-legend summary span,
  .level-legend li {
    position: relative;
    z-index: 2;
    background: var(--ha-card-background, var(--card-background-color, #fff));
  }

  /* The open pin stays above every warning level; the focused pin is above it. */
  .leaflet-marker-icon.entity-marker[aria-expanded="true"] {
    z-index: 999999 !important;
  }

  /* Marker keyboard focus: full unclipped outline (#307), 5px clear of the pin edge (#336). */
  .leaflet-marker-icon.entity-marker:focus-visible {
    z-index: 1000000 !important;
    outline: 3px solid var(--primary-text-color, #212121);
    outline-offset: 5px;
    box-shadow: 0 0 0 8px var(--card-background-color, #fff);
    border-radius: 50%;
  }

  /* Focus scrolling keeps targets below the sticky Home Assistant header (#129). */
  .incident-popup-scroll,
  .leaflet-popup a,
  .leaflet-popup-content-wrapper,
  .leaflet-marker-icon {
    scroll-margin-top: calc(var(--header-height, 56px) + 8px);
  }

  /* The hidden marker's tooltip stays at its place, clipped or under chrome. */
  .leaflet-container:has([data-focus-selected]) .leaflet-tooltip {
    visibility: hidden;
  }

  .leaflet-container.has-keyboard-tooltip .leaflet-tooltip {
    visibility: hidden;
  }

  /* A displaced popup tip would point to a different incident. */
  .keyboard-popup-offset .leaflet-popup-tip-container {
    visibility: hidden;
  }

  .keyboard-marker-tooltip {
    display: block;
    box-sizing: border-box;
    border: 1px solid currentColor;
    border-radius: 4px;
    padding: 4px 8px;
    overflow-wrap: anywhere;
    background: var(--card-background-color, white);
    color: var(--primary-text-color, #212121);
    font: 600 13px/1.35 system-ui, sans-serif;
  }

  .leaflet-container > .keyboard-marker-tooltip {
    position: absolute;
    z-index: 850;
    pointer-events: none;
    max-width: calc(100% - 16px);
  }

  /* The keyboard selection of a hidden marker (#129). A dashed button surface,
     not a marker: it has no place on the map. */
  .leaflet-container .focus-selection {
    position: absolute;
    z-index: 900;
    box-sizing: border-box;
    margin: 0;
    min-height: 36px;
    padding: 4px 8px;
    border: 2px dashed var(--primary-text-color, #212121);
    border-radius: 6px;
    background: var(--card-background-color, #fff);
    color: var(--primary-text-color, #212121);
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.45);
    font: 600 12px/14px Roboto, system-ui, sans-serif;
    text-align: center;
    overflow-wrap: anywhere;
    cursor: pointer;
    scroll-margin-top: calc(var(--header-height, 56px) + 8px);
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
    min-width: 0;
    overflow-wrap: anywhere;
  }

  .entity-popup-title {
    overflow-wrap: anywhere;
    margin: 0 0 4px 0;
    padding-right: 28px;
    overflow-wrap: anywhere;
    font-size: 14px;
    font-weight: 600;
    color: var(--primary-text-color, #333);
  }

  .entity-popup-id {
    display: block;
    margin-bottom: 8px;
    color: var(--primary-text-color, #333);
    color: color-mix(in srgb, var(--primary-text-color, #333) 78%, var(--card-background-color, #fff));
  }

  .entity-popup-details {
    margin: 0;
    display: grid;
    grid-template-columns: minmax(min-content, 45%) minmax(0, 1fr);
    gap: 4px 8px;
  }

  .entity-popup-details dt {
    font-weight: 500;
    color: var(--primary-text-color, #333);
    color: color-mix(in srgb, var(--primary-text-color, #333) 78%, var(--card-background-color, #fff));
  }

  .entity-popup-details dd {
    margin: 0;
    color: var(--primary-text-color, #333);
  }

  /* A screen-reader-only state term remains a grid item; start its value in column two. */
  .entity-popup-details dt.sr-only + dd {
    grid-column: 2;
  }

  .entity-popup strong {
    color: var(--primary-text-color, #333);
  }

  .entity-popup small {
    color: var(--primary-text-color, #333);
    color: color-mix(in srgb, var(--primary-text-color, #333) 78%, var(--card-background-color, #fff));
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

  .fit-control-explanation {
    display: block;
    padding: 6px 12px;
    overflow-wrap: anywhere;
    font-size: 11px;
    line-height: 1.3;
    white-space: normal;
    background: var(--card-background-color, white);
    color: var(--secondary-text-color, #666);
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
    overflow-wrap: anywhere;
  }

  .zone-popup small {
    color: var(--secondary-text-color, #666);
  }

  .zone-popup em {
    color: var(--secondary-text-color, #888);
    font-style: italic;
  }

  /* View-only map handoff (#139) */
  .map-handoff-trigger {
    display: flex;
    align-items: center;
    gap: 6px;
    width: 100%;
    min-height: 44px;
    margin-top: 10px;
    padding: 0 10px;
    border: 1px solid var(--primary-text-color, #212121);
    border-radius: 6px;
    background: none;
    color: var(--primary-text-color, #212121);
    font: inherit;
    font-weight: 600;
    text-align: left;
    cursor: pointer;
  }

  .map-handoff-chevron {
    margin-left: auto;
  }

  .map-handoff-trigger:focus-visible,
  .map-handoff-link:focus-visible,
  .map-handoff-cancel:focus-visible,
  .map-handoff-heading:focus-visible {
    outline: 3px solid var(--primary-text-color, #212121);
    outline-offset: 2px;
  }

  .map-handoff-panel {
    margin-top: 8px;
    padding: 10px;
    border: 1px solid var(--divider-color, #d6d6d6);
    border-radius: 6px;
  }

  .map-handoff-heading {
    margin: 0 0 6px;
    font-size: 13px;
    color: var(--primary-text-color, #212121);
  }

  .map-handoff-caution {
    margin: 0 0 8px;
    padding: 8px;
    border-left: 4px solid var(--primary-text-color, #212121);
    background: var(--secondary-background-color, #f0f0f0);
    color: var(--primary-text-color, #212121);
    font-weight: 600;
  }

  .map-handoff-note,
  .map-handoff-reason {
    margin: 6px 0;
    color: var(--secondary-text-color, #5f5f5f);
    font-size: 12px;
  }

  .map-handoff-link {
    display: flex;
    align-items: center;
    min-height: 44px;
    margin-top: 6px;
    padding: 0 10px;
    border: 1px solid var(--primary-text-color, #212121);
    border-radius: 6px;
    color: var(--primary-text-color, #212121);
    font-weight: 600;
    text-decoration: none;
  }

  .map-handoff-link.primary {
    background: var(--primary-text-color, #212121);
    color: var(--card-background-color, #fff);
  }

  .leaflet-container a.map-handoff-link {
    color: var(--primary-text-color, #212121);
  }

  .leaflet-container a.map-handoff-link.primary {
    color: var(--card-background-color, #fff);
  }

  .map-handoff-footer {
    position: sticky;
    bottom: 0;
    z-index: 1;
    margin: 0;
    padding: 8px 0 0;
    background: var(--card-background-color, #fff);
    border-top: 1px solid var(--divider-color, #d6d6d6);
  }

  /* Lets the pinned footer stick to the popup scroll area, not to the panel. */
  .map-handoff:has(.map-handoff-panel) {
    display: contents;
  }

  /* Collapsed: a tall title scrolls, while the trigger stays pinned inside the map (#139). */
  .map-handoff:not(:has(.map-handoff-panel)) {
    position: sticky;
    bottom: 0;
    z-index: 1;
    padding-top: 1px;
    background: var(--card-background-color, #fff);
  }

  .map-handoff-cue {
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 22px;
    font-size: 12px;
    font-weight: 600;
    color: var(--primary-text-color, #212121);
    background: var(--secondary-background-color, #f0f0f0);
  }

  .map-handoff-cue[hidden] {
    display: flex;
    visibility: hidden;
  }

  /* One scroll area: focus rings and link jumps stay clear of the pinned footer. */
  .leaflet-popup-content:has(.map-handoff-panel) {
    scroll-padding-bottom: 96px;
    overscroll-behavior: contain;
  }

  .leaflet-popup-content:has(.map-handoff-panel):focus-visible {
    outline: 3px solid var(--primary-text-color, #212121);
    outline-offset: -3px;
  }

  /* No Fit all overlap while a handoff is expanded. */
  .leaflet-container:has(.map-handoff-panel) .fit-control {
    display: none;
  }

  /* Narrow maps: no Fit all beside a collapsed or expanded place popup (#139). */
  /* visibility keeps the control geometry, so popup width and clearance maths do not change. */
  .leaflet-container.fit-control-suppressed .fit-control {
    visibility: hidden;
  }

  .map-handoff-cancel {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 100%;
    min-height: 44px;
    margin-top: 6px;
    padding: 0 14px;
    border: 1px solid var(--primary-text-color, #212121);
    border-radius: 6px;
    background: none;
    color: var(--primary-text-color, #212121);
    font: inherit;
    font-weight: 600;
    cursor: pointer;
  }

  /* Fit to entities control button */
  .fit-control {
    margin-top: 10px;
    display: grid;
  }

  .fit-control-button {
    display: flex;
    align-items: center;
    justify-content: center;
    min-width: 84px;
    min-height: 44px;
    padding: 0 8px;
    border: 0;
    border-bottom: 1px solid var(--divider-color, #ccc);
    font: inherit;
    font-size: 13px;
    white-space: nowrap;
    background: var(--card-background-color, white) !important;
    color: var(--primary-text-color, #333) !important;
    text-decoration: none;
    cursor: pointer;
  }

  .fit-control-button.fit-control-compact {
    min-width: 54px;
    box-sizing: border-box;
  }

  .fit-control-status:not([hidden]) {
    display: block;
    max-width: 84px;
    padding: 4px;
    font-size: 11px;
    line-height: 1.3;
    background: var(--card-background-color, white);
    color: var(--primary-text-color, #333);
  }

  .fit-local-short { display: none; }

  /* Keep localized controls inside the map when a narrow card leaves little room. */
  @container (max-width: 420px) {
    .fit-local-full { display: none; }
    .fit-local-short { display: inline; }

    .fit-control {
      max-width: min(44cqw, 176px);
    }

    .fit-control-button {
      box-sizing: border-box;
      max-width: 100%;
      min-width: 0;
      white-space: normal;
      text-align: center;
      overflow-wrap: anywhere;
    }

    .fit-control-button.fit-control-compact {
      min-width: 44px;
      white-space: nowrap;
    }

    .fit-control-status:not([hidden]) {
      box-sizing: border-box;
      max-width: 100%;
      overflow-wrap: anywhere;
    }
  }

  .fit-control-button:disabled {
    cursor: default;
    opacity: 0.6;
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
    min-width: 0;
    overflow-wrap: anywhere;
    max-width: 300px;
  }

  .incident-popup-header {
    margin-bottom: 8px;
    padding-bottom: 6px;
    /* The Close control has its own gutter beside the scroll region (#135). */
    padding-right: 0;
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
    color: var(--primary-text-color, #333);
    color: color-mix(in srgb, var(--primary-text-color, #333) 78%, var(--card-background-color, #fff));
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

  .incident-alert-badge > svg,
  .incident-row-severity > svg {
    margin-inline-end: 4px;
    vertical-align: -2px;
  }

  .incident-popup-details {
    display: grid;
    grid-template-columns: minmax(min-content, 40%) minmax(0, 1fr);
    overflow-wrap: anywhere;
    column-gap: 8px;
    margin: 4px 0;
  }

  .incident-popup-details dd {
    min-width: 0;
    margin: 0 0 4px;
    overflow-wrap: anywhere;
  }

  .incident-popup-row {
    margin: 4px 0;
    font-size: 12px;
  }

  .incident-popup-label {
    color: var(--primary-text-color, #333);
    color: color-mix(in srgb, var(--primary-text-color, #333) 78%, var(--card-background-color, #fff));
    margin-right: 4px;
  }

  .incident-popup-advice {
    margin: 8px 0;
    padding: 8px;
    background: color-mix(in srgb, var(--primary-text-color, #212121) 8%, var(--card-background-color, #fff));
    color: var(--primary-text-color, #212121);
    border-radius: 4px;
    font-size: 12px;
    line-height: 1.4;
  }

  /* One native scrolling region (#135): default chaining at both ends, no wheel handler,
     separate gutter so the scrollbar never sits under the Close control. */
  .incident-popup-scroll {
    /* 140px holds the margins, scroll cue, tip, badge and attribution (#129). */
    max-height: 264px; /* Browsers without cqh units. */
    max-height: min(264px, max(64px, calc(100cqh - 140px)));
    margin: 0;
    margin-right: 30px;
    overflow-y: auto;
    overscroll-behavior: auto;
    scrollbar-width: auto;
  }

  .incident-popup-scroll:focus-visible {
    outline: 3px solid var(--primary-text-color, #212121);
    outline-offset: -3px;
  }

  /* The cue sits below the region in normal flow, never over text. */
  .incident-popup-cue {
    min-height: 24px;
    margin-top: 4px;
    padding: 4px 8px;
    box-sizing: border-box;
    font-size: 12px;
    font-weight: 600;
    line-height: 16px;
    color: var(--primary-text-color, #212121);
    border-top: 1px solid var(--divider-color, #e0e0e0);
  }

  .incident-popup-cue[hidden] {
    display: none;
  }

  .incident-popup-cue[data-state="end"] {
    font-weight: 400;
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
    /* Keep the content margin inside the surface, so it reaches its tip (#116). */
    display: flow-root;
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
     3.70:1. The glyph follows the popup text colour, because the popup surface is
     var(--card-background-color): a fixed #e0e0e0 was near invisible (1.3:1) when a
     dark card class sat on a light surface (#116 Gate 2). #e0e0e0 stays the
     fallback, 12.91:1 on #1c1c1c (WCAG AA 4.5:1). */
  ha-card.theme-dark .leaflet-container .incident-popup-container a.leaflet-popup-close-button {
    color: var(--primary-text-color, #e0e0e0);
  }

  ha-card.theme-dark .leaflet-container .incident-popup-container a.leaflet-popup-close-button:hover {
    color: var(--primary-text-color, #e0e0e0);
  }

  ha-card.theme-dark .leaflet-container .incident-popup-container a.leaflet-popup-close-button:focus {
    color: var(--primary-text-color, #e0e0e0);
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
    color: var(--primary-text-color, #e0e0e0);
  }

  ha-card.theme-dark .leaflet-container .leaflet-popup a.leaflet-popup-close-button:hover {
    color: var(--primary-text-color, #e0e0e0);
  }

  ha-card.theme-dark .leaflet-container .leaflet-popup a.leaflet-popup-close-button:focus {
    color: var(--primary-text-color, #e0e0e0);
  }

  /* Compact narrow incident popup (#116): less spacing, no field hidden, so a
     polygon boundary stays visible below it on a phone. */
  @container (max-width: 480px) {
    .incident-popup {
      font-size: 12px;
      line-height: 1.3;
    }

    .incident-popup-header {
      margin-bottom: 4px;
      padding-bottom: 3px;
    }

    .incident-popup .incident-alert-badge {
      margin-bottom: 2px;
    }

    .incident-popup-details {
      grid-template-columns: minmax(0, 1fr);
      column-gap: 6px;
      margin: 2px 0 0;
    }

    .incident-popup-details dd {
      margin: 0 0 1px;
    }

    .incident-popup-container .leaflet-popup-content {
      margin: 8px;
      max-height: 296px;
      overflow-y: auto;
      overscroll-behavior: contain;
    }
  }

  /* Minimum-width popup (#129): the whole warning label fits, word by word, in
     the first view. Details stay below it in the scroll region. */
  @container (max-width: 260px) {
    .incident-popup-title,
    .incident-popup-header strong {
      font-size: 12px;
    }

    .incident-popup .incident-alert-badge {
      padding: 2px 4px;
      font-size: 10px;
      letter-spacing: 0;
    }
  }

  /* Incident popups scroll only in their one inner region, not in the popup content. */
  .incident-popup-container .leaflet-popup-content:has(> .incident-popup) {
    max-height: none;
    overflow: visible;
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

  /* Change status is independent of the severity glyph and pointer hit area. */
  .incident-change-overlay {
    position: absolute;
    inset: 0;
    z-index: 625;
    overflow: hidden;
    pointer-events: none;
  }

  .incident-change-chip {
    position: absolute;
    left: 0;
    top: 0;
    width: max-content;
    white-space: nowrap;
    padding: 2px 7px;
    border: 2px solid #17191b;
    border-radius: 999px;
    box-shadow: 0 0 0 1px #fff;
    color: #17191b;
    background: #fff;
    font: 700 13px/1.2 system-ui, sans-serif;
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

  /* No transition, hover scale or fade-in either (#348). Hidden markers, the
     skip link and popups still change, at once; the pointer still shows that a
     pin can be selected. */
  @media (prefers-reduced-motion: reduce) {
    .entity-marker > div,
    .entity-marker.zoom-hidden,
    .entity-marker:not(.zoom-hidden),
    .skip-link,
    .leaflet-fade-anim .leaflet-popup {
      transition: none !important;
    }

    .entity-marker:hover > div {
      transform: none;
    }

    /* Leaflet fades tiles in with inline opacity. */
    .leaflet-tile-loaded {
      opacity: 1 !important;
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

  /* Sections and panel views (#129): the map is 300px at auto height and takes
     the spare space that HA assigns. Other content stays reachable. */
  :host([layout="grid"]),
  :host([layout="panel"]) {
    height: 100%;
  }

  :host([layout="grid"]) ha-card,
  :host([layout="panel"]) ha-card {
    display: flex;
    flex-direction: column;
    overflow: auto;
  }

  :host([layout="grid"]) ha-card > *,
  :host([layout="panel"]) ha-card > * {
    flex-shrink: 0;
  }

  :host([layout="grid"]) .map-wrapper,
  :host([layout="panel"]) .map-wrapper {
    flex: 1 1 300px;
    min-height: 200px;
  }

  /* An open legend scrolls in the card; the map keeps the height it had (#340).
     A new card width clears the held flex, and the map takes the spare space
     again, like the rule above. */
  :host([layout="grid"]) ha-card:has(> .level-legend[open]) .map-wrapper,
  :host([layout="panel"]) ha-card:has(> .level-legend[open]) .map-wrapper {
    flex: var(--map-held-flex, 1 1 300px);
  }

  /* Five assigned rows also hold the basemap notice, with up to four lines in
     French: its title runs in, the lines are closer, and the map keeps the height
     that its controls need (#351). */
  :host([layout="grid"]) .basemap-status {
    display: block;
    margin-block: 0;
    font-size: 13px;
    line-height: 1.2;
  }

  :host([layout="grid"]) ha-card:has(.basemap-status) .basemap-status {
    padding-block: 1px;
  }

  /* Not taller than its line. */
  :host([layout="grid"]) .basemap-status ha-icon {
    --mdc-icon-size: 15px;
    display: inline-flex;
    height: 15px;
    vertical-align: text-bottom;
  }

  :host([layout="grid"]) ha-card:has(.basemap-status) .source-status {
    padding-block: 2px;
  }

  :host([layout="grid"]) ha-card:has(.basemap-status) .map-wrapper {
    min-height: 176px;
  }

  /* Five assigned rows also hold the strip for hidden incidents (#357). */
  :host([layout="grid"]) ha-card:has(.hidden-incidents) .map-wrapper {
    min-height: 168px;
  }

  /* A card with more content than its height scrolls; the strip stays in view. */
  :host([layout="grid"]) .hidden-incidents,
  :host([layout="panel"]) .hidden-incidents {
    position: sticky;
    z-index: 2;
    bottom: 0;
    background: var(--ha-card-background, var(--card-background-color, #fff));
  }

  /* No room for both: the basemap notice keeps its title. The text stays for screen readers. */
  ha-card[data-compact] .basemap-status-colon {
    display: none;
  }

  ha-card[data-compact] .basemap-status > span {
    position: absolute;
    width: 1px;
    height: 1px;
    overflow: hidden;
    clip-path: inset(50%);
    white-space: nowrap;
  }

  /* Mobile-specific adjustments */
  @container (max-width: 480px) {
    .card-header {
      padding: 12px 12px 0;
      font-size: 1em;
    }

    .basemap-status,
    .hidden-incidents {
      padding: 4px 12px 4px 8px;
    }

    .incident-badge {
      padding: 3px 8px;
      font-size: 12px;
    }

    .badge-new {
      display: none; /* Hide "new" indicator on very small screens */
    }

    .incident-popup {
      min-width: 0;
      max-width: 250px;
    }

  }

  /* Tablet adjustments */
  @container (min-width: 481px) and (max-width: 768px) {
    .card-header {
      padding: 14px 14px 0;
    }

    .basemap-status,
    .hidden-incidents {
      padding: 4px 14px 4px 10px;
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
    .leaflet-control-zoom a {
      width: 44px !important;
      height: 44px !important;
      line-height: 44px !important;
      font-size: 22px !important;
    }

    .fit-control-button {
      width: auto;
      height: auto;
      min-width: 44px;
      min-height: 44px;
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
      padding-right: 0;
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
      border: 2px solid var(--badge-text, currentColor);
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
    /* Native scrolling only: mandatory snapping can trap a long row (#297).
       scroll-padding lets keyboard focus reveal the whole row and its focus ring. */
    scroll-padding: 4px;
    /* Scroll chaining stays at the browser default: wheel and touch scrolling chain to the dashboard at both ends (#297). */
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
    margin-top: 8px;
    padding: 2px 0 4px;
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

  /*
   * Row focus uses the HA primary text colour against the theme's card surface.
   * This assumes HA light and dark theme text tokens keep at least 3:1 contrast
   * against their adjacent card/row colours. The inset outline stays inside
   * the scrollport, including at the first and last visible rows.
   */
  .incident-row:focus-visible {
    outline: 2px solid var(--primary-text-color, #212121);
    outline-offset: -3px;
  }

  @media (forced-colors: active) {
    .incident-row:focus-visible {
      color: CanvasText;
      background-color: Canvas;
      outline: 2px solid CanvasText;
      outline-offset: -3px;
    }
  }

  /* Forced colours remove shadows and fills, so an incident pin needs a real border (#336). */
  @media (forced-colors: active) {
    .incident-pin {
      box-sizing: border-box;
      border: 2px solid CanvasText;
    }

    .incident-badge {
      border: 2px solid CanvasText;
    }

    .level-mark {
      box-sizing: border-box;
      border: 1px solid CanvasText;
      background: Canvas;
      color: CanvasText;
    }
  }

  /* Each row is a full-width button; text wraps inside the card. */
  .incident-row {
    display: block;
    width: 100%;
    box-sizing: border-box;
    margin: 0 0 4px 0;
    padding: 4px 8px;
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
  /* #134: after the host layout rules, which other rules depend on finding first. */
  :host([layout="grid"]) .group-panel,
  :host([layout="panel"]) .group-panel {
    flex: 0 1 auto;
    min-height: 6rem;
    max-height: 50%;
  }

`,Wo=/^geo_location\.[a-z0-9_]+$/,qo=/^(?:sensor|binary_sensor)\.[a-z0-9_]+$/;function Vo(t){const[e,i,n]=[1,3,5].map(e=>{const i=parseInt(t.slice(e,e+2),16)/255;return i<=.04045?i/12.92:((i+.055)/1.055)**2.4});return.2126*e+.7152*i+.0722*n}const Go=new Map;function Ko(t,e){const i=function(t){const e=t.replace(/^#(.)(.)(.)$/,"#$1$1$2$2$3$3");if(/^#[0-9a-f]{6}$/i.test(e))return e;if(!Go.has(t)){const e=document.createElement("canvas").getContext?.("2d");if(!e||!CSS.supports?.("color",t))return;e.fillStyle=t,Go.set(t,/^#[0-9a-f]{6}$/i.test(e.fillStyle)?e.fillStyle:void 0)}return Go.get(t)}(t);if(!i)return"#ffffff";const n=Vo(i);return 1.05/(n+.05)>=(n+.05)/(Vo(e)+.05)?"#ffffff":e}const Jo={extreme:"M20 3 35 28.5H5ZM17.6 12.5v8.8h4.8v-8.8ZM17.6 23.5v3.7h4.8v-3.7Z",severe:"M20 8 32 20 20 32 8 20ZM18.6 14v7h2.8v-7ZM18.6 23v2.8h2.8v-2.8Z",moderate:"M17.5 12.5h5l-.9 10h-3.2ZM20 24.7a2.2 2.2 0 1 0 0 4.4 2.2 2.2 0 0 0 0-4.4Z",minor:"M20 7.5a12.5 12.5 0 1 0 0 25 12.5 12.5 0 0 0 0-25ZM20 9a11 11 0 1 1 0 22 11 11 0 0 1 0-22ZM18 12v3.5h4V12ZM16 17.5v3h2v5h-2.5v3h9v-3H22v-8Z",unknown:"M11.8 15.8a8.2 7.3 0 1 1 12.4 6.3C22.4 23.3 22 23.7 22 25h-4c0-3 1-4.3 3.8-5.9A4.2 3.7 0 1 0 15.8 15.8ZM18 27.5v4h4v-4Z"},Yo={extreme:"M7 .5 13.8 12.3H.2Z",severe:"M7 1 13 7 7 13 1 7Z",moderate:"M5.75 1.5h2.5L7.9 8.2H6.1ZM7 9.7a1.35 1.35 0 1 0 0 2.7 1.35 1.35 0 0 0 0-2.7Z",minor:"M7 .5a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13ZM7 1.6a5.4 5.4 0 1 1 0 10.8 5.4 5.4 0 0 1 0-10.8ZM6 3v2h2V3ZM6 6v5h2V6Z",unknown:"M2.8 4.8a4.2 4 0 1 1 6.5 3.3C8.1 8.9 8 9.2 8 10H6c0-2 .6-2.7 2.1-3.6A2.2 2 0 1 0 4.8 4.8ZM6 11v2.2h2V11Z"};function Xo(t){return Object.prototype.hasOwnProperty.call(Jo,t)?t:"unknown"}function Qo(t,e,i="small"){const n="http://www.w3.org/2000/svg",o=document.createElementNS(n,"svg"),s="pin"===i?40:14;o.setAttribute("viewBox",`0 0 ${s} ${s}`),o.setAttribute("width",String(e)),o.setAttribute("height",String(e)),o.setAttribute("aria-hidden","true"),o.dataset.level=Xo(t);const r=document.createElementNS(n,"path");return r.setAttribute("fill","currentColor"),r.setAttribute("fill-rule","evenodd"),r.setAttribute("d",function(t,e){return("pin"===e?Jo:Yo)[Xo(t)]}(t,i)),o.appendChild(r),o}const ts="auto",es={device_tracker:"mdi:cellphone",person:"mdi:account",geo_location:"mdi:map-marker"},is={device_tracker:"#4CAF50",person:"#2196F3",geo_location:"#FF9800"},ns={extreme:"#cc0000",severe:"#ff6600",moderate:"#ffcc00",minor:"#3366cc"},os={australian:{extreme:"#cc0000",severe:"#ff6600",moderate:"#ffcc00",minor:"#3366cc"},us_nws:{extreme:"#cc0000",severe:"#ff6600",moderate:"#ffcc00",minor:"#00bfff"},eu_meteo:{extreme:"#cc0000",severe:"#ff6600",moderate:"#ffcc00",minor:"#33cc33"},high_contrast:{extreme:"#990000",severe:"#cc5500",moderate:"#ccaa00",minor:"#003399"}};function ss(t,e){const i=["extreme","severe","moderate","minor"].includes(t)?t:"minor";return e?.alert_colors?.[i]?e.alert_colors[i]:e?.alert_color_preset&&os[e.alert_color_preset]?os[e.alert_color_preset][i]:ns[i]}function rs(t,e){return["extreme","severe","moderate","minor"].includes(t)?ss(t,e):"#616161"}const as=!0,ls=2e3;function hs(t){const e=[];return!1===t.show_warning_levels&&!0===t.hide_markers_for_polygons&&e.push({id:"hide-markers-no-effect",severity:"warning",message:"'hide_markers_for_polygons' has no effect when 'show_warning_levels' is false.",suggestion:"Polygon entities will render as markers only. Remove 'hide_markers_for_polygons' or set 'show_warning_levels: true'."}),e}function cs(t){if("string"!=typeof t)return;const e=t.trim();if(!e)return;if(/[\u0000-\u001f\u007f\s"'`\\]/.test(e))return;if(e.startsWith("/")){if(e.startsWith("//")||e.includes("\\"))return;return e}let i;try{i=new URL(e)}catch{return}return"http:"===i.protocol||"https:"===i.protocol?e:void 0}function ds(t){return"number"==typeof t&&Number.isFinite(t)?t:void 0}function ps(t,e,i){const n=document.createElement(t);return e&&(n.className=e),void 0!==i&&(n.textContent=i),n}const us="data-focus-label",ms="data-focus-tooltip",fs="data-focus-selected",_s="focus-selection",gs=[260,200,160,120,96],vs=".leaflet-control",ys=new WeakMap;function bs(t){const e=t?.querySelector(".keyboard-popup-offset");e?.style.removeProperty("translate"),e?.classList.remove("keyboard-popup-offset")}const xs=(t,e)=>t.left<e.right&&t.right>e.left&&t.top<e.bottom&&t.bottom>e.top;function ws(t,e){const i=[...t.querySelectorAll(e),...t.parentElement?.querySelectorAll(".incident-badge, .basemap-neutral:not(.is-visually-hidden)")??[]],n=t.classList.contains("fit-control-suppressed");return i.filter(t=>"0"!==t.closest(".leaflet-popup")?.style.opacity).filter(t=>!(n&&t.classList.contains("fit-control"))).map(t=>t.getBoundingClientRect()).filter(t=>t.right>t.left&&t.bottom>t.top)}function ks(t,e){const i=parseFloat(getComputedStyle(t).scrollMarginTop)||0;return{left:Math.max(e.left,0),top:Math.max(e.top,i),right:Math.min(e.right,window.innerWidth),bottom:Math.min(e.bottom,window.innerHeight)}}function Cs(t,e,i,n,o){const s=n.right-n.left-16;for(const r of gs){const a=Math.min(r,s);if(a<=0)return!1;t.style.width=`${a}px`;const l=t.getBoundingClientRect().height,h=[(n.left+n.right-a)/2,n.left+8,n.right-8-a];for(let s=n.bottom-8-l;s>=n.top;s-=4)for(const n of h){const r={left:n,top:s,right:n+a,bottom:s+l};if(!o.some(t=>xs(r,t)))return t.style.left=n-i.left-e.clientLeft+"px",t.style.top=s-i.top-e.clientTop+"px",!0}}return!1}function Ms(t,{scroll:e=!1}={}){if(!t?.querySelectorAll)return;t.classList.remove("has-keyboard-tooltip"),t.querySelector(".keyboard-marker-tooltip")?.remove(),t.parentElement?.nextElementSibling?.querySelector(".keyboard-marker-tooltip")?.remove(),t.querySelectorAll(`.${_s}`).forEach(t=>t.remove()),t.querySelectorAll(`[${fs}]`).forEach(t=>t.removeAttribute(fs));const i=t.getRootNode().activeElement;if(!(i&&t.contains(i)&&i.classList.contains("leaflet-marker-icon")&&function(t){if(t.classList.contains("incident-keyboard-opener"))return!0;try{return t.matches(":focus-visible")}catch{return!0}}(i)))return;bs(t);for(const e of[t,t.parentElement])e&&(e.scrollLeft||e.scrollTop)&&(e.scrollLeft=e.scrollTop=0);const n=[...t.querySelectorAll(".leaflet-popup")].find(t=>"0"!==t.style.opacity)?.querySelector(".leaflet-popup-content-wrapper");e&&n?.scrollIntoView?.({block:"nearest",inline:"nearest"});const o=i.getBoundingClientRect();if(o.right<=o.left||o.bottom<=o.top)return;const s=t.getBoundingClientRect(),r=function(t){const e=[t,...t.querySelectorAll(".incident-keyboard-opener-chip")].map(t=>t.getBoundingClientRect()).filter(t=>t.right>t.left&&t.bottom>t.top);return{left:Math.min(...e.map(t=>t.left))-8,top:Math.min(...e.map(t=>t.top))-8,right:Math.max(...e.map(t=>t.right))+8,bottom:Math.max(...e.map(t=>t.bottom))+8}}(i),a=n?ks(i,s):s;n&&i.classList.contains("entity-marker")&&r.top>=a.top&&r.bottom<=a.bottom&&r.left>=a.left&&r.right<=a.right&&function(t,e,i,n){const o=n.closest(".leaflet-popup");if(!o||!xs(n.getBoundingClientRect(),i))return;const s=n.getBoundingClientRect(),r=ws(t,vs),a=[i,...r],l=[0,...a.flatMap(t=>[t.left-s.right-2,t.right-s.left+2])],h=[0,...a.flatMap(t=>[t.top-s.bottom-2,t.bottom-s.top+2])],c=l.flatMap(t=>h.map(e=>({x:t,y:e}))).sort((t,e)=>Math.hypot(t.x,t.y)-Math.hypot(e.x,e.y));for(const{x:t,y:n}of c){const a={left:s.left+t,top:s.top+n,right:s.right+t,bottom:s.bottom+n};if(!(a.left<e.left+2||a.top<e.top+2||a.right>e.right-2||a.bottom>e.bottom-2||xs(a,i)||r.some(t=>xs(a,t))))return o.style.translate=`${t}px ${n}px`,void o.classList.add("keyboard-popup-offset")}}(t,a,r,n);const l=ws(t,`${vs}, .leaflet-popup-content-wrapper, .leaflet-popup-tip-container`),h=t.parentElement?.nextElementSibling,c=i.getAttribute(ms);if(r.left>=a.left&&r.top>=a.top&&r.right<=a.right&&r.bottom<=a.bottom&&!l.some(t=>xs(((t,e)=>({left:t.left+e,top:t.top+e,right:t.right-e,bottom:t.bottom-e}))(r,12),t))){if(e&&!n&&i.scrollIntoView?.({block:"nearest",inline:"nearest"}),c){const e=document.createElement("span");e.className="keyboard-marker-tooltip",e.textContent=c,e.setAttribute("aria-hidden","true"),t.classList.add("has-keyboard-tooltip"),t.append(e);const i=ws(t,".entity-marker:not(.zoom-hidden)");Cs(e,t,s,a,[...l,...i,r])||(e.removeAttribute("style"),h?.classList.contains("map-focus-caption")?h.append(e):e.remove())}return}const d=i.getAttribute(us);if(!d)return;const p=function(t,e){const i=document.createElement("button");i.type="button",i.className=_s,i.tabIndex=-1,i.setAttribute("aria-hidden","true"),i.textContent=e;for(const t of["pointerdown","mousedown","touchstart","dblclick"])i.addEventListener(t,e=>{e.stopPropagation(),"mousedown"===t&&e.preventDefault()});return i.addEventListener("click",e=>{e.stopPropagation(),t.focus({preventScroll:!0}),t.dispatchEvent(new KeyboardEvent("keydown",{key:"Enter",cancelable:!0}))}),i}(i,d);t.appendChild(p);const u=[...l,r],m=[...ws(t,`${vs}, .incident-popup-header, .entity-popup-title, .leaflet-popup-close-button, .leaflet-popup a, .leaflet-popup button`),r];if(![ks(i,s),s].some(e=>[u,m].some(i=>Cs(p,t,s,e,i))))return p.remove();ys.set(i,p),i.setAttribute(fs,""),e&&!n&&p.scrollIntoView?.({block:"nearest",inline:"nearest"})}const Ls={basemap:{neutral:{en:"No basemap",fr:"Aucun fond de carte"},unavailable:{en:"Basemap unavailable",fr:"Fond de carte indisponible"},scope:{en:"This affects only the background map.",fr:"Cela ne concerne que le fond de carte."},missingKey:{en:"{provider} needs an API key. Add it in the card settings.",fr:"{provider} nécessite une clé d’API. Ajoutez-la dans la configuration de la carte."},invalidUrl:{en:"The custom provider needs a valid tile URL in the card settings.",fr:"Le fournisseur personnalisé nécessite une URL de tuiles valide, à saisir dans la configuration de la carte."},unknownProvider:{en:"The tile provider is not recognized. Choose a supported provider in the card settings.",fr:"Fournisseur non reconnu. Choisissez un fournisseur pris en charge dans la configuration de la carte."},noResponse:{en:"The selected tile provider did not respond. Check its access and the card settings.",fr:"Le fournisseur de tuiles n’a pas répondu. Vérifiez votre accès à ce fournisseur et la configuration de la carte."},keyedTilesFailed:{en:"{provider} tiles could not be loaded. Check the API key in the card settings.",fr:"Échec du chargement des tuiles {provider}. Vérifiez la clé d’API dans la configuration de la carte."},nativeUnavailable:{en:"No basemap. Home Assistant tiles are unavailable.",fr:"Aucun fond de carte. Les tuiles Home Assistant ne sont pas disponibles."},retry:{en:"Retry tiles",fr:"Réessayer"},partialTitle:{en:"Incomplete basemap",fr:"Fond de carte incomplet"},partial:{en:"Some map tiles could not load.",fr:"Certaines tuiles du fond de carte n’ont pas pu être chargées."}},fit:{localExplanation:{en:"Types excluded from local fit: {eventTypes}. This setting does not hide incidents.",fr:"Types exclus du cadrage local : {eventTypes}. Ce réglage ne masque pas les incidents."},local:{en:"Fit local",fr:"Cadrer la vue locale"},allCompact:{en:"Fit all",fr:"Cadrer toutes les entités"},allCentre:{en:"Centre all",fr:"Centrer toutes les entités"},all:{en:"Fit all entities",fr:"Cadrer toutes les entités"},noGeometry:{en:"No eligible geometry; current view preserved. Use the all control.",fr:"Aucune géométrie locale admissible ; vue actuelle conservée. Utilisez le contrôle global."},localGeometryUnavailable:{en:"No local geometry",fr:"Aucune géométrie locale"}},errors:{invalidConfiguration:{en:"Invalid configuration",fr:"Configuration invalide"},unknown:{en:"An unknown error occurred. Reload the card. If the problem persists, check the console.",fr:"Une erreur inconnue s’est produite. Rechargez la carte. Si le problème persiste, vérifiez la console."},loadFailed:{en:"Failed to load map",fr:"Échec du chargement de la carte"}},cast:{cors:{en:"Cast — CORS restrictions blocked map resources. Use the built-in map for Cast or configure the required headers.",fr:"Cast — requête réseau bloquée dans cet environnement. Utilisez la carte intégrée pour Cast ou configurez les en-têtes requis."},resourceLoad:{en:"Cast — map resources could not be loaded. Use the built-in map for Cast or check network access.",fr:"Cast — impossible de charger les ressources de la carte. Utilisez la carte intégrée pour Cast ou vérifiez l’accès réseau."},litUnavailable:{en:"Cast — card could not be initialized. Use the built-in map for Cast or check Home Assistant compatibility.",fr:"Cast — impossible d’initialiser la carte. Utilisez la carte intégrée pour Cast ou vérifiez la compatibilité Home Assistant."},networkRestricted:{en:"Cast — Network access is restricted. Use the built-in map for Cast or check network settings.",fr:"Cast — accès réseau restreint. Utilisez la carte intégrée pour Cast ou vérifiez les paramètres réseau."},unknown:{en:"Cast — an error occurred loading the map. Use the built-in map for Cast.",fr:"Cast — carte indisponible. Utilisez la carte intégrée pour Cast."},hint:{en:"For Cast devices, consider using the built-in map card.",fr:"Sur les appareils Cast, utilisez la carte intégrée."}},map:{title:{en:"Map",fr:"Carte"},skip:{en:"Skip map content",fr:"Ignorer le contenu de la carte"},loading:{en:"Loading map",fr:"Chargement de la carte…"},loadingBase:{en:"Loading base map…",fr:"Chargement du fond de carte…"},interactiveName:{en:"Interactive emergency map. Use arrow keys to pan, plus and minus to zoom.",fr:"Carte d’urgence interactive. Utilisez les flèches pour déplacer la carte, plus et moins pour zoomer."},markerCountOne:{en:"1 entity marker displayed",fr:"1 repère affiché"},markerCountZero:{en:"No entity markers displayed",fr:"Aucun repère affiché"},markerCountMany:{en:"{count} entity markers displayed",fr:"{count} repères affichés"},incidentCoverageIncomplete:{en:"Incident coverage may be incomplete.",fr:"La couverture des incidents peut être incomplète."},zoomIn:{en:"Zoom in",fr:"Zoom avant"},zoomOut:{en:"Zoom out",fr:"Zoom arrière"},popupClose:{en:"Close popup",fr:"Fermer la fenêtre contextuelle"},warningLocations:{en:"Warning locations",fr:"Emplacements des alertes"},peopleDevices:{en:"People and devices",fr:"Personnes et appareils"}}};function Ss(t,e){return e?.language?.toLowerCase().startsWith("fr")?t.fr:t.en}function Ts(t,e,i){return Ss(t,e).replace(/\{(\w+)\}/gu,(t,e)=>String(i[e]??`{${e}}`))}function As(t){return t?.language||"en"}function Ps(t){return As(t).toLowerCase().startsWith("fr")}function Es(t,e){const i={in:Ss(Ls.map.zoomIn,e),out:Ss(Ls.map.zoomOut,e)},n=t?.querySelector?.(".leaflet-control-zoom-in"),o=t?.querySelector?.(".leaflet-control-zoom-out");n&&(n.setAttribute("aria-label",i.in),n.setAttribute("title",i.in)),o&&(o.setAttribute("aria-label",i.out),o.setAttribute("title",i.out))}function zs(t,e){const i=e?.number_format,n="system"===i?void 0:"language"!==i&&i?"decimal_comma"===i?"de-DE":"space_comma"===i?"fr-FR":"en-US":As(e);return new Intl.NumberFormat(n,"none"===i?{useGrouping:!1}:{}).format(t)}function $s(t,e,i,n=!1){const o=e?.date_format,s=As(e),r={day:"numeric",month:"short",year:"numeric",hour:"numeric",minute:"2-digit",hour12:"12"===e?.time_format||"24"!==e?.time_format&&void 0,...n?{second:"2-digit"}:{},timeZone:"local"===e?.time_zone?void 0:i||"UTC",timeZoneName:"short"},a=new Intl.DateTimeFormat(s,r).formatToParts(t);if("DMY"!==o&&"MDY"!==o&&"YMD"!==o)return a.map(t=>t.value).join("");const l=a.filter(t=>"day"===t.type||"month"===t.type||"year"===t.type),h="DMY"===o?["day","month","year"]:"MDY"===o?["month","day","year"]:["year","month","day"],c=l.map(t=>t.type);if(h.every((t,e)=>c[e]===t))return a.map(t=>t.value).join("");const d=a.findIndex(t=>"day"===t.type||"month"===t.type||"year"===t.type),p=a.reduce((t,e,i)=>"day"===e.type||"month"===e.type||"year"===e.type?i:t,-1),u=new Map(l.map(t=>[t.type,t.value])),m=t=>"day"===t||"month"===t||"year"===t,f=a.findIndex((t,e)=>e>p&&"literal"!==t.type),_=f<0?a.length:f,g=a.slice(p+1,_).map(t=>t.value).join(""),v=g.match(/\s+$/u)?.[0]??" ",y=a.findIndex(t=>"hour"===t.type||"dayPeriod"===t.type),b=a.slice(d,p+1).some(t=>("literal"===t.type||"month"===t.type)&&/[年月日년월일]/u.test(t.value));let x;if(b){const t=new Map;for(let e=d;e<=p;e++){const i=a[e];if(!m(i.type))continue;let n=e+1;for(;n<a.length&&"literal"===a[n].type;)n++;const o=a.slice(e+1,n).map(t=>t.value).join("");t.set(i.type,o.replace(/\s+$/u,""))}const e="ko"===s.toLowerCase().split(/[-_]/u)[0]?" ":"";x=h.map(e=>`${u.get(e)??""}${t.get(e)??""}`).join(e)}else x=h.map(t=>u.get(t)??"").join(" ");const w=a.slice(p+1).map(t=>t.value).join(""),k=y<0?[]:a.slice(_,y).filter(t=>"timeZoneName"===t.type),C=b?v+a.slice(y).map(t=>t.value).join("")+k.map(t=>` ${t.value}`).join(""):w;return a.slice(0,d).map(t=>t.value).join("")+x+C}function Is(t,e){const i=t?.querySelector?.("a.leaflet-popup-close-button");i&&i.setAttribute("aria-label",Ss(Ls.map.popupClose,e))}function Bs(t){return"string"==typeof t&&t.trim()?t.trim():void 0}function Os(t){const e=t.attributes,i=Bs(e.alert_level)?.toLowerCase(),n=["extreme","severe","moderate","minor"].includes(i??"")?i:"unknown",o=t.state.trim()?Number(t.state):NaN,s=Bs(e.unit_of_measurement);return{alert_level:n,agency:Bs(e.agency),event_type:Bs(e.event_type),status:Bs(e.status),updated:Bs(e.updated),distance:Number.isFinite(o)&&o>=0&&s?`${o} ${s}`:void 0,alert_text:Bs(e.alert_text),external_link:Bs(e.external_link)||Bs(e.link)||Bs(e.url)}}function Ns(t,e){return e?{extreme:"Alerte d’urgence",severe:"Surveillez la situation et agissez",moderate:"Conseils",minor:"Information",unknown:"Inconnu"}[t]??"Inconnu":{extreme:"Emergency Warning",severe:"Watch and Act",moderate:"Advice",minor:"Information",unknown:"Unknown"}[t]??"Unknown"}function Zs(t,e,i,n,o,s){const r=ps("article","incident-popup");r.style.overflowWrap="anywhere",r.style.wordBreak="break-word";const a=`incident-popup-${t.replace(/[^a-zA-Z0-9]/g,"-")}-title`;r.setAttribute("role","dialog"),r.setAttribute("aria-labelledby",a);const l=rs(i.alert_level,n),h=ps("header","incident-popup-header");h.style.borderLeft=`4px solid ${l}`,h.style.paddingLeft="8px";const c=ps("h3","incident-popup-title",e);c.id=a,Ps(o)&&(c.lang="en"),h.appendChild(c);const d=ps("div","incident-popup-scroll");d.tabIndex=0,d.setAttribute("role","region"),d.setAttribute("aria-label",Ps(o)?"Détails de l’alerte, zone défilable":"Alert details, scrollable region");const p=new Set(["ArrowUp","ArrowDown","ArrowLeft","ArrowRight","Home","End","PageUp","PageDown"," ","+","-","=","_"]);d.addEventListener("keydown",t=>{p.has(t.key)&&t.stopPropagation()}),d.appendChild(h);const u=ps("div","incident-popup-body"),m=Ps(o),f=m?{extreme:"Alerte d’urgence",severe:"Surveillez la situation et agissez",moderate:"Conseils",minor:"Information",unknown:"Inconnu"}[i.alert_level]??"Inconnu":{extreme:"Emergency Warning",severe:"Watch and Act",moderate:"Advice",minor:"Information",unknown:"Unknown"}[i.alert_level]??"Unknown",_=ps("div","incident-alert-badge",f);_.style.background=l,_.style.color=Ko(l,"#000000"),_.prepend(Qo(i.alert_level,14)),_.setAttribute("role","status"),_.setAttribute("aria-label",`${m?"Niveau d’alerte :":"Alert level:"} ${f}`),m&&_.setAttribute("lang","fr"),u.appendChild(_);const g=ps("dl","incident-popup-details"),v=(t,e)=>{if(!e)return;const i=ps("dt","incident-popup-label",t),n=ps("dd");"string"==typeof e?n.textContent=e:n.appendChild(e),g.append(i,n)};v(m?"Agence :":"Agency:",i.agency),v(m?"Type :":"Type:","unknown"===i.event_type?void 0:i.event_type),v(m?"Statut :":"Status:",i.status);const y=function(t){if(!t||!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$/i.test(t))return;const e=new Date(t);return Number.isFinite(e.getTime())?e.toISOString():void 0}(i.updated),b=y?ps("time",void 0,o?$s(new Date(y),o,s,0!==new Date(y).getUTCSeconds()):function(t){const e=t.slice(17,19),i=t.slice(11,"00"===e?16:19);return`${t.slice(0,10)} ${i} UTC`}(y)):void 0;b&&y&&(b.dateTime=y,b.title=y),v(m?"Source mise à jour :":"Source updated:",b??(m?"Inconnu":"Unknown"));const x=i.distance?i.distance.replace(/^([0-9]+(?:\.[0-9]+)?)\s+(.+)$/,(t,e,i)=>`${zs(Number(e),o)}${m?" ":" "}${i}`):i.distance;if(v(m?"Distance :":"Distance:",x),u.appendChild(g),i.alert_text){const t=ps("div","incident-popup-advice",i.alert_text);m&&(t.lang="en"),u.appendChild(t)}const w=cs(i.external_link);if(w){const t=ps("div","incident-popup-link"),e=ps("a",void 0,m?"Plus d’informations →":"More Info →");e.href=w,e.target="_blank",e.rel="noopener noreferrer",t.appendChild(e),u.appendChild(t)}return d.appendChild(u),r.appendChild(d),r.appendChild(function(t,e){const i=ps("div","incident-popup-cue");i.setAttribute("aria-hidden","true"),e&&(i.lang="fr");i.hidden=!0;const n=()=>{const n=t.scrollHeight-t.clientHeight;if(n<=1)return i.hidden=!0,void(i.dataset.state="none");const o=n-t.scrollTop>1;i.hidden=!1,i.dataset.state=o?"more":"end",i.textContent=o?"▼ "+(e?"Suite ci-dessous : faites défiler":"More below: scroll for details"):"■ "+(e?"Fin des détails":"End of details")};t.addEventListener("scroll",n,{passive:!0}),"function"==typeof requestAnimationFrame&&requestAnimationFrame(()=>requestAnimationFrame(n));return i}(d,m)),r}function Rs(t){const e=t?.querySelector?.(".incident-popup-scroll");e&&(e.dispatchEvent(new Event("scroll")),"function"==typeof requestAnimationFrame&&requestAnimationFrame(()=>e.dispatchEvent(new Event("scroll"))))}const Ds=12,Hs="popup-open",Fs=[8,8];function js(t,e){if(!e.options||!e.update)return;const i=Ws(t),n=i.maxWidth??260,o=i.minWidth??200;if(e.options.autoPanPaddingTopLeft=i.autoPanPaddingTopLeft,e.options.maxWidth===n&&e.options.minWidth===o)return;e.options.maxWidth=n,e.options.minWidth=o;const s=e.getElement?.(),r=s?.querySelector?.(".incident-popup-scroll"),a=r?.scrollTop??0,l=s?.getRootNode?.()?.activeElement,h=l&&s?.contains(l)?l:void 0;e.update(),r&&(r.scrollTop=a),h?.focus({preventScroll:!0})}function Us(t){return(t.getSize?.().x??1/0)<=480}function Ws(t){const e=Us(t),i=e?24:16,n=t.getContainer?.(),o=n?.querySelector?.(".fit-control"),s=!!n?.classList?.contains?.("fit-control-suppressed"),r=e&&n&&o?n.getBoundingClientRect().right-(s?n.getBoundingClientRect().left+67:o.getBoundingClientRect().right)-Ds-8-26:260,a=Math.max(100,Math.min(260,Math.floor(r))),l=!e&&!s&&n&&o?o.getBoundingClientRect().right-n.getBoundingClientRect().left+Ds:0;return{...e&&a<260?{maxWidth:a,minWidth:Math.min(200,a)}:{},autoPanPaddingTopLeft:[Math.max(79,Math.ceil(l)),i],autoPanPaddingBottomRight:Fs,autoPan:!1}}const qs=t=>Math.sign(t)*Math.ceil(Math.abs(t)-.01);function Vs(t,e,{minimal:i=!1}={}){js(t,e);const n=e.getElement?.(),o=t.getContainer?.();if(!n||!o)return;const s=o.getBoundingClientRect(),r=n.querySelector?.(".incident-popup-scroll"),a=r?.scrollTop??0;r&&(r.style.maxHeight=""),Rs(n);let l=n.getBoundingClientRect();const h=!!o.classList?.contains?.("fit-control-suppressed"),c=o.querySelector?.(".fit-control"),d=h?void 0:c?.getBoundingClientRect(),p=s.left+Ds+Math.max(67,d?d.right-s.left:0);let u=Math.max(0,p-l.left);const m=l.right+u-(s.right-8);m>0&&(u-=Math.max(0,Math.min(m,l.left+u-p))),u=qs(u);const f=l.left+u,_=l.right+u;let g=s.top+Ds;const v=o.parentElement?.querySelector?.(".badge-top-right");if(v){const t=v.getBoundingClientRect();t.left<_&&t.right>f&&(g=Math.max(g,t.bottom+8))}const y=d?d.bottom+Ds:g;f<p-1&&(g=Math.max(g,y));const b=o.querySelector?.(".leaflet-control-attribution"),x=b?b.getBoundingClientRect().top-8:s.bottom-Fs[1],w=l.bottom-l.top-(x-g);r&&w>0&&(r.style.maxHeight=`${Math.max(48,Math.floor(r.clientHeight-w))}px`,l=n.getBoundingClientRect()),r&&(r.scrollTop=a);let k=Math.max(0,g-l.top);if(!i&&c){let t=(h?s.top+Ds:y)-l.top;(h||l.left>=p-1)&&(t=Math.min(t,s.bottom-140-l.bottom)),k=Math.max(k,t)}k=qs(Math.max(g-l.top,Math.min(k,x-l.bottom)));const C=o.getRootNode?.()?.activeElement;if(C?.classList.contains("entity-marker")&&o.contains(C)&&C.matches(":focus-visible")){const t=C.getBoundingClientRect(),e=Math.floor(s.bottom-12-t.bottom);e<k&&l.top+e>=g&&(k=e)}0===u&&0===k||t.panBy([0-u,0-k],{animate:!1})}const Gs=new WeakSet;function Ks(t){Ms(t.getContainer?.(),{scroll:!0}),requestAnimationFrame(()=>Ms(t.getContainer?.(),{scroll:!0}))}function Js(t,e){const i=e.getElement?.();i&&!Gs.has(i)&&(Gs.add(i),i.addEventListener("blur",()=>function(t){ys.get(t)?.remove(),ys.delete(t),t.removeAttribute(fs),t.closest(".leaflet-container")?.classList.remove("has-keyboard-tooltip"),t.closest(".leaflet-container")?.querySelector(".keyboard-marker-tooltip")?.remove(),t.closest(".map-wrapper")?.nextElementSibling?.querySelector(".keyboard-marker-tooltip")?.remove()}(i)),i.addEventListener("focus",()=>{const i=e.getLatLng?.();if(t.getContainer?.()?.classList.contains(Hs)||!i)return void Ks(t);const n=e.options?.icon?.options,o=n?.iconSize??[0,0],s=n?.iconAnchor??[0,0],r=t.getContainer?.(),a=r?.querySelector?.(".leaflet-control-attribution")?.getBoundingClientRect().height??0;t.panInside?.(i,{paddingTopLeft:[s[0]+10,s[1]+10],paddingBottomRight:[o[0]-s[0]+10,o[1]-s[1]+10+a],animate:!1}),Ks(t)}))}let Ys=0;const Xs="map-handoff-resize";function Qs(t){return t.isComposing||229===t.keyCode}const tr=new WeakSet,er=new WeakMap;function ir(t){const e=t?.querySelector(".map-handoff-cue");t&&e&&(e.hidden=!(t.scrollTop+t.clientHeight<t.scrollHeight-1))}function nr(t,e){const i=t.getContainer?.(),n=e.querySelector(".leaflet-popup-content");if(!i||!n)return;const o=i.getBoundingClientRect();if(!e.querySelector(".map-handoff"))return;n.style.maxHeight=o.height>0?Math.round(o.height)-56+"px":"",n.style.overflowY="auto",ir(n);const s=e.getBoundingClientRect();let r=o.top+8;const a=i.parentElement?.querySelector(".badge-top-right");if(a){const t=a.getBoundingClientRect();t.left<s.right&&t.right>s.left&&(r=Math.max(r,t.bottom+8))}const l=r-o.top-8;l>0&&(n.style.maxHeight=`${Math.max(120,Math.round(o.height)-56-l)}px`);const h=e.getBoundingClientRect().top-r;(h<0||h>=1&&n.scrollHeight>n.clientHeight)&&t.panBy([0,Math.floor(h)],{animate:!1}),ir(n)}function or(t,e){if(!e)return;const i=()=>{nr(t,e),"function"==typeof requestAnimationFrame&&requestAnimationFrame(()=>{e.isConnected&&nr(t,e)})};if(i(),t.on&&t.off){const i=Date.now()+1e3;let n=!1;const o=()=>{if(!e.isConnected||Date.now()>i)t.off?.("moveend",o);else if(!n){n=!0;try{nr(t,e)}finally{n=!1}}},s=er.get(t);s&&t.off("moveend",s),er.set(t,o),t.on("moveend",o)}tr.has(e)||(tr.add(e),e.addEventListener(Xs,i))}function sr(t,e){return"number"==typeof t&&"number"==typeof e&&Number.isFinite(t)&&Number.isFinite(e)&&t>=-90&&t<=90&&e>=-180&&e<=180}function rr(t){return t.toFixed(5)}function ar(t,e,i,n){const o=rr(t),s=rr(e),r=Ps(n),a=[];return"ios"===i?a.push({label:r?"Plans d’Apple (affichage seul)":"Apple Maps (view only)",href:`https://maps.apple.com/?ll=${o},${s}&q=${o},${s}`,newTab:!1,primary:!0}):"android"===i&&a.push({label:r?"Application de cartes (affichage seul)":"Maps app (view only)",href:`geo:${o},${s}?q=${o},${s}`,newTab:!1,primary:!0}),a.push({label:r?"OpenStreetMap dans le navigateur (affichage seul) ↗":"OpenStreetMap in browser (view only) ↗",href:`https://www.openstreetmap.org/?mlat=${o}&mlon=${s}#map=16/${o}/${s}`,newTab:!0,primary:0===a.length}),a}const lr=new WeakMap;function hr(t,e,i,n=function(){return"undefined"==typeof navigator?"other":function(t,e=0){return/android/i.test(t)?"android":/iphone|ipad|ipod/i.test(t)||/macintosh/i.test(t)&&e>1?"ios":"other"}(navigator.userAgent??"",navigator.maxTouchPoints??0)}()){const o=Ps(i),s=ps("div","map-handoff");if(!sr(t,e))return s.appendChild(ps("p","map-handoff-reason",o?"Aucun lien de carte : les coordonnées ne sont pas valides.":"No map link: coordinates are not valid.")),s;let r=t,a=e;const l="map-handoff-panel-"+ ++Ys,h=ps("button","map-handoff-trigger");h.type="button",h.setAttribute("aria-expanded","false"),h.setAttribute("aria-controls",l),h.appendChild(ps("span",void 0,o?"Voir dans une autre carte":"View in another map"));const c=ps("span","map-handoff-chevron","▾");let d,p;c.setAttribute("aria-hidden","true"),h.appendChild(c),s.appendChild(h);let u=null;const m=()=>ir(u),f=t=>{"Escape"!==t.key||Qs(t)||(t.stopPropagation(),t.preventDefault(),g())},_=()=>s.dispatchEvent(new CustomEvent(Xs,{bubbles:!0})),g=()=>{d&&(d.remove(),p?.remove(),p=void 0,d=void 0,u&&(u.scrollTop=0),u&&(u.removeEventListener("scroll",m),u.removeEventListener("keydown",f),u.removeAttribute("tabindex"),u.removeAttribute("role"),u.removeAttribute("aria-label"),u=null),h.setAttribute("aria-expanded","false"),c.textContent="▾",_(),h.focus({preventScroll:!0}))},v=()=>`${o?"Coordonnées :":"Coordinates:"} ${rr(r)}, ${rr(a)}`;lr.set(s,(t,e)=>{if(r=t,a=e,!d)return;d.querySelector(".map-handoff-coordinates").textContent=v();const o=ar(r,a,n,i);d.querySelectorAll(".map-handoff-link").forEach((t,e)=>{t.href=o[e].href})});return h.addEventListener("click",()=>{d?g():(()=>{d=ps("div","map-handoff-panel"),d.id=l,d.setAttribute("role","region");const t=`${l}-heading`;d.setAttribute("aria-labelledby",t);const e=ps("h4","map-handoff-heading",o?"Ouvrir ce lieu dans une autre carte":"Open this place in another map");e.id=t,e.tabIndex=-1,d.appendChild(e),d.appendChild(ps("p","map-handoff-caution",o?"Affichage seul. Cette carte ne vérifie pas si ce lieu, ou un itinéraire vers ce lieu, est sûr. Consultez les alertes officielles avant de vous déplacer. En cas de danger, appelez le 000.":"View only. This card does not check whether this place, or a route to it, is safe. Check official warnings before you travel. In danger, call 000.")),d.appendChild(ps("p","map-handoff-note",o?"Le service de cartes choisi reçoit ces coordonnées. Le nom et l’identifiant de l’entité ne sont pas envoyés.":"The map service you choose receives these coordinates. The name and entity ID are not sent.")),d.appendChild(ps("p","map-handoff-note map-handoff-coordinates",v()));const y=ar(r,a,n,i);for(const t of y){const e=ps("a",t.primary?"map-handoff-link primary":"map-handoff-link",t.label);e.href=t.href,e.rel="noopener noreferrer",t.newTab&&(e.target="_blank"),d.appendChild(e)}y.length>1&&d.appendChild(ps("p","map-handoff-note",o?"Si aucune application de cartes ne s’ouvre, utilisez le lien du navigateur.":"If no maps app opens, use the browser link."));const b=ps("div","map-handoff-footer"),x=ps("div","map-handoff-cue",o?"Suite ci-dessous ▾ Faites défiler pour voir les liens":"More below ▾ Scroll for links");x.setAttribute("aria-hidden","true"),x.hidden=!0,b.appendChild(x);const w=ps("button","map-handoff-cancel",o?"Annuler":"Cancel");w.type="button",w.addEventListener("click",t=>{t.stopPropagation(),g()}),b.appendChild(w),p=b;const k=t=>{"Escape"!==t.key||Qs(t)||(t.stopPropagation(),t.preventDefault(),g())};d.addEventListener("keydown",k),b.addEventListener("keydown",k),s.appendChild(d),s.appendChild(b),u=s.closest(".leaflet-popup-content"),u&&(u.tabIndex=0,u.setAttribute("role","region"),u.setAttribute("aria-label",o?"Détails du lieu et lien vers une autre carte":"Place details and map handoff"),u.addEventListener("scroll",m),u.addEventListener("keydown",f),u.scrollTop=0),h.setAttribute("aria-expanded","true"),c.textContent="▴",_(),e.focus({preventScroll:!0}),ir(u)})()}),s}const cr=["device_tracker","person","geo_location"];function dr(t){return cr.includes(t)}function pr(t){return t.split(".")[0]}function ur(t,e,i){const n=pr(t);if(!dr(n))return null;if("geo_location"===n&&"unavailable"===e.state)return null;if(!function(t){const e=t.attributes.latitude,i=t.attributes.longitude;return"number"==typeof e&&"number"==typeof i&&!isNaN(e)&&!isNaN(i)&&e>=-90&&e<=90&&i>=-180&&i<=180}(e))return null;const o=e.attributes,s="string"==typeof o.friendly_name&&o.friendly_name?o.friendly_name:t;let r=s;if("geo_location"!==n&&"function"==typeof i?.formatEntityName)try{r=i.formatEntityName(e)||s}catch{}return{entityId:t,domain:n,name:r,latitude:o.latitude,longitude:o.longitude,picture:o.entity_picture,state:e.state,gpsAccuracy:o.gps_accuracy,battery:o.battery,lastUpdated:e.last_updated,..."geo_location"===n?{incidentDetails:Os(e)}:{}}}function mr(t,e){const i=[];for(const n of e){const e=t.states[n];if(!e){console.warn(`ABC Emergency Map: Source entity not found: ${n}`);continue}const o=e.attributes;Array.isArray(o.entity_ids)&&i.push(...o.entity_ids),Array.isArray(o.containing_entity_ids)&&i.push(...o.containing_entity_ids),o.entity_ids||o.containing_entity_ids||console.warn(`ABC Emergency Map: Source ${n} has no entity_ids or containing_entity_ids attribute`)}return[...new Set(i)]}class fr{constructor(t){this._sourceByEntity=new Map,this._entitiesBySource=new Map;for(const[e,i]of Object.entries(t))this._set(e,i)}apply(t){t.entity_id.startsWith("geo_location.")&&(this._remove(t.entity_id),t.new_state&&this._set(t.entity_id,t.new_state))}getSourceNames(){return[...this._entitiesBySource.keys()].sort((t,e)=>t.localeCompare(e))}getEntityIds(t){const e=new Set;for(const i of t)for(const t of this._entitiesBySource.get(i)??[])e.add(t);return[...e]}_set(t,e){if(!t.startsWith("geo_location."))return;const i=e.attributes.source;if("string"!=typeof i||!i.trim())return;this._sourceByEntity.set(t,i);const n=this._entitiesBySource.get(i)??new Set;n.add(t),this._entitiesBySource.set(i,n)}_remove(t){const e=this._sourceByEntity.get(t);if(!e)return;this._sourceByEntity.delete(t);const i=this._entitiesBySource.get(e);i?.delete(t),0===i?.size&&this._entitiesBySource.delete(e)}}function _r(t,e){return t.getEntityIds(e)}function gr(t,e,i){const n=new Set,o=[],s=function(t,e){const i=[],n=new Set,o=[];e.entity&&o.push(e.entity),e.entities&&o.push(...e.entities);for(const e of o){if(n.has(e))continue;n.add(e);const o=t.states[e];if(!o)continue;const s=ur(e,o,t);s&&i.push(s)}return i}(t,e);for(const t of s)n.has(t.entityId)||(n.add(t.entityId),o.push(t));if(e.geo_location_sources&&e.geo_location_sources.length>0){const i=mr(t,e.geo_location_sources);for(const e of i){if(n.has(e))continue;n.add(e);const i=t.states[e];if(!i){console.warn(`ABC Emergency Map: Entity from source not found in hass.states: ${e}`);continue}const s=ur(e,i,t);s?o.push(s):console.warn(`ABC Emergency Map: Entity ${e} has no valid coordinates`)}}const r=e.native_geo_location_sources??[];if(r.length>0&&i)for(const e of _r(i,r)){if(n.has(e))continue;n.add(e);const i=t.states[e],s=i&&ur(e,i,t);s&&o.push(s)}return o}const vr="data-prior-tabindex";function yr(t){t.hasAttribute(vr)||t.setAttribute(vr,t.getAttribute("tabindex")??""),t.setAttribute("tabindex","-1"),t.setAttribute("aria-hidden","true");t.getRootNode().activeElement===t&&t.blur()}function br(t){if(t.classList.contains("zoom-hidden"))return;const e=t.getAttribute(vr);null!==e&&(""===e?t.removeAttribute("tabindex"):t.setAttribute("tabindex",e),t.removeAttribute(vr)),t.removeAttribute("aria-hidden")}const xr=["unknown","minor","moderate","severe","extreme"];function wr(t){return 1e5*Math.max(0,xr.indexOf(t.incidentDetails?t.incidentDetails.alert_level:"minor"))}function kr(t,e,i){const n=t.incidentDetails?rs(t.incidentDetails.alert_level,i):is[t.domain],o="#cc5500"===n.toLowerCase()?"#000000":"#212121",s=t.incidentDetails?Ko(n,o):"white",r=cs(t.picture),a=document.createElement("div");if(a.style.width=`${e}px`,a.style.height=`${e}px`,a.style.borderRadius="50%",t.incidentDetails?(a.classList.add("incident-pin"),s===o&&a.classList.add("incident-pin-dark-edge"),a.style.setProperty("--pin-fill",n),a.style.setProperty("--pin-symbol",s)):a.style.boxShadow="0 2px 6px rgba(0,0,0,0.3)",r){if(t.incidentDetails?a.classList.add("incident-pin-picture"):a.style.border=`3px solid ${n}`,a.style.backgroundSize="cover",a.style.backgroundPosition="center",a.style.backgroundImage=`url("${r}")`,t.incidentDetails){const i=document.createElement("span");i.className="level-mark",i.appendChild(Qo(t.incidentDetails.alert_level,.4*e)),a.appendChild(i)}return a}if(a.style.backgroundColor=n,a.style.display="flex",a.style.alignItems="center",a.style.justifyContent="center",a.style.color=s,a.style.fontSize=.5*e+"px",t.incidentDetails)return a.appendChild(Qo(t.incidentDetails.alert_level,e,"pin")),a;const l=document.createElement("ha-icon");return l.setAttribute("icon",es[t.domain]),l.style.setProperty("--mdc-icon-size",.6*e+"px"),a.appendChild(l),a}function Cr(t,e,i,n){if("geo_location"===t.domain&&t.incidentDetails)return Zs(t.entityId,t.name,t.incidentDetails,e,i,n);const o=`popup-${t.entityId.replace(/\./g,"-")}`,s=document.createElement("article");s.className="entity-popup",s.setAttribute("role","dialog"),s.setAttribute("aria-labelledby",o);const r=ps("h3","entity-popup-title",t.name);r.id=o,s.appendChild(r);const a=ps("small","entity-popup-id",t.entityId);a.style.overflowWrap="anywhere",a.style.wordBreak="break-word",s.appendChild(a);const l=document.createElement("dl");l.className="entity-popup-details";const h=(t,e,i)=>{const n=ps("dt",i,t),o=ps("dd",void 0,e);l.appendChild(n),l.appendChild(o)},c=Ps(i);h(c?"État":"State",c?{home:"À la maison",not_home:"Absent",unknown:"Inconnu",unavailable:"Indisponible"}[t.state]??t.state:{home:"Home",not_home:"Away",unknown:"Unknown",unavailable:"Unavailable"}[t.state]??t.state,"sr-only");const d=ds(t.battery);void 0!==d&&h(c?"Batterie":"Battery",c?`${zs(d,i)} %`:`${zs(d,i)}%`);const p=ds(t.gpsAccuracy);return void 0!==p&&h(c?"Précision GPS":"GPS Accuracy",c?`${zs(p,i)} m`:`${zs(p,i)}m`),s.appendChild(l),"person"!==t.domain&&"device_tracker"!==t.domain||s.appendChild(hr(t.latitude,t.longitude,i)),s}function Mr(t,e,i,n){const{lastUpdated:o,...s}=t;return JSON.stringify([s,e??null,i??null,n??null])}function Lr(t,e){const i=t.getPopup?.()?.getContent?.(),n=i?.getRootNode?.(),o=i instanceof HTMLElement&&!!n&&"activeElement"in n&&!!n.activeElement&&i.contains(n.activeElement);if(t.setPopupContent(e),o){const t=e.querySelector(".map-handoff-trigger")??e;t!==e||e.hasAttribute("tabindex")||(e.tabIndex=-1),t.focus()}}class Sr{constructor(t){this._markers=new Map,this._popupKeys=new Map,this._markerSize=40,this._map=t}addHidden(t){this._updateOrCreateMarker(t);const e=this.elementFor(t.entityId);e&&(e.classList.add("zoom-hidden"),yr(e))}elementFor(t){return this._markers.get(t)?.getElement()}updateMarkers(t,e,i,n){this._colorConfig=e,this._locale=i,this._serverTimeZone=n,this._popupPlacement=void 0;const o=new Set(t.map(t=>t.entityId));for(const[t,e]of this._markers)o.has(t)||(e.remove(),this._markers.delete(t),this._popupKeys.delete(t));for(const e of t)this._updateOrCreateMarker(e)}_updateOrCreateMarker(t){const e=[t.latitude,t.longitude],i=this._markers.get(t.entityId);if(i){i.setLatLng(e);const o=this._createIcon(t);i.setIcon(o),i.setZIndexOffset?.(wr(t));const s=i.getElement();s&&((n=s).classList.contains("zoom-hidden")?yr(n):br(n)),this._decorateOpener(t.entityId,i,t),Js(this._map,i),i.setTooltipContent?.(t.name);const r=Mr(t,this._colorConfig,this._locale,this._serverTimeZone);this._popupKeys.get(t.entityId)!==r&&(this._popupKeys.set(t.entityId,r),Lr(i,Cr(t,this._colorConfig,this._locale,this._serverTimeZone)))}else{const i=this._createIcon(t),n=Tn().marker(e,{icon:i,autoPanOnFocus:!1,zIndexOffset:wr(t)}).bindPopup(Cr(t,this._colorConfig,this._locale,this._serverTimeZone),{maxWidth:260,minWidth:200,className:"incident-popup-container",...this._popupPlacement??=Ws(this._map)}).addTo(this._map);n.on("popupopen",t=>{Is(t.popup.getElement?.(),this._locale),Vs(this._map,t.popup),Rs(t.popup.getElement?.()),or(this._map,t.popup.getElement?.())}),n.bindTooltip(t.name,{permanent:!1,direction:"top",offset:[0,-this._markerSize/2]}),this._markers.set(t.entityId,n),this._decorateOpener(t.entityId,n,t),Js(this._map,n),n.on("popupopen",()=>n.getElement()?.setAttribute("aria-expanded","true")),n.on("popupclose",()=>n.getElement()?.setAttribute("aria-expanded","false")),this._popupKeys.set(t.entityId,Mr(t,this._colorConfig,this._locale,this._serverTimeZone))}var n}_decorateOpener(t,e,i){const n=e.getElement();if(!n)return;const o=Ps(this._locale),s=i.incidentDetails?Ns(i.incidentDetails.alert_level,o):"";n.setAttribute("aria-label",[i.name,i.incidentDetails?s:"person"===i.domain?o?"personne":"person":"device_tracker"===i.domain?o?"appareil":"device":"",o?"afficher les détails":"show details"].filter(Boolean).join(", ")),n.setAttribute("aria-haspopup","dialog"),n.setAttribute(us,`${o?"Sélection au clavier : ":"Keyboard selection: "}${i.name}`),n.setAttribute(ms,i.name),n.hasAttribute("aria-expanded")||n.setAttribute("aria-expanded","false"),"1"!==n.dataset.keyboardOpener&&(n.dataset.keyboardOpener="1",n.addEventListener("keydown",i=>{if(i.isComposing||i.target!==n)return;if(" "!==i.key&&"Enter"!==i.key)return;i.preventDefault(),i.stopPropagation();const o=()=>{e.openPopup()};this.onKeyboardOpen?this.onKeyboardOpen(()=>this._markers.get(t)?.getElement(),o):o()}))}_createIcon(t){return Tn().divIcon({className:"entity-marker",html:kr(t,this._markerSize,this._colorConfig),iconSize:[this._markerSize,this._markerSize],iconAnchor:[this._markerSize/2,this._markerSize/2],popupAnchor:[0,-this._markerSize/2]})}getMarkerPositions(t=()=>!0){const e=[];for(const[i,n]of this._markers){if(!t(i))continue;const o=n.getLatLng();e.push([o.lat,o.lng])}return e}changeTarget(t){const e=this._markers.get(t)?.getElement();return e&&!e.classList.contains("zoom-hidden")?{anchor:e,opener:e}:void 0}openMarkerPopup(t){const e=this._markers.get(t);return!!e&&(e.openPopup(),e.getElement()?.focus(),!0)}get markerCount(){return this._markers.size}setZoomVisibility(t){for(const e of this._markers.values()){const i=e.getElement();i&&(t?(i.classList.remove("zoom-hidden"),br(i)):(i.classList.add("zoom-hidden"),yr(i)))}}clear(){for(const t of this._markers.values())t.remove();this._markers.clear(),this._popupKeys.clear()}destroy(){this.clear()}}const Tr=[[/^Not an incident entity: (.*)$/u,t=>`Entité non liée à un incident : ${t[1]}`],[/^Source not found: (.*)$/u,t=>`Source introuvable : ${t[1]}`],[/^Source unavailable: (.*)$/u,t=>`Source indisponible : ${t[1]}`],[/^Source has no incident list: (.*)$/u,t=>`La source ne contient aucune liste d’incidents : ${t[1]}`],[/^No incidents reported by (.*); source may be unavailable$/u,t=>`Aucun incident signalé par ${t[1]} ; la source peut être indisponible`],[/^(\d+) incidents? unresolved$/u,(t,e)=>`${zs(Number(t[1]),e)} incident${"1"===t[1]?"":"s"} non résolu${"1"===t[1]?"":"s"}`],[/^(\d+) of (\d+) listed incidents unresolved$/u,(t,e)=>`${zs(Number(t[1]),e)} incident${"1"===t[1]?"":"s"} non résolu${"1"===t[1]?"":"s"} sur ${zs(Number(t[2]),e)} répertoriés`]];function Ar(t,e){return void 0===e||"unavailable"===e||!t.startsWith("geo_location.")&&"unknown"===e}const Pr=new class{constructor(){this._cache=new Map,this._debugLogging=!1}setDebugLogging(t){this._debugLogging=t}_hashGeometry(t){return t.coordinates?JSON.stringify(t.coordinates):JSON.stringify(t)}getExtent(t,e){if(!e)return 0;const i=this._hashGeometry(e),n=this._cache.get(t);if(n&&n.hash===i)return this._debugLogging&&console.debug(`ABC Emergency Map: Extent cache HIT for ${t}`),n.extent;const o=function(t){try{const e=Tn().geoJSON(t).getBounds();if(!e.isValid())return 0;const i=e.getNorthEast(),n=e.getSouthWest(),o=Tn().latLng(i.lat,n.lng).distanceTo(i),s=Tn().latLng(n.lat,i.lng).distanceTo(n);return Math.max(o,s)}catch{return console.warn("ABC Emergency Map: Failed to calculate polygon extent"),0}}(e);if(this._cache.set(t,{hash:i,extent:o}),this._debugLogging){console.debug(`ABC Emergency Map: Extent cache MISS for ${t} (${n?"geometry changed":"new entry"}), extent: ${Math.round(o)}m`)}return o}remove(t){this._cache.delete(t)}cleanup(t){let e=0;for(const i of this._cache.keys())t.has(i)||(this._cache.delete(i),e++);return e>0&&this._debugLogging&&console.debug(`ABC Emergency Map: Extent cache cleaned up ${e} stale entries`),e}clear(){this._cache.clear()}get size(){return this._cache.size}};function Er(t){return Array.isArray(t)&&t.length>=2&&t.every(t=>"number"==typeof t&&Number.isFinite(t))}function zr(t){return Array.isArray(t)&&t.length>=4&&t.every(Er)}function $r(t){return Array.isArray(t)&&t.length>0&&t.every(zr)}function Ir(t){if(!t||"object"!=typeof t)return!1;const e=t;return"Polygon"===e.type?$r(e.coordinates):"MultiPolygon"===e.type&&(Array.isArray(e.coordinates)&&e.coordinates.length>0&&e.coordinates.every($r))}function Br(t){const{geojson:e,geometry:i}=t;return Ir(e)?e:Ir(i)?i:void 0}let Or=null;function Nr(){if(null!==Or)return Or;const t=[],e="undefined"!=typeof window&&"cast"in window&&void 0!==window.cast?.framework;t.push(e);const i="undefined"!=typeof window&&"__onGCastApiAvailable"in window;t.push(i);const n="undefined"!=typeof navigator?navigator.userAgent:"",o=n.includes("CrKey")||n.includes("Chromecast");t.push(o);const s="undefined"!=typeof customElements&&void 0!==customElements.get("hc-main");t.push(s);const r="undefined"!=typeof window&&("cast.home-assistant.io"===window.location.hostname||window.location.pathname.includes("/cast"));return t.push(r),Or=t.some(t=>t),Or&&console.log("ABC Emergency Map: Cast environment detected",{hasCastFramework:e,hasGCastCallback:i,isChromecastUA:o,hasCastManager:s,isCastUrl:r}),Or}var Zr;function Rr(t,e){switch(t){case Zr.CORS_BLOCKED:return Ss(Ls.cast.cors,e);case Zr.RESOURCE_LOAD_FAILED:return Ss(Ls.cast.resourceLoad,e);case Zr.LITELEMENT_UNAVAILABLE:return Ss(Ls.cast.litUnavailable,e);case Zr.NETWORK_RESTRICTED:return Ss(Ls.cast.networkRestricted,e);default:return Ss(Ls.cast.unknown,e)}}!function(t){t.RESOURCE_LOAD_FAILED="RESOURCE_LOAD_FAILED",t.CORS_BLOCKED="CORS_BLOCKED",t.LITELEMENT_UNAVAILABLE="LITELEMENT_UNAVAILABLE",t.NETWORK_RESTRICTED="NETWORK_RESTRICTED",t.UNKNOWN="UNKNOWN"}(Zr||(Zr={}));var Dr='/* required styles */\r\n\r\n.leaflet-pane,\r\n.leaflet-tile,\r\n.leaflet-marker-icon,\r\n.leaflet-marker-shadow,\r\n.leaflet-tile-container,\r\n.leaflet-pane > svg,\r\n.leaflet-pane > canvas,\r\n.leaflet-zoom-box,\r\n.leaflet-image-layer,\r\n.leaflet-layer {\r\n\tposition: absolute;\r\n\tleft: 0;\r\n\ttop: 0;\r\n\t}\r\n.leaflet-container {\r\n\toverflow: hidden;\r\n\t}\r\n.leaflet-tile,\r\n.leaflet-marker-icon,\r\n.leaflet-marker-shadow {\r\n\t-webkit-user-select: none;\r\n\t   -moz-user-select: none;\r\n\t        user-select: none;\r\n\t  -webkit-user-drag: none;\r\n\t}\r\n/* Prevents IE11 from highlighting tiles in blue */\r\n.leaflet-tile::selection {\r\n\tbackground: transparent;\r\n}\r\n/* Safari renders non-retina tile on retina better with this, but Chrome is worse */\r\n.leaflet-safari .leaflet-tile {\r\n\timage-rendering: -webkit-optimize-contrast;\r\n\t}\r\n/* hack that prevents hw layers "stretching" when loading new tiles */\r\n.leaflet-safari .leaflet-tile-container {\r\n\twidth: 1600px;\r\n\theight: 1600px;\r\n\t-webkit-transform-origin: 0 0;\r\n\t}\r\n.leaflet-marker-icon,\r\n.leaflet-marker-shadow {\r\n\tdisplay: block;\r\n\t}\r\n/* .leaflet-container svg: reset svg max-width decleration shipped in Joomla! (joomla.org) 3.x */\r\n/* .leaflet-container img: map is broken in FF if you have max-width: 100% on tiles */\r\n.leaflet-container .leaflet-overlay-pane svg {\r\n\tmax-width: none !important;\r\n\tmax-height: none !important;\r\n\t}\r\n.leaflet-container .leaflet-marker-pane img,\r\n.leaflet-container .leaflet-shadow-pane img,\r\n.leaflet-container .leaflet-tile-pane img,\r\n.leaflet-container img.leaflet-image-layer,\r\n.leaflet-container .leaflet-tile {\r\n\tmax-width: none !important;\r\n\tmax-height: none !important;\r\n\twidth: auto;\r\n\tpadding: 0;\r\n\t}\r\n\r\n.leaflet-container img.leaflet-tile {\r\n\t/* See: https://bugs.chromium.org/p/chromium/issues/detail?id=600120 */\r\n\tmix-blend-mode: plus-lighter;\r\n}\r\n\r\n.leaflet-container.leaflet-touch-zoom {\r\n\t-ms-touch-action: pan-x pan-y;\r\n\ttouch-action: pan-x pan-y;\r\n\t}\r\n.leaflet-container.leaflet-touch-drag {\r\n\t-ms-touch-action: pinch-zoom;\r\n\t/* Fallback for FF which doesn\'t support pinch-zoom */\r\n\ttouch-action: none;\r\n\ttouch-action: pinch-zoom;\r\n}\r\n.leaflet-container.leaflet-touch-drag.leaflet-touch-zoom {\r\n\t-ms-touch-action: none;\r\n\ttouch-action: none;\r\n}\r\n.leaflet-container {\r\n\t-webkit-tap-highlight-color: transparent;\r\n}\r\n.leaflet-container a {\r\n\t-webkit-tap-highlight-color: rgba(51, 181, 229, 0.4);\r\n}\r\n.leaflet-tile {\r\n\tfilter: inherit;\r\n\tvisibility: hidden;\r\n\t}\r\n.leaflet-tile-loaded {\r\n\tvisibility: inherit;\r\n\t}\r\n.leaflet-zoom-box {\r\n\twidth: 0;\r\n\theight: 0;\r\n\t-moz-box-sizing: border-box;\r\n\t     box-sizing: border-box;\r\n\tz-index: 800;\r\n\t}\r\n/* workaround for https://bugzilla.mozilla.org/show_bug.cgi?id=888319 */\r\n.leaflet-overlay-pane svg {\r\n\t-moz-user-select: none;\r\n\t}\r\n\r\n.leaflet-pane         { z-index: 400; }\r\n\r\n.leaflet-tile-pane    { z-index: 200; }\r\n.leaflet-overlay-pane { z-index: 400; }\r\n.leaflet-shadow-pane  { z-index: 500; }\r\n.leaflet-marker-pane  { z-index: 600; }\r\n.leaflet-tooltip-pane   { z-index: 650; }\r\n.leaflet-popup-pane   { z-index: 700; }\r\n\r\n.leaflet-map-pane canvas { z-index: 100; }\r\n.leaflet-map-pane svg    { z-index: 200; }\r\n\r\n.leaflet-vml-shape {\r\n\twidth: 1px;\r\n\theight: 1px;\r\n\t}\r\n.lvml {\r\n\tbehavior: url(#default#VML);\r\n\tdisplay: inline-block;\r\n\tposition: absolute;\r\n\t}\r\n\r\n\r\n/* control positioning */\r\n\r\n.leaflet-control {\r\n\tposition: relative;\r\n\tz-index: 800;\r\n\tpointer-events: visiblePainted; /* IE 9-10 doesn\'t have auto */\r\n\tpointer-events: auto;\r\n\t}\r\n.leaflet-top,\r\n.leaflet-bottom {\r\n\tposition: absolute;\r\n\tz-index: 1000;\r\n\tpointer-events: none;\r\n\t}\r\n.leaflet-top {\r\n\ttop: 0;\r\n\t}\r\n.leaflet-right {\r\n\tright: 0;\r\n\t}\r\n.leaflet-bottom {\r\n\tbottom: 0;\r\n\t}\r\n.leaflet-left {\r\n\tleft: 0;\r\n\t}\r\n.leaflet-control {\r\n\tfloat: left;\r\n\tclear: both;\r\n\t}\r\n.leaflet-right .leaflet-control {\r\n\tfloat: right;\r\n\t}\r\n.leaflet-top .leaflet-control {\r\n\tmargin-top: 10px;\r\n\t}\r\n.leaflet-bottom .leaflet-control {\r\n\tmargin-bottom: 10px;\r\n\t}\r\n.leaflet-left .leaflet-control {\r\n\tmargin-left: 10px;\r\n\t}\r\n.leaflet-right .leaflet-control {\r\n\tmargin-right: 10px;\r\n\t}\r\n\r\n\r\n/* zoom and fade animations */\r\n\r\n.leaflet-fade-anim .leaflet-popup {\r\n\topacity: 0;\r\n\t-webkit-transition: opacity 0.2s linear;\r\n\t   -moz-transition: opacity 0.2s linear;\r\n\t        transition: opacity 0.2s linear;\r\n\t}\r\n.leaflet-fade-anim .leaflet-map-pane .leaflet-popup {\r\n\topacity: 1;\r\n\t}\r\n.leaflet-zoom-animated {\r\n\t-webkit-transform-origin: 0 0;\r\n\t    -ms-transform-origin: 0 0;\r\n\t        transform-origin: 0 0;\r\n\t}\r\nsvg.leaflet-zoom-animated {\r\n\twill-change: transform;\r\n}\r\n\r\n.leaflet-zoom-anim .leaflet-zoom-animated {\r\n\t-webkit-transition: -webkit-transform 0.25s cubic-bezier(0,0,0.25,1);\r\n\t   -moz-transition:    -moz-transform 0.25s cubic-bezier(0,0,0.25,1);\r\n\t        transition:         transform 0.25s cubic-bezier(0,0,0.25,1);\r\n\t}\r\n.leaflet-zoom-anim .leaflet-tile,\r\n.leaflet-pan-anim .leaflet-tile {\r\n\t-webkit-transition: none;\r\n\t   -moz-transition: none;\r\n\t        transition: none;\r\n\t}\r\n\r\n.leaflet-zoom-anim .leaflet-zoom-hide {\r\n\tvisibility: hidden;\r\n\t}\r\n\r\n\r\n/* cursors */\r\n\r\n.leaflet-interactive {\r\n\tcursor: pointer;\r\n\t}\r\n.leaflet-grab {\r\n\tcursor: -webkit-grab;\r\n\tcursor:    -moz-grab;\r\n\tcursor:         grab;\r\n\t}\r\n.leaflet-crosshair,\r\n.leaflet-crosshair .leaflet-interactive {\r\n\tcursor: crosshair;\r\n\t}\r\n.leaflet-popup-pane,\r\n.leaflet-control {\r\n\tcursor: auto;\r\n\t}\r\n.leaflet-dragging .leaflet-grab,\r\n.leaflet-dragging .leaflet-grab .leaflet-interactive,\r\n.leaflet-dragging .leaflet-marker-draggable {\r\n\tcursor: move;\r\n\tcursor: -webkit-grabbing;\r\n\tcursor:    -moz-grabbing;\r\n\tcursor:         grabbing;\r\n\t}\r\n\r\n/* marker & overlays interactivity */\r\n.leaflet-marker-icon,\r\n.leaflet-marker-shadow,\r\n.leaflet-image-layer,\r\n.leaflet-pane > svg path,\r\n.leaflet-tile-container {\r\n\tpointer-events: none;\r\n\t}\r\n\r\n.leaflet-marker-icon.leaflet-interactive,\r\n.leaflet-image-layer.leaflet-interactive,\r\n.leaflet-pane > svg path.leaflet-interactive,\r\nsvg.leaflet-image-layer.leaflet-interactive path {\r\n\tpointer-events: visiblePainted; /* IE 9-10 doesn\'t have auto */\r\n\tpointer-events: auto;\r\n\t}\r\n\r\n/* visual tweaks */\r\n\r\n.leaflet-container {\r\n\tbackground: #ddd;\r\n\toutline-offset: 1px;\r\n\t}\r\n.leaflet-container a {\r\n\tcolor: #0078A8;\r\n\t}\r\n.leaflet-zoom-box {\r\n\tborder: 2px dotted #38f;\r\n\tbackground: rgba(255,255,255,0.5);\r\n\t}\r\n\r\n\r\n/* general typography */\r\n.leaflet-container {\r\n\tfont-family: "Helvetica Neue", Arial, Helvetica, sans-serif;\r\n\tfont-size: 12px;\r\n\tfont-size: 0.75rem;\r\n\tline-height: 1.5;\r\n\t}\r\n\r\n\r\n/* general toolbar styles */\r\n\r\n.leaflet-bar {\r\n\tbox-shadow: 0 1px 5px rgba(0,0,0,0.65);\r\n\tborder-radius: 4px;\r\n\t}\r\n.leaflet-bar a {\r\n\tbackground-color: #fff;\r\n\tborder-bottom: 1px solid #ccc;\r\n\twidth: 26px;\r\n\theight: 26px;\r\n\tline-height: 26px;\r\n\tdisplay: block;\r\n\ttext-align: center;\r\n\ttext-decoration: none;\r\n\tcolor: black;\r\n\t}\r\n.leaflet-bar a,\r\n.leaflet-control-layers-toggle {\r\n\tbackground-position: 50% 50%;\r\n\tbackground-repeat: no-repeat;\r\n\tdisplay: block;\r\n\t}\r\n.leaflet-bar a:hover,\r\n.leaflet-bar a:focus {\r\n\tbackground-color: #f4f4f4;\r\n\t}\r\n.leaflet-bar a:first-child {\r\n\tborder-top-left-radius: 4px;\r\n\tborder-top-right-radius: 4px;\r\n\t}\r\n.leaflet-bar a:last-child {\r\n\tborder-bottom-left-radius: 4px;\r\n\tborder-bottom-right-radius: 4px;\r\n\tborder-bottom: none;\r\n\t}\r\n.leaflet-bar a.leaflet-disabled {\r\n\tcursor: default;\r\n\tbackground-color: #f4f4f4;\r\n\tcolor: #bbb;\r\n\t}\r\n\r\n.leaflet-touch .leaflet-bar a {\r\n\twidth: 30px;\r\n\theight: 30px;\r\n\tline-height: 30px;\r\n\t}\r\n.leaflet-touch .leaflet-bar a:first-child {\r\n\tborder-top-left-radius: 2px;\r\n\tborder-top-right-radius: 2px;\r\n\t}\r\n.leaflet-touch .leaflet-bar a:last-child {\r\n\tborder-bottom-left-radius: 2px;\r\n\tborder-bottom-right-radius: 2px;\r\n\t}\r\n\r\n/* zoom control */\r\n\r\n.leaflet-control-zoom-in,\r\n.leaflet-control-zoom-out {\r\n\tfont: bold 18px \'Lucida Console\', Monaco, monospace;\r\n\ttext-indent: 1px;\r\n\t}\r\n\r\n.leaflet-touch .leaflet-control-zoom-in, .leaflet-touch .leaflet-control-zoom-out  {\r\n\tfont-size: 22px;\r\n\t}\r\n\r\n\r\n/* layers control */\r\n\r\n.leaflet-control-layers {\r\n\tbox-shadow: 0 1px 5px rgba(0,0,0,0.4);\r\n\tbackground: #fff;\r\n\tborder-radius: 5px;\r\n\t}\r\n.leaflet-control-layers-toggle {\r\n\tbackground-image: url(images/layers.png);\r\n\twidth: 36px;\r\n\theight: 36px;\r\n\t}\r\n.leaflet-retina .leaflet-control-layers-toggle {\r\n\tbackground-image: url(images/layers-2x.png);\r\n\tbackground-size: 26px 26px;\r\n\t}\r\n.leaflet-touch .leaflet-control-layers-toggle {\r\n\twidth: 44px;\r\n\theight: 44px;\r\n\t}\r\n.leaflet-control-layers .leaflet-control-layers-list,\r\n.leaflet-control-layers-expanded .leaflet-control-layers-toggle {\r\n\tdisplay: none;\r\n\t}\r\n.leaflet-control-layers-expanded .leaflet-control-layers-list {\r\n\tdisplay: block;\r\n\tposition: relative;\r\n\t}\r\n.leaflet-control-layers-expanded {\r\n\tpadding: 6px 10px 6px 6px;\r\n\tcolor: #333;\r\n\tbackground: #fff;\r\n\t}\r\n.leaflet-control-layers-scrollbar {\r\n\toverflow-y: scroll;\r\n\toverflow-x: hidden;\r\n\tpadding-right: 5px;\r\n\t}\r\n.leaflet-control-layers-selector {\r\n\tmargin-top: 2px;\r\n\tposition: relative;\r\n\ttop: 1px;\r\n\t}\r\n.leaflet-control-layers label {\r\n\tdisplay: block;\r\n\tfont-size: 13px;\r\n\tfont-size: 1.08333em;\r\n\t}\r\n.leaflet-control-layers-separator {\r\n\theight: 0;\r\n\tborder-top: 1px solid #ddd;\r\n\tmargin: 5px -10px 5px -6px;\r\n\t}\r\n\r\n/* Default icon URLs */\r\n.leaflet-default-icon-path { /* used only in path-guessing heuristic, see L.Icon.Default */\r\n\tbackground-image: url(images/marker-icon.png);\r\n\t}\r\n\r\n\r\n/* attribution and scale controls */\r\n\r\n.leaflet-container .leaflet-control-attribution {\r\n\tbackground: #fff;\r\n\tbackground: rgba(255, 255, 255, 0.8);\r\n\tmargin: 0;\r\n\t}\r\n.leaflet-control-attribution,\r\n.leaflet-control-scale-line {\r\n\tpadding: 0 5px;\r\n\tcolor: #333;\r\n\tline-height: 1.4;\r\n\t}\r\n.leaflet-control-attribution a {\r\n\ttext-decoration: none;\r\n\t}\r\n.leaflet-control-attribution a:hover,\r\n.leaflet-control-attribution a:focus {\r\n\ttext-decoration: underline;\r\n\t}\r\n.leaflet-attribution-flag {\r\n\tdisplay: inline !important;\r\n\tvertical-align: baseline !important;\r\n\twidth: 1em;\r\n\theight: 0.6669em;\r\n\t}\r\n.leaflet-left .leaflet-control-scale {\r\n\tmargin-left: 5px;\r\n\t}\r\n.leaflet-bottom .leaflet-control-scale {\r\n\tmargin-bottom: 5px;\r\n\t}\r\n.leaflet-control-scale-line {\r\n\tborder: 2px solid #777;\r\n\tborder-top: none;\r\n\tline-height: 1.1;\r\n\tpadding: 2px 5px 1px;\r\n\twhite-space: nowrap;\r\n\t-moz-box-sizing: border-box;\r\n\t     box-sizing: border-box;\r\n\tbackground: rgba(255, 255, 255, 0.8);\r\n\ttext-shadow: 1px 1px #fff;\r\n\t}\r\n.leaflet-control-scale-line:not(:first-child) {\r\n\tborder-top: 2px solid #777;\r\n\tborder-bottom: none;\r\n\tmargin-top: -2px;\r\n\t}\r\n.leaflet-control-scale-line:not(:first-child):not(:last-child) {\r\n\tborder-bottom: 2px solid #777;\r\n\t}\r\n\r\n.leaflet-touch .leaflet-control-attribution,\r\n.leaflet-touch .leaflet-control-layers,\r\n.leaflet-touch .leaflet-bar {\r\n\tbox-shadow: none;\r\n\t}\r\n.leaflet-touch .leaflet-control-layers,\r\n.leaflet-touch .leaflet-bar {\r\n\tborder: 2px solid rgba(0,0,0,0.2);\r\n\tbackground-clip: padding-box;\r\n\t}\r\n\r\n\r\n/* popup */\r\n\r\n.leaflet-popup {\r\n\tposition: absolute;\r\n\ttext-align: center;\r\n\tmargin-bottom: 20px;\r\n\t}\r\n.leaflet-popup-content-wrapper {\r\n\tpadding: 1px;\r\n\ttext-align: left;\r\n\tborder-radius: 12px;\r\n\t}\r\n.leaflet-popup-content {\r\n\tmargin: 13px 24px 13px 20px;\r\n\tline-height: 1.3;\r\n\tfont-size: 13px;\r\n\tfont-size: 1.08333em;\r\n\tmin-height: 1px;\r\n\t}\r\n.leaflet-popup-content p {\r\n\tmargin: 17px 0;\r\n\tmargin: 1.3em 0;\r\n\t}\r\n.leaflet-popup-tip-container {\r\n\twidth: 40px;\r\n\theight: 20px;\r\n\tposition: absolute;\r\n\tleft: 50%;\r\n\tmargin-top: -1px;\r\n\tmargin-left: -20px;\r\n\toverflow: hidden;\r\n\tpointer-events: none;\r\n\t}\r\n.leaflet-popup-tip {\r\n\twidth: 17px;\r\n\theight: 17px;\r\n\tpadding: 1px;\r\n\r\n\tmargin: -10px auto 0;\r\n\tpointer-events: auto;\r\n\r\n\t-webkit-transform: rotate(45deg);\r\n\t   -moz-transform: rotate(45deg);\r\n\t    -ms-transform: rotate(45deg);\r\n\t        transform: rotate(45deg);\r\n\t}\r\n.leaflet-popup-content-wrapper,\r\n.leaflet-popup-tip {\r\n\tbackground: white;\r\n\tcolor: #333;\r\n\tbox-shadow: 0 3px 14px rgba(0,0,0,0.4);\r\n\t}\r\n.leaflet-container a.leaflet-popup-close-button {\r\n\tposition: absolute;\r\n\ttop: 0;\r\n\tright: 0;\r\n\tborder: none;\r\n\ttext-align: center;\r\n\twidth: 24px;\r\n\theight: 24px;\r\n\tfont: 16px/24px Tahoma, Verdana, sans-serif;\r\n\tcolor: #757575;\r\n\ttext-decoration: none;\r\n\tbackground: transparent;\r\n\t}\r\n.leaflet-container a.leaflet-popup-close-button:hover,\r\n.leaflet-container a.leaflet-popup-close-button:focus {\r\n\tcolor: #585858;\r\n\t}\r\n.leaflet-popup-scrolled {\r\n\toverflow: auto;\r\n\t}\r\n\r\n.leaflet-oldie .leaflet-popup-content-wrapper {\r\n\t-ms-zoom: 1;\r\n\t}\r\n.leaflet-oldie .leaflet-popup-tip {\r\n\twidth: 24px;\r\n\tmargin: 0 auto;\r\n\r\n\t-ms-filter: "progid:DXImageTransform.Microsoft.Matrix(M11=0.70710678, M12=0.70710678, M21=-0.70710678, M22=0.70710678)";\r\n\tfilter: progid:DXImageTransform.Microsoft.Matrix(M11=0.70710678, M12=0.70710678, M21=-0.70710678, M22=0.70710678);\r\n\t}\r\n\r\n.leaflet-oldie .leaflet-control-zoom,\r\n.leaflet-oldie .leaflet-control-layers,\r\n.leaflet-oldie .leaflet-popup-content-wrapper,\r\n.leaflet-oldie .leaflet-popup-tip {\r\n\tborder: 1px solid #999;\r\n\t}\r\n\r\n\r\n/* div icon */\r\n\r\n.leaflet-div-icon {\r\n\tbackground: #fff;\r\n\tborder: 1px solid #666;\r\n\t}\r\n\r\n\r\n/* Tooltip */\r\n/* Base styles for the element that has a tooltip */\r\n.leaflet-tooltip {\r\n\tposition: absolute;\r\n\tpadding: 6px;\r\n\tbackground-color: #fff;\r\n\tborder: 1px solid #fff;\r\n\tborder-radius: 3px;\r\n\tcolor: #222;\r\n\twhite-space: nowrap;\r\n\t-webkit-user-select: none;\r\n\t-moz-user-select: none;\r\n\t-ms-user-select: none;\r\n\tuser-select: none;\r\n\tpointer-events: none;\r\n\tbox-shadow: 0 1px 3px rgba(0,0,0,0.4);\r\n\t}\r\n.leaflet-tooltip.leaflet-interactive {\r\n\tcursor: pointer;\r\n\tpointer-events: auto;\r\n\t}\r\n.leaflet-tooltip-top:before,\r\n.leaflet-tooltip-bottom:before,\r\n.leaflet-tooltip-left:before,\r\n.leaflet-tooltip-right:before {\r\n\tposition: absolute;\r\n\tpointer-events: none;\r\n\tborder: 6px solid transparent;\r\n\tbackground: transparent;\r\n\tcontent: "";\r\n\t}\r\n\r\n/* Directions */\r\n\r\n.leaflet-tooltip-bottom {\r\n\tmargin-top: 6px;\r\n}\r\n.leaflet-tooltip-top {\r\n\tmargin-top: -6px;\r\n}\r\n.leaflet-tooltip-bottom:before,\r\n.leaflet-tooltip-top:before {\r\n\tleft: 50%;\r\n\tmargin-left: -6px;\r\n\t}\r\n.leaflet-tooltip-top:before {\r\n\tbottom: 0;\r\n\tmargin-bottom: -12px;\r\n\tborder-top-color: #fff;\r\n\t}\r\n.leaflet-tooltip-bottom:before {\r\n\ttop: 0;\r\n\tmargin-top: -12px;\r\n\tmargin-left: -6px;\r\n\tborder-bottom-color: #fff;\r\n\t}\r\n.leaflet-tooltip-left {\r\n\tmargin-left: -6px;\r\n}\r\n.leaflet-tooltip-right {\r\n\tmargin-left: 6px;\r\n}\r\n.leaflet-tooltip-left:before,\r\n.leaflet-tooltip-right:before {\r\n\ttop: 50%;\r\n\tmargin-top: -6px;\r\n\t}\r\n.leaflet-tooltip-left:before {\r\n\tright: 0;\r\n\tmargin-right: -12px;\r\n\tborder-left-color: #fff;\r\n\t}\r\n.leaflet-tooltip-right:before {\r\n\tleft: 0;\r\n\tmargin-left: -12px;\r\n\tborder-right-color: #fff;\r\n\t}\r\n\r\n/* Printing */\r\n\r\n@media print {\r\n\t/* Prevent printers from removing background-images of controls. */\r\n\t.leaflet-control {\r\n\t\t-webkit-print-color-adjust: exact;\r\n\t\tprint-color-adjust: exact;\r\n\t\t}\r\n\t}\r\n';const Hr="1.9.4",Fr="/static/images/leaflet/leaflet.css",jr="/static/images/leaflet/images/",Ur=`https://unpkg.com/leaflet@${Hr}/dist/leaflet.css`,Wr=`https://unpkg.com/leaflet@${Hr}/dist/leaflet.js`,qr=`https://cdn.jsdelivr.net/npm/leaflet@${Hr}/dist/leaflet.css`,Vr=`https://cdn.jsdelivr.net/npm/leaflet@${Hr}/dist/leaflet.js`,Gr="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=",Kr="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=";let Jr=null,Yr=!1,Xr=null,Qr=null,ta=!1,ea=!1;async function ia(){return Xr||(Qr||(Qr=async function(){const t=Nr(),e=[];try{console.log(`ABC Emergency Map: Trying HA local CSS from ${Fr}${t?" (Cast mode)":""}`);const i=await fetch(Fr);if(i.ok)return ea=!0,console.log("ABC Emergency Map: Using HA's local Leaflet CSS"),await i.text();e.push(`HA local: HTTP ${i.status}`)}catch(t){e.push(`HA local: ${t}`),console.log("ABC Emergency Map: HA local CSS not available, trying CDN...")}return console.log("ABC Emergency Map: Using bundled Leaflet CSS"),Dr}().then(t=>(Xr=t,t)).catch(t=>{throw Qr=null,t})),Qr)}const na=new WeakSet,oa=new WeakMap;function sa(t,e,i=!1){const n=document.querySelector(`link[href="${Fr}"]`)||document.querySelector(`link[href="${Ur}"]`)||document.querySelector(`link[href="${qr}"]`);if(n){if(na.has(n)||n.sheet)return Promise.resolve();const t=oa.get(n);if(t)return t}const o=document.createElement("link");o.rel="stylesheet",o.href=t,i||(o.crossOrigin="anonymous"),i||Nr()||!e||(o.integrity=e);const s=new Promise((e,i)=>{o.onload=()=>{na.add(o),e()},o.onerror=()=>{o.remove(),i(new Error(`Failed to load Leaflet CSS from ${t}`))},document.head.appendChild(o)});return oa.set(o,s),s}async function ra(){const t=[];try{return await sa(Fr,"",!0),ea=!0,void console.log("ABC Emergency Map: Loaded HA's local Leaflet CSS")}catch(e){t.push(`HA local: ${e}`),console.log("ABC Emergency Map: HA local CSS link failed, trying CDN...")}try{return function(){if(document.head.querySelector("style[data-leaflet-css-bundled]"))return;const t=document.createElement("style");t.setAttribute("data-leaflet-css-bundled","true"),t.textContent=Dr,document.head.appendChild(t)}(),void console.log("ABC Emergency Map: Using bundled Leaflet CSS")}catch(e){t.push(`Bundled: ${e}`)}try{return await sa(Ur,Gr),void console.log("ABC Emergency Map: Loaded primary CDN CSS")}catch(e){t.push(`Primary CDN: ${e}`),console.warn("ABC Emergency Map: Primary CDN CSS failed, trying fallback...")}try{return await sa(qr,Gr),ta=!0,void console.log("ABC Emergency Map: Loaded fallback CDN CSS")}catch(e){t.push(`Fallback CDN: ${e}`)}throw new Error(`Failed to load Leaflet CSS from all sources: ${t.join("; ")}`)}function aa(t,e){return new Promise((i,n)=>{if("undefined"!=typeof window&&"L"in window)return void i();const o=document.createElement("script");o.src=t,o.crossOrigin="anonymous",o.async=!0,!Nr()&&e&&(o.integrity=e),o.onload=()=>i(),o.onerror=()=>{o.remove(),n(new Error(`Failed to load Leaflet JS from ${t}`))},document.head.appendChild(o)})}function la(){if("undefined"==typeof window)return!1;if(!("L"in window))return!1;const t=window.L;return"string"==typeof t?.version}async function ha(){if(!customElements.get("ha-map"))return console.log("ABC Emergency Map: ha-map not registered, skipping HA Leaflet trigger"),!1;console.log("ABC Emergency Map: Triggering HA Leaflet load via ha-map element...");const t=document.createElement("div");t.style.cssText="position:absolute;width:1px;height:1px;overflow:hidden;opacity:0;pointer-events:none;";const e=document.createElement("ha-map");e.zoom=1,t.appendChild(e),document.body.appendChild(t);try{await(i=5e3,new Promise((t,e)=>{const n=Date.now(),o=()=>{la()?t():Date.now()-n>i?e(new Error("Timeout waiting for window.L")):setTimeout(o,100)};o()}));const t=window.L.version;return console.log(`ABC Emergency Map: HA Leaflet ${t} loaded successfully via ha-map trigger`),!0}catch{return console.log("ABC Emergency Map: HA Leaflet trigger timed out, falling back to CDN"),!1}finally{t.remove()}var i}let ca=!1,da=!1;function pa(){if("string"!=typeof Mn.version)throw new Error("Bundled Leaflet did not expose a version");Sn=Mn,Ln()}async function ua(){if(Jr)return Jr;if(Yr&&void 0!==Tn())return Tn();const t=Nr();return t&&console.log("ABC Emergency Map: Loading Leaflet in Cast environment"),Jr=(async()=>{try{if(await ra(),await async function(){try{return pa(),void(da=!0)}catch(t){console.warn(`ABC Emergency Map: Bundled Leaflet unavailable, trying fallbacks... (${t})`)}if(la()){const t=window.L.version;return void console.log(`ABC Emergency Map: Using existing Leaflet ${t} from window.L`)}if(await ha())return void(ca=!0);const t=[];try{return await aa(Wr,Kr),void console.log("ABC Emergency Map: Loaded Leaflet JS from primary CDN")}catch(e){t.push(`Primary CDN: ${e}`),console.warn("ABC Emergency Map: Primary JS CDN failed, trying fallback...")}try{return await aa(Vr,Kr),ta=!0,void console.log("ABC Emergency Map: Loaded Leaflet JS from fallback CDN")}catch(e){t.push(`Fallback CDN: ${e}`)}throw new Error(`Failed to load Leaflet JS from all sources: ${t.join("; ")}`)}(),void 0===Tn())throw new Error("Leaflet script loaded but L global is undefined. This may indicate a script parsing error.");da&&(Mn.Icon.Default.imagePath=jr,console.log(`ABC Emergency Map: Set marker image path to ${jr}`)),Yr=!0;const t=[];return ca&&t.push("HA bundled JS"),da&&t.push("card bundled JS"),ea&&t.push("HA local CSS"),ta&&t.push("fallback CDN"),console.log(`ABC Emergency Map: Leaflet ${Tn().version} ready`+(t.length>0?` (${t.join(", ")})`:" (CDN)")),Tn()}catch(e){if(Jr=null,t&&e instanceof Error){const t=new Error(`[Cast Environment] ${e.message}. Cast devices may have restricted network access. Consider using the built-in Home Assistant map card for Cast dashboards.`);throw t.cause=e,t}throw e}})(),Jr}const ma='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',fa=({x:t,y:e,z:i})=>`${t}:${e}:${i}`;function _a(t,e,i,n,o){const s=new Map,r=new Map,a=new Set;let l=!1,h=!1,c=!1;const d=new(Tn().TileLayer.extend({createTile(t,e){const n=document.createElement("img");n.alt="",n.setAttribute("role","presentation");const o=new AbortController;let r;const a=()=>{s.delete(n),o.abort(),r&&URL.revokeObjectURL(r),n.onload=null,n.onerror=null},l=t=>{o.signal.aborted||(a(),e(t,n))};return s.set(n,a),n.onload=()=>l(),n.onerror=()=>l(new Error("Invalid Home Assistant raster tile")),i.fetchTile(this.getTileUrl(t),o.signal).then(t=>{o.signal.aborted||(r=URL.createObjectURL(t),n.src=r)}).catch(()=>l(new Error("Home Assistant raster tile unavailable"))),n}}))(e,{attribution:ma,maxNativeZoom:19,maxZoom:1/0});function p(){c||l||(c=!0,queueMicrotask(()=>{c=!1,function(){if(l)return;const e=t.getZoom(),i=Math.min(Math.round(e),19),s=d.getTileSize(),h=t.project(t.getCenter(),i).floor(),c=t.getSize().divideBy(2*t.getZoomScale(e,i)),p=h.subtract(c).unscaleBy(s).floor(),u=h.add(c).unscaleBy(s).ceil().subtract([1,1]),m=t.getPixelWorldBounds(i),f=Math.max(p.y,Math.floor(m.min.y/s.y)),_=Math.min(u.y,Math.ceil(m.max.y/s.y)-1);let g=!1,v=!1,y=!1;for(let t=f;t<=_;t++)for(let e=p.x;e<=u.x;e++){const n=`${e}:${t}:${i}`,o=r.get(n)?.status;y||="loaded"===o,g||=void 0===o||"pending"===o,v||="failed"===o||a.has(n)}v?(n(y||g?"partial":"unavailable"),o()):n(g||!y?"loading":"ready")}()}))}function u({tile:t,coords:e},i){const n=fa(e),o=r.get(n);l||o?.tile!==t||(o.status=i,"failed"===i&&a.add(n),"loaded"===i&&a.delete(n),p())}function m({tile:t,coords:e}){s.get(t)?.();const i=fa(e);r.get(i)?.tile===t&&(r.delete(i),h||a.delete(i),p())}const f={loading:p,load:p,tileloadstart:({tile:t,coords:e})=>{r.set(fa(e),{tile:t,status:"pending"}),p()},tileload:t=>u(t,"loaded"),tileerror:t=>u(t,"failed"),tileunload:m,tileabort:m},_="move moveend zoom zoomend resize";return d.on(f).addTo(t),t.on(_,p),p(),{layer:d,redraw(){if(!l){h=!0;try{d.redraw()}finally{h=!1;for(const t of a)r.has(t)||a.delete(t)}p()}},dispose(){l=!0,t.off(_,p),d.off(f);for(const t of s.values())t();r.clear(),a.clear(),d.remove()}}}const ga={osm:{name:"OpenStreetMap",light:{url:"https://tile.openstreetmap.org/{z}/{x}/{y}.png",attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',maxZoom:19,referrerPolicy:"strict-origin"}},cartodb:{name:"CARTO",apiKeyOption:"carto_api_key",light:{url:"https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png?key={accessToken}",attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors, &copy; <a href="https://carto.com/attribution/">CARTO</a>',maxZoom:20,subdomains:["a","b","c","d"],referrerPolicy:"strict-origin"},dark:{url:"https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png?key={accessToken}",attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors, &copy; <a href="https://carto.com/attribution/">CARTO</a>',maxZoom:20,subdomains:["a","b","c","d"],referrerPolicy:"strict-origin"}},mapbox:{name:"Mapbox",apiKeyOption:"api_key",light:{url:"https://api.mapbox.com/styles/v1/mapbox/streets-v12/tiles/{z}/{x}/{y}?access_token={accessToken}",attribution:'&copy; <a href="https://www.mapbox.com/about/maps/">Mapbox</a> &copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',maxZoom:22},dark:{url:"https://api.mapbox.com/styles/v1/mapbox/dark-v11/tiles/{z}/{x}/{y}?access_token={accessToken}",attribution:'&copy; <a href="https://www.mapbox.com/about/maps/">Mapbox</a> &copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',maxZoom:22}},homeassistant:{name:"Home Assistant (experimental)",light:{url:"/api/map_tiles/raster/{z}/{x}/{y}.png",attribution:ma,maxZoom:19}}};function va(t){return{url:"",attribution:"",maxZoom:19,issue:t}}function ya(t,e){const i=t.tile_provider??"none";if("none"===i)return va("unconfigured");if("custom"===i)return function(t){if(!t.tile_url?.trim()||!/^https?:\/\//i.test(t.tile_url))return va("missing-url");let e=t.tile_url;t.api_key&&e.includes("{accessToken}")&&(e=e.replace("{accessToken}",t.api_key));return{url:e,attribution:t.tile_attribution??"Custom tiles",maxZoom:19}}(t);const n=Object.prototype.hasOwnProperty.call(ga,i)?ga[i]:void 0;if(!n)return va("unknown");const o=n.apiKeyOption?"string"==typeof(s=t[n.apiKeyOption])||"number"==typeof s?String(s).trim():"":"";var s;if(n.apiKeyOption&&!o)return va("missing-key");const r=e&&n.dark?n.dark:n.light;if(o){let t;try{t=encodeURIComponent(o)}catch(t){if(t instanceof URIError)return va("missing-key");throw t}return{...r,url:r.url.replace("{accessToken}",t)}}return r}const ba="/api/map_tiles/raster/{z}/{x}/{y}.png";class xa{constructor(t,e){this.connection=t,this.onToken=e,this.disposed=!1,this.reconnect=()=>{this.refresh().catch(()=>{})},t.addEventListener?.("ready",this.reconnect)}async refresh(){if(this.disposed)return!1;if(this.pending)return this.pending;const t=this.requestToken();this.pending=t;try{return await t}finally{this.pending===t&&(this.pending=void 0)}}async requestToken(){const t=await this.connection.sendMessagePromise({type:"map_tiles/access_token"});if(this.disposed)return!1;if("string"!=typeof t?.token||!/^[0-9a-f]{64}$/.test(t.token))throw new Error("Invalid Home Assistant map tiles response");const e=this.token!==t.token;return this.token=t.token,clearTimeout(this.timer),this.timer=setTimeout(this.reconnect,15e5),this.onToken(e),!0}async fetchTile(t,e){const i=new URL(t);if(!this.token||this.disposed||i.origin!==window.location.origin||i.username||i.password||i.search||i.hash||!/^\/api\/map_tiles\/raster\/\d+\/\d+\/\d+\.png$/.test(i.pathname))throw new Error("Invalid Home Assistant raster tile request");const n=await fetch(i.href,{mode:"same-origin",redirect:"error",credentials:"omit",referrerPolicy:"no-referrer",headers:{"X-Map-Tiles-Token":this.token},signal:e});if(!n.ok||"image/png"!==n.headers.get("Content-Type")?.split(";",1)[0])throw new Error("Home Assistant raster tile unavailable");return n.blob()}dispose(){this.disposed=!0,this.token=void 0,clearTimeout(this.timer),this.connection.removeEventListener?.("ready",this.reconnect)}}class wa{constructor(){this._generation=0}start(t,e){if(this._connection===t)return;this.stop();const i=++this._generation;this._connection=t,t.subscribeEvents(n=>{i===this._generation&&this._connection===t&&e(n)},"state_changed").then(e=>{i!==this._generation||this._connection!==t?e():this._unsubscribe=e}).catch(()=>{i===this._generation&&this._connection===t&&(this._connection=void 0)})}stop(){this._generation+=1,this._connection=void 0;const t=this._unsubscribe;this._unsubscribe=void 0,t&&t()}}function ka(t){return t.startsWith("zone.")}function Ca(t,e){const i=e.attributes,n=i.latitude,o=i.longitude;return"number"!=typeof n||"number"!=typeof o||isNaN(n)||isNaN(o)?null:{entityId:t,name:i.friendly_name||t.replace("zone.",""),latitude:n,longitude:o,radius:"number"==typeof i.radius?i.radius:100,passive:!0===i.passive,icon:i.icon}}function Ma(t,e){const i=document.createElement("div");i.className="zone-popup";const n=document.createElement("strong");n.textContent=t.name,i.appendChild(n),i.appendChild(document.createElement("br"));const o=document.createElement("small");o.textContent=t.entityId,i.appendChild(o),i.appendChild(document.createElement("br"));const s=Ps(e);if(i.appendChild(document.createTextNode(`${s?"Rayon :":"Radius:"} ${zs(t.radius,e)}${s?" m":"m"}`)),t.passive){i.appendChild(document.createElement("br"));const t=document.createElement("em");t.textContent=s?"Zone passive":"Passive zone",i.appendChild(t)}return i.appendChild(hr(t.latitude,t.longitude,e)),i}class La{constructor(t,e,i){this._circles=new Map,this._popupKeys=new Map,this._map=t,this._config=e,this._locale=i}updateLocale(t){this._locale=t}updateConfig(t){this._config=t}updateZones(t){if(!1===this._config.show_zones)return void this.clear();const e=new Set(t.map(t=>t.entityId));for(const[t,i]of this._circles)e.has(t)||(i.remove(),this._circles.delete(t),this._popupKeys.delete(t));for(const e of t)this._updateOrCreateCircle(e)}_updateOrCreateCircle(t){const e=[t.latitude,t.longitude],i=this._circles.get(t.entityId),n=this._config.zone_color??"#4285f4",o={color:n,fillColor:n,fillOpacity:this._config.zone_opacity??.2,weight:2,opacity:this._config.zone_border_opacity??.5,dashArray:t.passive?"5, 5":void 0};if(i){i.setLatLng(e),i.setRadius(t.radius),i.setStyle(o);const n=JSON.stringify([t,this._locale??null]);this._popupKeys.get(t.entityId)!==n&&(this._popupKeys.set(t.entityId,n),Lr(i,Ma(t,this._locale)))}else{const i=Tn().circle(e,{radius:t.radius,...o}).bindPopup(Ma(t,this._locale)).bindTooltip(t.name,{permanent:!1,direction:"center"}).addTo(this._map);i.on?.("popupopen",t=>or(this._map,t.popup.getElement?.())),this._circles.set(t.entityId,i),this._popupKeys.set(t.entityId,JSON.stringify([t,this._locale??null]))}}getZonePositions(){const t=[];for(const e of this._circles.values()){const i=e.getLatLng();t.push([i.lat,i.lng])}return t}get zoneCount(){return this._circles.size}clear(){for(const t of this._circles.values())t.remove();this._circles.clear(),this._popupKeys.clear()}destroy(){this.clear()}}function Sa(){return!!window.matchMedia?.("(prefers-reduced-motion: reduce)")?.matches}const Ta=[8,2];function Aa(t,e){return Math.max(0,Math.min(t.right,e.right)-Math.max(t.left,e.left))*Math.max(0,Math.min(t.bottom,e.bottom)-Math.max(t.top,e.top))}function Pa(t,e){return{left:t.x-e,right:t.x+e,top:t.y-e,bottom:t.y+e}}function Ea(t){return void 0===t?[50,50]:"number"==typeof t?[t,t]:t}function za(t){return JSON.stringify([t.auto_fit??as,t.fit_padding??null,t.fit_max_zoom??17,t.default_zoom??null,t.marker_min_zoom??null])}const $a={Fire:"incendie",Flood:"inondation",Heat:"chaleur",Rain:"pluie",Bushfire:"feu de forêt",Storm:"tempête"};function Ia(t,e){if(!Ps(e))return t;const i=Object.keys($a).find(e=>e.toLowerCase()===t.toLowerCase());return i?$a[i]??t:t}function Ba(t,e){return t.map(t=>Ia(t,e)).join(", ")}class Oa{constructor(t,e,i){this._hasUserInteracted=!1,this._initialFitDone=!1,this._programmaticFit=!1,this._fitToken=0,this._allPositions=[],this._fitAll=!1,this._onMapKeydown=t=>{t.target===this._map.getContainer()&&(t.key.startsWith("Arrow")||["+","-","="].includes(t.key))&&(this._hasUserInteracted=!0)},this._lastKnownPositions=[],this._map=t,this._config=e,this._locale=i,this._setupUserInteractionTracking()}updateLocale(t){this._locale=t,this._fitControl&&(this.removeFitControl(),this.addFitControl())}updateConfig(t){const e=za(this._config)!==za(t),i=JSON.stringify(this._config.fit_excluded_event_types??[])!==JSON.stringify(t.fit_excluded_event_types??[])||(!1===this._config.auto_fit&&void 0!==this._config.default_zoom)!=(!1===t.auto_fit&&void 0!==t.default_zoom);this._config=t,i&&this._fitControl&&(this.removeFitControl(),this.addFitControl()),e&&(this._lastRequestedBounds=void 0)}addFitControl(){this._fitControl||(this._fitControl=function(t,e,i){const n=Tn().Control.extend({options:{position:"topleft"},onAdd(){const n=Tn().DomUtil.create("div","leaflet-bar leaflet-control fit-control"),o=Boolean(e.fit_excluded_event_types?.length),s=Ps(i);for(const r of o?[!1,!0]:[!0]){const o=Tn().DomUtil.create("button","fit-control-button",n);o.type="button";const a=r&&s;if(o.textContent=a?"Tout":Ss(r?!1===e.auto_fit&&void 0!==e.default_zoom?Ls.fit.allCentre:Ls.fit.allCompact:Ls.fit.local,i),s&&!r){const t=Tn().DomUtil.create("span","fit-local-full");t.textContent=o.textContent;const e=Tn().DomUtil.create("span","fit-local-short");e.textContent="Local",o.replaceChildren(t,e)}s&&o.classList.add("fit-control-compact"),o.title=r?Ss(Ls.fit.all,i):Ts(Ls.fit.localExplanation,i,{eventTypes:Ba(e.fit_excluded_event_types??[],i)}),o.setAttribute("aria-label",a?`Tout${s?" :":":"} ${o.title}`:s?`${Ss(Ls.fit.local,i)}. ${o.title}`:o.title),o.dataset.fit=r?"all":"local",Tn().DomEvent.on(o,"click",e=>{Tn().DomEvent.preventDefault(e),t(r)})}if(o){const t=Tn().DomUtil.create("span","fit-control-status",n);t.hidden=!0,t.textContent=Ss(Ls.fit.localGeometryUnavailable,i)}return Tn().DomEvent.disableClickPropagation(n),n}});return new n}(t=>this.fitCurrent(t),this._config,this._locale),this._fitControl.addTo(this._map),this._externalChrome&&this._dockFitControl(this._externalChrome))}removeFitControl(){this._fitControl&&(this._fitControl.remove(),this._fitControl=void 0)}updateFitInputs(t,e,i,n,o){this._shown=o,this._allPositions=i,this._allPolygonBounds=n,this.fitToPositionsAndBounds(t,e);const s=this._fitControl?.getContainer?.()??this._map.getContainer?.(),r=s?.querySelector('[data-fit="local"]');if(r){r.disabled=0===t.length&&!e?.isValid();const i=Ba(this._config.fit_excluded_event_types??[],this._locale);r.title=r.disabled?Ss(Ls.fit.noGeometry,this._locale):Ts(Ls.fit.localExplanation,this._locale,{eventTypes:i}),r.setAttribute("aria-label",Ps(this._locale)?`${Ss(Ls.fit.local,this._locale)}. ${r.title}`:r.title);const n=s?.querySelector(".fit-control-status");n&&(n.textContent=Ss(Ls.fit.localGeometryUnavailable,this._locale),n.hidden=!r.disabled)}}fitCurrent(t=!1){const e=this._lastKnownPositions,i=this._lastKnownPolygonBounds,n=this._lastRequestedBounds;this.fitToPositionsAndBounds(t?this._allPositions:e,t?this._allPolygonBounds:i,!0),this._fitAll=t,this._lastKnownPositions=e,this._lastKnownPolygonBounds=i,t&&(this._lastRequestedBounds=n)}refitAfterWidthChange(){this._initialFitDone&&!this._hasUserInteracted&&void 0===this._debounceTimer&&(this._config.auto_fit??as)&&this._performFitWithPolygons(this._fitAll?this._allPositions:this._lastKnownPositions,this._fitAll?this._allPolygonBounds:this._lastKnownPolygonBounds,!0)}get hasManualCamera(){return this._hasUserInteracted||!(this._config.auto_fit??as)}_restoreChrome(){const t=this._externalChrome;if(t){for(const e of t.restore)e();this._externalChrome=void 0,this.onChromePlacement?.(!1)}}_dockFitControl(t){const e=this._fitControl?.getContainer();if(!e?.parentNode)return;const i=document.createComment("fit-control-position");e.before(i),t.toolbar.append(e),t.restore.push(()=>e.parentNode===t.toolbar?i.replaceWith(e):i.remove())}_moveChromeOutside(){if(this._externalChrome)return;const t=this._map.getContainer(),e=t.parentElement;if(!e?.classList.contains("map-wrapper"))return;const i=e.previousElementSibling?.querySelector(".map-external-controls"),n=e.parentElement?.querySelector(".map-external-attribution");if(!i||!n)return;const o=[];for(const[e,s]of[[t.querySelector(".leaflet-control-zoom"),i],[t.querySelector(".leaflet-control-attribution"),n]]){if(!e?.parentNode)continue;const t=document.createComment("map-control-position");e.before(t),s.append(e),o.push(()=>e.parentNode===s?t.replaceWith(e):t.remove())}this._externalChrome={toolbar:i,footer:n,restore:o},this._dockFitControl(this._externalChrome),this.onChromePlacement?.(!0)}showPositions(t){if(0===t.length)return;window.clearTimeout(this._debounceTimer),this._debounceTimer=void 0,this._hasUserInteracted=!0;const e=!window.matchMedia?.("(prefers-reduced-motion: reduce)")?.matches;this._map.fitBounds(Tn().latLngBounds(t),{padding:Ea(this._config.fit_padding),maxZoom:this._config.fit_max_zoom??17,animate:e})}fitToPositions(t,e=!1){this.fitToPositionsAndBounds(t,void 0,e)}fitToPositionsAndBounds(t,e,i=!1){this._lastKnownPositions=t,this._lastKnownPolygonBounds=e||void 0;if(!(this._config.auto_fit??as)&&!i&&this._initialFitDone)return;if(this._hasUserInteracted&&!i&&this._initialFitDone)return;const n=t.length>=1,o=e?.isValid();if(!n&&!o)return this._debounceTimer&&window.clearTimeout(this._debounceTimer),this._debounceTimer=void 0,void(this._lastRequestedBounds=void 0);const s=this._getExtentKey(t,e);(i||s!==this._lastRequestedBounds)&&(this._lastRequestedBounds=s,this._debounceTimer&&window.clearTimeout(this._debounceTimer),this._debounceTimer=window.setTimeout(()=>{this._debounceTimer=void 0,!i&&this._hasUserInteracted&&this._initialFitDone||(i||(this._fitAll=!1),this._performFitWithPolygons(t,e),this._initialFitDone=!0)},i?0:300))}_getExtentKey(t,e){const i=t.map(([t])=>t),n=t.map(([,t])=>t);if(e?.isValid()){const t=e.getSouthWest(),o=e.getNorthEast();i.push(t.lat,o.lat),n.push(t.lng,o.lng)}return[Math.min(...i),Math.min(...n),Math.max(...i),Math.max(...n)].join(",")}_performFitWithPolygons(t,e,i=!1){const n=Ea(this._config.fit_padding),o=this._config.fit_max_zoom??17;let s;s=e?.isValid()?Tn().latLngBounds(e.getSouthWest(),e.getNorthEast()):Tn().latLngBounds([]);for(const[e,i]of t)s.extend([e,i]);if(!s.isValid())return;const r=s.getNorthEast().distanceTo(s.getSouthWest())<1,a=!i&&!Sa();this._programmaticFit=!0;const l=++this._fitToken,h=()=>{l===this._fitToken&&(this._programmaticFit=!1)};this._map.once("moveend",()=>{const t=l===this._fitToken&&this._programmaticFit;h(),t&&this.onFitEnd?.()}),void 0!==this._programmaticFitTimer&&window.clearTimeout(this._programmaticFitTimer),this._programmaticFitTimer=window.setTimeout(()=>{this._programmaticFitTimer=void 0,h()},1e3);const c=this._config.default_zoom;if((this._config.auto_fit??as)||void 0===c)if(r){const t=s.getCenter(),e=Math.min(this._config.default_zoom??10,o);this._map.setView(t,e,{animate:a})}else{this._restoreChrome();const e=this._viewClearOfControls(s,t,n,o,i?this._map.getZoom():void 0);if(e)this._map.setView(e.center,e.zoom,{animate:a});else{const e={padding:n,maxZoom:o,animate:a};if(i){this._moveChromeOutside();const e=this._fitWithoutOverlays(s,t,o);return void(e?this._map.setView(e.center,e.zoom,{animate:!1}):h())}this._map.fitBounds(s,e)}}else this._map.setView(s.getCenter(),c,{animate:a})}_fitWithoutOverlays(t,e,i){const n=this._map,o=n.getZoom(),s=this._config.marker_min_zoom??0,r=n.getSize(),a={left:0,top:0,right:r.x,bottom:r.y},l=n.project(n.getCenter(),o).subtract(r.divideBy(2)),h=this._shown??{pins:e,areas:[]},c=o>=s?h.pins:[],d=c.some(t=>Aa(Pa(n.project(t,o).subtract(l),20),a)>0),p=this._visibilityGuard({pins:d?c:[],areas:h.areas},o,l,!1),u=n.options.zoomSnap||1,m=Math.max(n.getMinZoom(),d?s:-1/0);for(let a=Math.min(o,i);a>=m;a-=u){const i=n.project(t.getSouthWest(),a),o=n.project(t.getNorthEast(),a),l={left:i.x,right:o.x,top:o.y,bottom:i.y};if(a>=s)for(const t of e){const e=Pa(n.project(t,a),27);l.left=Math.min(l.left,e.left),l.right=Math.max(l.right,e.right),l.top=Math.min(l.top,e.top),l.bottom=Math.max(l.bottom,e.bottom)}if(l.right-l.left>r.x||l.bottom-l.top>r.y)continue;const h=Tn().point((l.left+l.right)/2,(l.top+l.bottom)/2);if(p(a,h.subtract(r.divideBy(2))))return{center:n.unproject(h,a),zoom:a}}}_viewClearOfControls(t,e,i,n,o){const s=this._map;if(!s.getContainer?.().getBoundingClientRect().width)return;const r=Tn().point(2*i[0],2*i[1]),a=Math.min(n,s.getBoundsZoom(t,!1,r));if(!Number.isFinite(a))return;const l=s.options.zoomSnap??1,h=l?Math.round(a/l)*l:a,c=Math.max(s.getMinZoom(),Math.min(s.getMaxZoom(),h)),d=this._config.marker_min_zoom??0;if(c<d&&void 0===o)return;const p=this._visibleBoxes(".leaflet-control-zoom, .fit-control"),u=this._visibleBoxes(".incident-badge, .leaflet-control-attribution"),m=s.getSize(),f=this._shown??{pins:e,areas:[]},_=e=>s.project(t.getSouthWest(),e).add(s.project(t.getNorthEast(),e)).divideBy(2),g=t=>_(t).subtract(m.divideBy(2)),v=t=>e.map(e=>s.project(e,t).subtract(g(t))),y=(t,e)=>u.some(i=>Aa(Pa(t,e),i)>0),b=v(c),x=Math.max(o??c,c),w=void 0!==o&&o<d,k=this._visibilityGuard(w?{...f,pins:[]}:f,x,g(x));for(const e of new Set(void 0===o?[c,c-1]:[o,Math.min(o,c),Math.min(o,c)-1])){if(e<Math.max(s.getMinZoom(),w?0:d))break;const i=g(e),n=s.project(t.getNorthEast(),e).x-i.x,r=e>=d?v(e):[];if(void 0!==o){const n=[...p,...u],o=28,a=s.project(t.getSouthWest(),e).subtract(i),l=s.project(t.getNorthEast(),e).subtract(i),h=new Set([0,Math.ceil(o-a.x),Math.floor(m.x-o-l.x)]),c=new Set([0,Math.ceil(o-l.y),Math.floor(m.y-o-a.y)]);for(const t of r)for(const e of n)h.add(Math.floor(e.left-o-t.x)),h.add(Math.ceil(e.right+o-t.x)),c.add(Math.floor(e.top-o-t.y)),c.add(Math.ceil(e.bottom+o-t.y));const d=r.reduce((t,e)=>({left:Math.min(t.left,e.x-o),right:Math.max(t.right,e.x+o),top:Math.min(t.top,e.y-o),bottom:Math.max(t.bottom,e.y+o)}),{left:a.x,right:l.x,top:l.y,bottom:a.y}),f=t=>d.left+t>=0&&d.right+t<=m.x,g=t=>d.top+t>=0&&d.bottom+t<=m.y,v=[...h].filter(f).sort((t,e)=>Math.abs(t)-Math.abs(e)),y=[...c].filter(g).sort((t,e)=>Math.abs(t)-Math.abs(e));let b,x=Math.max(8,Math.floor(5e4/Math.max(1,r.length)));t:for(const t of v)for(const s of y){if(--x<0)break t;const a=Tn().point(t,s);if(b&&a.distanceTo([0,0])>=b.distanceTo([0,0]))break;!r.some(t=>n.some(e=>Aa(Pa(t.add(a),o),e)))&&k(e,i.subtract(a))&&(b=a)}if(b)return{center:s.unproject(_(e).subtract(b),e),zoom:e};continue}for(const t of Ta){const o=26+t,a=(t,e)=>t+o>e.top&&t-o<e.bottom,l=r.flatMap(t=>p.filter(e=>a(t.y,e)).map(e=>e.right+o-t.x)),h=Math.ceil(Math.max(0,...l));if(0===h&&e===c)return;const d=Tn().point(h,0),u=n+h<=m.x&&r.every((t,e)=>{const i=t.add(d);return i.x+o<=m.x&&(!y(i,o)||y(b[e],26))});if(u&&k(e,i.subtract(d)))return{center:s.unproject(_(e).subtract(d),e),zoom:e}}}}_visibilityGuard(t,e,i,n=!0){const o=this._map,s=o.getSize(),r=n?this._visibleBoxes(".leaflet-control-zoom, .fit-control, .incident-badge, .leaflet-control-attribution, .basemap-neutral"):[],a=t=>{const e=(t.right-t.left)*(t.bottom-t.top),i=r.reduce((e,i)=>e+Aa(t,i),0);return Math.max(0,Aa(t,{left:0,top:0,right:s.x,bottom:s.y})-i)/e},l=(e,i)=>({pins:t.pins.map(t=>o.project(t,e).subtract(i)),areas:t.areas.map(t=>{const n=o.project(t.getSouthWest(),e).subtract(i),s=o.project(t.getNorthEast(),e).subtract(i);return{left:n.x,right:Math.max(s.x,n.x+1),top:s.y,bottom:Math.max(n.y,s.y+1)}})}),h=l(e,i),c=h.pins.map(t=>a(Pa(t,20))),d=h.areas.map(a);return(t,i)=>{const n=l(t,i);return!!n.pins.every((t,e)=>a(Pa(t,20))>=c[e]-1e-6)&&(!!n.areas.every((t,e)=>a(t)>=Math.min(d[e],.5)-1e-6)&&(t>=e||n.areas.every(t=>Math.max(t.right-t.left,t.bottom-t.top)>=12)&&n.pins.every((t,e)=>n.pins.every((i,n)=>n<=e||t.distanceTo(i)>=20||h.pins[e].distanceTo(h.pins[n])<20))))}}_visibleBoxes(t){const e=this._map.getContainer(),i=e.getBoundingClientRect();return[...(e.parentElement??e).querySelectorAll(t)].map(t=>t.getBoundingClientRect()).filter(t=>t.width>0).map(t=>({left:t.left-i.left,right:t.right-i.left,top:t.top-i.top,bottom:t.bottom-i.top}))}_setupUserInteractionTracking(){this._map.on("dragstart",()=>{this._hasUserInteracted=!0}),this._map.getContainer?.()?.addEventListener?.("keydown",this._onMapKeydown,!0),this._map.on("zoomstart",()=>{this._programmaticFit||(this._hasUserInteracted=!0)})}resetUserInteraction(){this._hasUserInteracted=!1}destroy(){this._map.getContainer?.()?.removeEventListener?.("keydown",this._onMapKeydown,!0),this._restoreChrome(),this._debounceTimer&&(window.clearTimeout(this._debounceTimer),this._debounceTimer=void 0),void 0!==this._programmaticFitTimer&&(window.clearTimeout(this._programmaticFitTimer),this._programmaticFitTimer=void 0),this._programmaticFit=!1,this.removeFitControl()}}function Na(t){if(!Array.isArray(t))return[];const e=[];for(const i of t){if(!i||"object"!=typeof i)continue;const t=i,n=t.a??t.attributes,o=n?.latitude,s=n?.longitude,r="number"==typeof t.lu?new Date(1e3*t.lu):new Date(t.last_changed??t.last_updated??"");"number"==typeof o&&Number.isFinite(o)&&"number"==typeof s&&Number.isFinite(s)&&o>=-90&&o<=90&&s>=-180&&s<=180&&Number.isFinite(r.getTime())&&e.push({timestamp:r,latitude:o,longitude:s})}return e.sort((t,e)=>t.timestamp.getTime()-e.timestamp.getTime())}async function Za(t,e,i){const n=new Date,o=new Date(n.getTime()-60*i*60*1e3),s=new Map;try{const i=await t.callWS({type:"history/history_during_period",start_time:o.toISOString(),end_time:n.toISOString(),entity_ids:e,minimal_response:!1,significant_changes_only:!1});for(const t of e)s.set(t,Na(i?.[t]))}catch(t){console.warn(`Failed to fetch history for ${e.join(", ")}:`,t)}return s}function Ra(t,e){if(0===t.length)return[];const i=[];let n=[t[0]];for(let o=1;o<t.length;o++){(t[o].timestamp.getTime()-t[o-1].timestamp.getTime())/6e4>e?(n.length>1&&i.push(n),n=[t[o]]):n.push(t[o])}return n.length>1&&i.push(n),i}function Da(t,e,i){const n=i.getTime()-e.getTime();if(0===n)return 1;return.8-.6*((i.getTime()-t.getTime())/n)}function Ha(t,e,i,n,o){if(e.length<2)return[];const s=[],r=new Date,a=new Date(r.getTime()-60*o*60*1e3),l=Math.max(1,Math.floor(e.length/10));for(let o=0;o<e.length-1;o+=l){const h=Math.min(o+l+1,e.length),c=e.slice(o,h);if(c.length<2)continue;const d=Da(c[Math.floor(c.length/2)].timestamp,a,r),p=c.map(t=>[t.latitude,t.longitude]),u=Tn().polyline(p,{color:i,weight:n,opacity:d,lineCap:"round",lineJoin:"round"}).addTo(t);s.push(u)}return s}class Fa{constructor(t,e){this._polylines=new Map,this._lastFetch=0,this._cachedHistory=new Map,this._generation=0,this._pendingEntityIds=[],this._map=t,this._config=e}updateConfig(t){this._config=t}async updateTrails(t,e){this._pendingHass=t,this._pendingEntityIds=e;if(!(this._config.show_history??false))return void this.clear();const i=[...new Set((this._config.history_entities??e).filter(t=>dr(pr(t))))],n=this._config.hours_to_show??24,o=`${n}|${[...i].sort().join(",")}`,s=Date.now();if(o===this._signature){if(void 0===this._fetchedAt)return;if(s-this._fetchedAt<6e4)return}if(s-this._lastFetch<5e3)return o!==this._signature&&(this._generation++,this._signature=void 0,this._fetchedAt=void 0),void(void 0===this._fetchTimeout&&(this._fetchTimeout=window.setTimeout(()=>{this._fetchTimeout=void 0,this._pendingHass&&this.updateTrails(this._pendingHass,this._pendingEntityIds)},5e3)));this._lastFetch=s,this._fetchTimeout&&(window.clearTimeout(this._fetchTimeout),this._fetchTimeout=void 0);const r=++this._generation;this._signature=o,this._fetchedAt=void 0;const a=this._config.history_line_weight??3,l=new Set(i);for(const t of[...this._polylines.keys(),...this._cachedHistory.keys()])l.has(t)||this._removeTrail(t);for(let e=0;e<i.length;e+=10){const o=i.slice(e,e+10),s=await Za(t,o,n);if(r!==this._generation)return;for(const t of o){const e=pr(t),i=is[e]||"#888888",o=s.get(t)??[];if(o.length<2){this._removeTrail(t);continue}this._removeTrail(t),this._cachedHistory.set(t,{entityId:t,color:i,points:o});const r=Ra(o,30),l=[];for(const t of r){const e=Ha(this._map,t,i,a,n);l.push(...e)}this._polylines.set(t,l)}}r===this._generation&&(this._fetchedAt=Date.now())}_removeTrail(t){const e=this._polylines.get(t);if(e){for(const t of e)t.remove();this._polylines.delete(t)}this._cachedHistory.delete(t)}getTrailPositions(){const t=[];for(const e of this._cachedHistory.values())for(const i of e.points)t.push([i.latitude,i.longitude]);return t}get trailCount(){return this._polylines.size}clear(){this._generation++,this._signature=void 0,this._fetchedAt=void 0,this._fetchTimeout&&(window.clearTimeout(this._fetchTimeout),this._fetchTimeout=void 0);for(const t of[...this._polylines.keys()])this._removeTrail(t);this._polylines.clear(),this._cachedHistory.clear()}destroy(){this._pendingHass=void 0,this._pendingEntityIds=[],this.clear()}}const ja=["extreme","severe","moderate","minor","unknown"],Ua=(t,e)=>t.left<e.right&&e.left<t.right&&t.top<e.bottom&&e.top<t.bottom,Wa=(t,e=22)=>({left:t.x-e,right:t.x+e,top:t.y-e,bottom:t.y+e}),qa="http://www.w3.org/2000/svg";function Va(t,e){let i=!1;for(let n=0,o=t.length-1;n<t.length;o=n++){const s=t[n],r=t[o];s.y>e.y!=r.y>e.y&&e.x<(r.x-s.x)*(e.y-s.y)/(r.y-s.y)+s.x&&(i=!i)}return i}function Ga(t,e){const{box:i}=t;return e.x>=i.left&&e.x<=i.right&&e.y>=i.top&&e.y<=i.bottom&&t.polygons.some(([t,...i])=>!!t&&Va(t,e)&&!i.some(t=>Va(t,e)))}function Ka(t,e){const i={x:e.left,y:e.top};return t.some(([t,...n])=>!!t&&(Va(t,i)&&!n.some(t=>Va(t,i))||[t,...n].some(t=>t.some((i,n)=>function(t,e,i){let n=0,o=1;for(const[s,r,a,l]of[[t.x,e.x-t.x,i.left,i.right],[t.y,e.y-t.y,i.top,i.bottom]]){if(0===r){if(s<a||s>l)return!1;continue}const t=(a-s)/r,e=(l-s)/r;if(n=Math.max(n,Math.min(t,e)),o=Math.min(o,Math.max(t,e)),n>o)return!1}return!0}(i,t[(n+1)%t.length],e)))))}function Ja(t,e){const i=Math.max(t.left,e.left),n=Math.min(t.right,e.right),o=Math.max(t.top,e.top),s=Math.min(t.bottom,e.bottom),r=[.5,.25,.75,.125,.875];return r.flatMap(t=>r.map(e=>({x:i+e*(n-i),y:o+t*(s-o)})))}class Ya{captureFocus(){const t=this.map.getContainer?.()?.getRootNode?.()?.activeElement;return t?.dataset.areaLevel?{id:t.dataset.areaLevel,list:!!this.list?.contains(t)}:void 0}constructor(t,e){this.map=t,this.activate=e,this.areas=[],this.frame=0,this.french=!1,this.suspended=!1,this.represented=new Set,this.renderSoon=()=>this.schedule(),this.start=()=>{this.pendingFocus??=this.captureFocus(),this.suspended=!0,this.overlay&&(this.overlay.style.visibility="hidden")},this.end=()=>{this.suspended=!1,this.schedule()},t.on?.("movestart zoomstart",this.start),t.on?.("moveend zoomend",this.end),t.on?.("resize popupopen popupclose",this.renderSoon)}update(t,e){this.french===e&&this.areas.length===t.length&&t.every((t,e)=>{const i=this.areas[e];return i&&t.layer===i.layer&&t.title===i.title&&t.level===i.level&&t.geometry===i.geometry})||(this.areas=t,this.french=e,t.some(t=>t.id===this.selected)||(this.selected=void 0),this.schedule())}select(t){t&&!this.areas.some(e=>e.id===t)&&(t=void 0),this.selected!==t&&(this.selected=t,this.schedule())}schedule(){this.frame||(this.frame=window.requestAnimationFrame(()=>{this.frame=0,this.render()}))}render(){for(const t of this.areas)t.layer.eachLayer?.(e=>{const i=e.getElement?.();i?.classList.toggle("area-level-selected",this.selected===t.id),i?.classList.toggle("area-level-muted",!!this.selected&&this.selected!==t.id)});const t=this.map.getContainer?.();if(!(t instanceof HTMLElement&&this.areas.length))return this.overlay?.replaceChildren(),void this.list?.replaceChildren();if(this.suspended)return;const e=performance.now();this.overlay??=document.createElement("div"),this.overlay.className="area-level-overlay",this.overlay.style.visibility="",this.overlay.isConnected||t.append(this.overlay),this.list??=t.getRootNode()instanceof ShadowRoot?t.getRootNode().querySelector(".area-level-recovery")??void 0:void 0;const i=this.captureFocus()??this.pendingFocus;this.pendingFocus=void 0;const n=i?.id,o=this.list?.scrollTop??0,s=i?.list,{width:r,height:a,left:l,top:h}=t.getBoundingClientRect(),c={left:0,top:0,right:r,bottom:a},d=Array.from(t.querySelectorAll(".leaflet-control, .leaflet-popup, .incident-keyboard-opener:focus, .leaflet-marker-icon:not(.incident-keyboard-opener)")),p=t.parentElement?.querySelector(".incident-badge");p&&d.push(p);const u=d.map(t=>t.getBoundingClientRect()).filter(t=>t.width&&t.height).map(t=>({left:t.left-l,top:t.top-h,right:t.right-l,bottom:t.bottom-h})),m=[],f=[],_=[],g=this.areas.map(t=>function(t,e){const i=t.geometry;if("Polygon"!==i.type&&"MultiPolygon"!==i.type)return;const n={left:1/0,right:-1/0,top:1/0,bottom:-1/0},o=("Polygon"===i.type?[i.coordinates]:i.coordinates).map(t=>t.map(t=>t.map(([t,i])=>{const{x:o,y:s}=e.latLngToContainerPoint([i,t]);return n.left=Math.min(n.left,o),n.right=Math.max(n.right,o),n.top=Math.min(n.top,s),n.bottom=Math.max(n.bottom,s),{x:o,y:s}})));return Number.isFinite(n.left)?{...t,polygons:o,box:n}:void 0}(t,this.map)).filter(t=>!!t&&Ua(t.box,c)&&Ka(t.polygons,c)),v=new Map,y=96,b=t=>`${Math.floor(t.x/y)}:${Math.floor(t.y/y)}`;for(const t of g){const{left:e,top:i,right:n,bottom:o}=t.box;for(let s=Math.floor(Math.max(0,e)/y);s<=Math.floor(Math.min(r,n)/y);s++)for(let e=Math.floor(Math.max(0,i)/y);e<=Math.floor(Math.min(a,o)/y);e++){const i=`${s}:${e}`;v.has(i)||v.set(i,[]),v.get(i).push(t)}}g.sort((t,e)=>Number(e.id===this.selected)-Number(t.id===this.selected)||ja.indexOf(Xo(t.level))-ja.indexOf(Xo(e.level))||t.id.localeCompare(e.id));const x=document.createDocumentFragment(),w=document.createElementNS(qa,"svg");w.setAttribute("aria-hidden","true"),w.classList.add("area-level-leaders"),x.append(w);const k=(t,e)=>({left:Math.min(t.x,e.x)-3,right:Math.max(t.x,e.x)+3,top:Math.min(t.y,e.y)-3,bottom:Math.max(t.y,e.y)+3}),C=(t,e)=>{const i=k(t,e);return!u.some(t=>Ua(t,i))&&!m.some(t=>Ua(t,i))&&!f.some(t=>Ua(t,i))},M=t=>t.x>=22&&t.y>=22&&t.x<=r-22&&t.y<=a-22&&!u.some(e=>Ua(e,Wa(t)))&&!m.some(e=>Ua(e,Wa(t)))&&!f.some(e=>Ua(e,Wa(t)));for(const t of g){const e=Ja(t.box,c).filter(e=>Ga(t,e)),i=e[0]??t.polygons.flatMap(([t])=>t??[]).find(t=>t.x>=0&&t.x<=r&&t.y>=0&&t.y<=a);let n=e.find(e=>M(e)&&[-12,0,12].every(i=>[-12,0,12].every(n=>{const o={x:e.x+i,y:e.y+n};return Ga(t,o)&&!(v.get(b(o))??[]).some(e=>e!==t&&Ga(e,o))})));if(!n&&i){for(const t of[34,52,72])if(n=[[-1,0],[1,0],[0,-1],[0,1],[-1,1],[1,-1],[-1,-1],[1,1]].map(([e,n])=>({x:i.x+e*t,y:i.y+n*t})).find(t=>M(t)&&C(i,t)),n)break;if(n||t.id!==this.selected||(n=Ja(c,c).find(t=>M(t)&&C(i,t))),n){f.push(k(i,n));const t=document.createElementNS(qa,"line");for(const[e,o]of Object.entries({x1:i.x,y1:i.y,x2:n.x,y2:n.y}))t.setAttribute(e,String(o));w.append(t.cloneNode(),t)}}if(!n){_.push(t);continue}m.push(Wa(n));const o=this.button(t,!1);o.style.left=`${n.x}px`,o.style.top=`${n.y}px`,x.append(o)}this.overlay.replaceChildren(x),this.represented.clear();for(const t of this.overlay.querySelectorAll(".area-level-badge"))this.represented.add(t.dataset.areaLevel);if(this.onPlacement?.(),this.list){const t=g.find(t=>t.id===this.selected);t&&!_.includes(t)&&_.push(t);const e=document.createElement("strong");e.textContent=this.french?"Zones dans cette vue":"Areas in this view",this.list.replaceChildren(..._.length?[e,..._.map(t=>this.button(t,!0))]:[])}if(this.overlay.dataset.layoutMs=String(performance.now()-e),t.dispatchEvent(new Event("abc-area-level-layout")),this.list&&(this.list.scrollTop=o),n){const e=`[data-area-level="${CSS.escape(n)}"]`,i=(s?this.list:this.overlay)?.querySelector(e)??(s?this.overlay:this.list)?.querySelector(e)??t;if(i.focus({preventScroll:!0}),this.list?.contains(i)){const t=i.getBoundingClientRect(),e=this.list.getBoundingClientRect();t.top<e.top?this.list.scrollTop+=t.top-e.top:t.bottom>e.bottom&&(this.list.scrollTop+=t.bottom-e.bottom)}}}button(t,e){const i=document.createElement("button");i.type="button",i.dataset.areaLevel=t.id,i.className=e?"area-level-row":"area-level-badge";const n=`${t.title} — ${Ns(t.level,this.french)}`;i.setAttribute("aria-label",n),i.setAttribute("aria-pressed",String(t.id===this.selected)),i.title=n,i.append(Qo(t.level,16)),e&&i.append(document.createTextNode(n)),i.addEventListener("click",i=>{i.stopPropagation();const n=`[data-area-level="${CSS.escape(t.id)}"]`;this.activate(t.id,()=>(e?this.list:this.overlay)?.querySelector(n)??(e?this.overlay:this.list)?.querySelector(n)??this.map.getContainer(),this.selected===t.id)});for(const t of["pointerdown","mousedown","touchstart","dblclick"])i.addEventListener(t,t=>t.stopPropagation());return i}clear(){this.represented.clear(),this.areas=[],this.pendingFocus=void 0,this.selected=void 0,this.frame&&window.cancelAnimationFrame(this.frame),this.frame=0,this.overlay?.remove(),this.list?.replaceChildren()}destroy(){this.clear(),this.map.off?.("movestart zoomstart",this.start),this.map.off?.("moveend zoomend",this.end),this.map.off?.("resize popupopen popupclose",this.renderSoon)}}const Xa=(t,e,i)=>Math.min(Math.max(t,e),i);function Qa(t,e){const i=e.attributes,n=i.latitude,o=i.longitude;if("number"!=typeof n||"number"!=typeof o||isNaN(n)||isNaN(o))return null;const s="string"==typeof i.alert_level?i.alert_level.toLowerCase():"",r=["extreme","severe","moderate","minor"].includes(s)?s:"unknown";return{id:t,details:Os(e),headline:i.friendly_name||t,latitude:n,longitude:o,alert_level:r,alert_text:i.alert_text||"",event_type:i.event_type||"unknown",has_polygon:!!i.geojson||!!i.geometry,geometry_type:i.geometry_type,last_updated:e.last_updated||e.last_changed,external_link:i.external_link||i.link||i.url||void 0}}function tl(t,e){return{type:"Feature",geometry:e,properties:{id:t.id,headline:t.headline,alert_level:t.alert_level,event_type:t.event_type,alert_text:t.alert_text}}}const el={unknown:-1,minor:0,moderate:1,severe:2,extreme:3};function il(t){return el[t]??el.unknown}class nl{get representedAreas(){return this._areaLevels.represented}constructor(t,e){this._layers=new Map,this._reopening=!1,this._incidents=new Map,this._incidentHashes=new Map,this._knownEntityIds=new Set,this._polygonsEnabled=!0,this._previousGeometries=new Map,this._activeTransitions=new Map,this._openers=new Map,this._sourceIds=new WeakMap,this._map=t,this._areaLevels=new Ya(t,(t,e,i)=>this.onAreaActivate?.(t,e,i)),this._areaLevels.onPlacement=()=>this.onAreaPlacement?.(),this._config=e}openerFor(t){if(!t||"object"!=typeof t)return;const e=this._sourceIds.get(t);return e?this._openers.get(e)?.marker.getElement():void 0}openerElement(t){return this._openers.get(t)?.marker.getElement()}geometryFor(t){return this._layers.has(t)?this._previousGeometries.get(t):void 0}get drawnIds(){return[...this._layers.keys()]}replaceOpeners(t){let e;for(const[i,{marker:n}]of this._openers){const o=n.getElement();if(!o)continue;const s=t.has(i);o.tabIndex=s?-1:0,o.toggleAttribute("data-replaced",s),s?(o.setAttribute("aria-hidden","true"),o.getRootNode().activeElement===o&&(e=i)):o.removeAttribute("aria-hidden")}return e}hasAreaIn(t,e){for(const[i,n]of this._layers){if(e.has(i))continue;const o=n.getBounds();if(!o.isValid()||!t.intersects(o))continue;const s=this.geometryFor(i);if(!s)continue;const r=("Polygon"===s.type?[s.coordinates]:s.coordinates).map(t=>t.map(t=>t.map(([t,e])=>({x:t,y:-e}))));if(Ka(r,{left:t.getWest(),right:t.getEast(),top:-t.getNorth(),bottom:-t.getSouth()}))return!0}return!1}_syncOpeners(){for(const[t,e]of[...this._openers])this._layers.has(t)||(e.marker.remove(),this._openers.delete(t));for(const[t,e]of this._layers){const i=this._incidents.get(t),n=e.getBounds?.();if(!i||!n?.isValid?.()||"function"!=typeof n.getCenter||"function"!=typeof Tn()?.marker)continue;const o=n.getCenter(),s=`${this._hashIncident(i)}|${o.lat},${o.lng}|${Ps(this._hass?.locale)}`,r=this._openers.get(t);if(r?.hash===s)continue;const a=r?.marker.getElement(),l=!!a&&a.getRootNode().activeElement===a;r?.marker.remove();const h=this._createOpener(t,i,o);this._openers.set(t,{marker:h,hash:s}),l&&h.getElement()?.focus({preventScroll:!0})}}_createOpener(t,e,i){const n=Ps(this._hass?.locale),o=Ns(e.alert_level,n),s=rs(e.alert_level,this._config),r=ps("span","incident-keyboard-opener-chip",e.event_type||o);r.style.background=s;const a=s.replace("#",""),l=(.299*parseInt(a.slice(0,2),16)+.587*parseInt(a.slice(2,4),16)+.114*parseInt(a.slice(4,6),16))/255;r.style.color=l>.5?"#000000":"#ffffff";const h=document.createElement("div");h.appendChild(r);const c=Tn().marker(i,{icon:Tn().divIcon({className:"incident-keyboard-opener",html:h,iconSize:[44,44],iconAnchor:[22,22]}),zIndexOffset:-500,interactive:!1,alt:"",autoPanOnFocus:!1}).addTo(this._map);Js(this._map,c);const d=c.getElement();if(d){d.setAttribute("aria-label",n?`${e.headline}, ${o}, afficher les détails de l’alerte`:`${e.headline}, ${o}, show warning details`),this.onPick||(d.setAttribute("aria-haspopup","dialog"),d.setAttribute("aria-expanded","false")),d.setAttribute(us,`${n?"Sélection au clavier : ":"Keyboard selection: "}${e.headline}`),d.addEventListener("focus",()=>this.onOpenerFocus?.(t)),d.addEventListener("blur",()=>this.onOpenerFocus?.(void 0));const i=()=>{if(this.onPick)return this.onPick(t);const e=()=>{this.openPolygonPopup(t)};this.onKeyboardOpen?this.onKeyboardOpen(()=>this._openers.get(t)?.marker.getElement(),e):e()};d.addEventListener("click",t=>{t.stopPropagation(),i()}),d.addEventListener("keydown",t=>{t.isComposing||"Enter"!==t.key&&" "!==t.key||(t.preventDefault(),t.stopPropagation(),i())})}return c}_setOpenerExpanded(t,e){this._openers.get(t)?.marker.getElement()?.setAttribute("aria-expanded",String(e))}_hashIncident(t){return`${t.alert_level}|${t.headline}|${t.alert_text}|${t.last_updated}|${this._hass?.locale?.language??""}|${this._hass?.locale?.number_format??""}|${this._hass?.locale?.date_format??""}|${this._hass?.locale?.time_format??""}|${this._hass?.locale?.time_zone??""}|${this._hass?.config?.time_zone??""}`}_animationsEnabled(){return this._config.animations_enabled??true}_getAnimationDuration(){return(this._config.animation_duration??ls)/1e3+"s"}_geometryTransitionsEnabled(){return this._config.geometry_transitions??true}_getTransitionDurationMs(){return this._config.transition_duration??500}_hashGeometry(t){return JSON.stringify(t.coordinates)}_hasGeometryChanged(t,e){const i=this._previousGeometries.get(t);return!!i&&this._hashGeometry(i)!==this._hashGeometry(e)}_interpolateCoordinates(t,e,i){const n=Math.max(t.length,e.length),o=this._resampleCoordinates(t,n),s=this._resampleCoordinates(e,n);return o.map((t,e)=>{const n=s[e];return[t[0]+(n[0]-t[0])*i,t[1]+(n[1]-t[1])*i]})}_resampleCoordinates(t,e){if(0===t.length)return[];if(t.length===e)return t;if(1===t.length)return Array(e).fill(t[0]);const i=[],n=t.length-1;for(let o=0;o<e;o++){const s=o/(e-1)*n,r=Math.floor(s),a=s-r;if(r>=n)i.push(t[n]);else{const e=t[r],n=t[r+1];i.push([e[0]+(n[0]-e[0])*a,e[1]+(n[1]-e[1])*a])}}return i}_interpolateGeometry(t,e,i){if(t.type!==e.type)return i<.5?t:e;if("Polygon"===t.type&&"Polygon"===e.type){const n=t.coordinates,o=e.coordinates,s=Math.max(n.length,o.length),r=[];for(let t=0;t<s;t++){r.push(this._interpolateCoordinates(n[t]||n[0]||[],o[t]||o[0]||[],i))}return{type:"Polygon",coordinates:r}}if("MultiPolygon"===t.type&&"MultiPolygon"===e.type){const n=t.coordinates,o=e.coordinates,s=Math.max(n.length,o.length),r=[];for(let t=0;t<s;t++){const e=n[t]||n[0]||[[]],s=o[t]||o[0]||[[]],a=Math.max(e.length,s.length),l=[];for(let t=0;t<a;t++){l.push(this._interpolateCoordinates(e[t]||e[0]||[],s[t]||s[0]||[],i))}r.push(l)}return{type:"MultiPolygon",coordinates:r}}return i<.5?t:e}_animateGeometryTransition(t,e,i,n,o){const s=this._activeTransitions.get(t);s&&cancelAnimationFrame(s);const r=this._getTransitionDurationMs(),a=performance.now(),l=this._layers.get(t);if(!l)return;const h=s=>{const c=s-a,d=Sa(),p=d?1:Math.min(c/r,1),u=1-Math.pow(1-p,3),m=d?n:this._interpolateGeometry(i,n,u),f=tl(e,m);try{l.clearLayers(),l.addData(f),l.setStyle(o)}catch(e){return console.error("ABC Emergency Map: Error animating GeoJSON layer:",e),this._removeIncidentPolygon(t),void this._syncAreaLevels()}if(p<1){const e=requestAnimationFrame(h);this._activeTransitions.set(t,e)}else this._activeTransitions.delete(t),this._previousGeometries.set(t,n),this._syncAreaLevels()},c=requestAnimationFrame(h);this._activeTransitions.set(t,c)}setPolygonsEnabled(t){if(this._polygonsEnabled=t,!t)for(const t of[...this._layers.keys()])this._removeIncidentPolygon(t)}updateConfig(t){this._config=t}updatePolygonsForEntities(t,e){this._updatePolygons(t,e),this._syncOpeners(),this._syncAreaLevels()}_syncAreaLevels(){this._areaLevels.update([...this._layers].flatMap(([t,e])=>{const i=this._previousGeometries.get(t),n=this._incidents.get(t);return i&&n?[{id:t,title:n.headline,level:n.alert_level,geometry:i,layer:e}]:[]}),Ps(this._hass?.locale))}_updatePolygons(t,e){this._hass=t;const i=new Set(e);if(!this._polygonsEnabled)return;for(const t of[...this._layers.keys()])i.has(t)||(this._removeIncidentPolygon(t),this._incidents.delete(t));const n=[];for(const i of e){const e=t.states[i],o=e&&Br(e.attributes);if(!e||!o){this._removeIncidentPolygon(i);continue}const s=Qa(i,e);if(!s){this._removeIncidentPolygon(i);continue}const r=!this._knownEntityIds.has(i),a=this._hashIncident(s),l=this._incidentHashes.get(i),h=!r&&l!==a;this._incidents.set(i,s),this._incidentHashes.set(i,a),this._knownEntityIds.add(i),n.push({entityId:i,entity:e,incident:s,geometry:o,isNew:r,isUpdated:h})}n.sort((t,e)=>il(t.incident.alert_level)-il(e.incident.alert_level));const o=t=>!this._layers.has(t.entityId)||t.isNew||t.isUpdated||this._hasGeometryChanged(t.entityId,t.geometry);if(!n.some(o))return;const s=new Map;for(const t of n){if(!o(t))continue;const e=this._layers.get(t.entityId);if(e){const i=this._openPopupLatLng(e);i&&s.set(t.entityId,i),e.remove(),this._layers.delete(t.entityId)}}for(const t of n)o(t)&&this._updatePolygonLayer(t.entityId,t.incident,t.geometry,t.isNew,t.isUpdated);for(const[t,e]of s){const i=this._layers.get(t);i&&this._reopenPopup(i,e)}for(const t of n){const e=this._layers.get(t.entityId);e?.bringToFront?.()}}_openPopupLatLng(t){let e=null;return t.eachLayer?.(t=>{!e&&t.isPopupOpen?.()&&(e=t.getPopup?.()?.getLatLng?.()??null)}),e}_reopenPopup(t,e){this._reopening=!0;try{t.eachLayer?.(t=>{t.openPopup?.(e)})}finally{this._reopening=!1}}_removeIncidentPolygon(t){const e=this._layers.get(t);e&&(e.remove(),this._layers.delete(t));const i=this._activeTransitions.get(t);void 0!==i&&(cancelAnimationFrame(i),this._activeTransitions.delete(t)),this._previousGeometries.delete(t),this._incidentHashes.delete(t)}_updatePolygonLayer(t,e,i,n=!1,o=!1){const s=this._layers.get(t),r=tl(e,i),a=function(t,e){const i=rs(t,e);return{color:i,weight:2,opacity:.8,fillColor:i,fillOpacity:.35}}(e.alert_level,this._config),l=this._hasGeometryChanged(t,i),h=this._previousGeometries.get(t);if(s)if(l&&h&&this._geometryTransitionsEnabled()&&!Sa()&&"Point"!==i.type)this._animateGeometryTransition(t,e,h,i,a),o&&this._applyAnimation(s,e,"updated");else{try{s.clearLayers(),s.addData(r),s.setStyle(a)}catch(e){return console.error("ABC Emergency Map: Error updating GeoJSON layer:",e),void this._removeIncidentPolygon(t)}this._previousGeometries.set(t,i),o&&this._applyAnimation(s,e,"updated")}else try{const o=Tn().geoJSON(r,{style:()=>a,onEachFeature:(t,i)=>{this._bindPopup(i,e)}}).addTo(this._map);this._layers.set(t,o),this._previousGeometries.set(t,i),n&&this._applyAnimation(o,e,"new")}catch(e){console.error("ABC Emergency Map: Error creating GeoJSON layer:",e),this._removeIncidentPolygon(t)}if("extreme"===e.alert_level){const i=this._layers.get(t);i&&this._applyAnimation(i,e,"extreme")}}_bindPopup(t,e){if(this.onPick)return this._sourceIds.set(t,e.id),void t.on?.("click",t=>this.onPick?.(e.id,t.latlng));const i=Zs(e.id,e.headline,e.details??{alert_level:e.alert_level,event_type:e.event_type,alert_text:e.alert_text,external_link:e.external_link},this._config,this._hass?.locale,this._hass?.config?.time_zone);this._sourceIds.set(t,e.id),t.on?.("popupopen",()=>{this._setOpenerExpanded(e.id,!0),this.selectAreaLevel(e.id)}),t.on?.("popupclose",()=>{this._setOpenerExpanded(e.id,!1),this.selectAreaLevel()}),t.on?.("popupopen",e=>{Is(e.popup.getElement?.(),this._hass?.locale),Rs(e.popup.getElement?.());const i=this._map;if(this._reopening&&Us(i))return;js(i,e.popup);const n=t.getBounds?.();!this._reopening&&function(t,e,i){const n=t,o=e.getElement?.(),s=n.getContainer?.();if(!(i&&o&&s&&e.setLatLng))return!1;if(!n.latLngToContainerPoint||!n.containerPointToLatLng||!Us(n))return!1;const r=n.getSize(),a=n.latLngToContainerPoint({lat:i.getNorth(),lng:i.getWest()}),l=n.latLngToContainerPoint({lat:i.getSouth(),lng:i.getEast()}),h=l.x-a.x,c=l.y-a.y;if(h>r.x-16||c>r.y)return!1;const d=s.getBoundingClientRect(),p=o.getBoundingClientRect(),u=p.right-p.left,m=p.bottom-p.top,f=r.x-8-u/2,_=s.querySelector?.(".fit-control"),g=_?_.getBoundingClientRect().right-d.left:67,v=Math.min(g+Ds+u/2,f),y=(a.x+l.x)/2,b=8+h/2,x=r.x-8-h/2;let w=Xa(y,b,x);const k=Xa(w,v,f);Math.abs(k-w)>h/2&&(w=Xa(k,b,x));let C=Ds;const M=s.parentElement?.querySelector?.(".badge-top-right");if(M){const t=M.getBoundingClientRect();t.left-d.left<k+u/2&&(C=Math.max(C,t.bottom-d.top+8))}const L=s.querySelector?.(".leaflet-control-attribution"),S=(L?L.getBoundingClientRect().top-d.top:r.y-14)-8,T=s.querySelector?.(".fit-control");if(T){const t=T.getBoundingClientRect(),e=d.left+k-u/2;e<t.right+Ds&&e+u>t.left&&(C=Math.max(C,t.bottom-d.top+Ds))}const A=C+m+13;if(A>=S)return!1;const P=Math.min(110,c,S-A),E=Xa(l.y,A+P,S),z=y-w,$=l.y-E,I=n.containerPointToLatLng([k+z,E-P+$]);return 0===z&&0===$||n.panBy([z,$],{animate:!1}),e.setLatLng(I),!0}(i,e.popup,n)||this._clearControlColumn(e.popup,this._reopening)}),t.bindPopup(i,{maxWidth:260,minWidth:200,className:"incident-popup-container",...Ws(this._map)})}_clearControlColumn(t,e){Vs(this._map,t,{minimal:e})}_applyAnimation(t,e,i){this._animationsEnabled()&&t.eachLayer(t=>{const n=t.getElement?.();n&&this._applyAnimationToElement(n,e,i)})}_applyAnimationToElement(t,e,i){const n=rs(e.alert_level,this._config);switch(t.style.setProperty("--incident-glow-color",`${n}80`),t.style.setProperty("--incident-animation-duration",this._getAnimationDuration()),t.classList.remove("incident-layer-new","incident-layer-updated","incident-layer-extreme"),i){case"new":t.classList.add("incident-layer-new");break;case"updated":t.classList.add("incident-layer-updated");break;case"extreme":t.classList.add("incident-layer-extreme")}}getAreaBounds(){return[...this._layers.values()].map(t=>t.getBounds()).filter(t=>t.isValid())}getPolygonBounds(t=()=>!0){if(0===this._layers.size)return null;let e=null;for(const[i,n]of this._layers){if(!t(i))continue;const o=n.getBounds();o.isValid()&&(e=e?Tn().latLngBounds(e.getSouthWest(),e.getNorthEast()).extend(o):o)}return e}getIncidentPositions(){const t=[];for(const e of this._incidents.values())t.push([e.latitude,e.longitude]);return t}get polygonCount(){return this._layers.size}selectAreaLevel(t){this._areaLevels.select(t)}openPolygonPopup(t){const e=this._layers.get(t);if(!e)return!1;let i=!1;return e.eachLayer?.(t=>{t.openPopup?.(),i||=t.isPopupOpen?.()??!1}),i}isPolygonDrawn(t){return this._layers.has(t)}get incidentCount(){return this._incidents.size}clear(){this._areaLevels.clear();for(const t of this._activeTransitions.values())cancelAnimationFrame(t);this._activeTransitions.clear();for(const t of this._layers.values())t.remove();this._layers.clear();for(const t of this._openers.values())t.marker.remove();this._openers.clear(),this._incidents.clear(),this._incidentHashes.clear(),this._knownEntityIds.clear(),this._previousGeometries.clear()}destroy(){this.clear(),this._areaLevels.destroy()}}class ol{constructor(t=Date.now){this._now=t,this._hasBaseline=!1,this._known=new Set,this._firstSeen=new Map}update(t){const e=new Set(t),i=this._now();if(this._hasBaseline)for(const t of e)this._known.has(t)||(this._known.add(t),this._firstSeen.set(t,i));else this._hasBaseline=!0,this._known=e;let n=0;for(const t of e){const e=this._firstSeen.get(t);void 0!==e&&i-e<=3e5&&n++}return{count:e.size,newCount:n}}}const sl=["top-left","top-right","bottom-left","bottom-right"];function rl(t){const e=t.attributes,{agency:i,external_link:n}=Os(t),o=Br(e);return JSON.stringify([e.updated,e.alert_level,e.alert_text,e.headline,e.event_type,e.status,i,n,e.friendly_name,o?.type,o?.coordinates,e.latitude,e.longitude])}class al{constructor(){this.active=new Map}update(t,e,i){this.expire(e);const n=new Map;for(const o of t){const t=o.entity_id,s=rl(o);n.set(t,s);const r=this._previous?.get(t);if(this._previous&&r!==s&&i>0){this.active.set(t,{kind:void 0===r?"new":"updated",until:e+i,name:String(o.attributes.headline||o.attributes.friendly_name||t)})}}for(const t of this.active.keys())n.has(t)||this.active.delete(t);this._previous=n}expire(t){for(const[e,i]of this.active)i.until<=t&&this.active.delete(e)}}function ll(t,e){return!e.some(e=>t.right+3>e.left&&t.left-3<e.right&&t.bottom+3>e.top&&t.top-3<e.bottom)}function hl(t,e,i,n){const o="MultiPolygon"===t.type?t.coordinates:"Polygon"===t.type?[t.coordinates]:[];let s=8192,r=64;for(const t of o.slice(0,32)){let o=1/0,a=-1/0;const l=[];for(const e of t){if(s-=e.length+1,s<0)return;const t=e.map(([t,e])=>i(e,t));if(l.push(t),1===l.length)for(const e of t)o=Math.min(o,e.y),a=Math.max(a,e.y)}if(o=Math.max(o,e.top),a=Math.min(a,e.bottom),!(o>=a))for(const t of[.5,.25,.75,.125,.875,.05,.95]){const i=o+t*(a-o),s=[];for(const t of l)for(let e=0,n=t.length-1;e<t.length;n=e++){const o=t[n],r=t[e];o.y>i!=r.y>i&&s.push(o.x+(i-o.y)*(r.x-o.x)/(r.y-o.y))}s.sort((t,e)=>t-e);for(let t=1;t<s.length;t+=2){const o=Math.max(e.left,s[t-1]),a=Math.min(e.right,s[t]);if(!(o>=a))for(const t of[.5,.25,.75]){const e=o+(a-o)*t;if(n(e,i))return[e,i];if(0===--r)return}}}}}const cl=(t,e)=>"new"===t?e?"Nouveau":"New":e?"Mis à jour":"Updated";let dl=0;class pl{constructor(t,e,i){this._map=t,this._container=e,this._targets=i,this._tracker=new al,this._host=document.createElement("div"),this._media=window.matchMedia?.("(prefers-reduced-motion: reduce)"),this._described=new Map,this._animationsOff=!1,this._queue=()=>{void 0===this._frame&&(this._tracker.active.size||this._host.firstChild)&&(this._frame=window.requestAnimationFrame(()=>{this._frame=void 0,this._draw()}))},this._host.className="incident-change-overlay",e.appendChild(this._host),t.on("move zoom resize popupopen popupclose",this._queue),e.addEventListener("focusin",this._queue),e.addEventListener("focusout",this._queue),e.addEventListener("abc-area-level-layout",this._queue),this._media?.addEventListener?.("change",this._queue)}update(t,e,i){this._locale=i,this._animationsOff=!1===e.animations_enabled;const n=e.animation_duration??ls;this._tracker.update(t,Date.now(),Number.isFinite(n)?n:ls),this._scheduleExpiry(),this._queue()}_scheduleExpiry(){window.clearTimeout(this._expiry);let t=1/0;for(const e of this._tracker.active.values())t=Math.min(t,e.until);t<1/0&&(this._expiry=window.setTimeout(()=>{this._tracker.expire(Date.now()),this._scheduleExpiry(),this._queue()},Math.min(2147483647,Math.max(0,t-Date.now()))))}_syncDescriptions(t){for(const[e,i]of this._described){if(t.has(e))continue;const n=(e.getAttribute("aria-describedby")??"").split(/\s+/).filter(t=>t&&t!==i);n.length?e.setAttribute("aria-describedby",n.join(" ")):e.removeAttribute("aria-describedby"),this._host.querySelector(`#${i}`)?.remove(),this._described.delete(e)}for(const[e,i]of t){const t=this._described.get(e),n=[...i].join("; "),o=t&&this._host.querySelector(`#${t}`);if(o){o.textContent!==n&&(o.textContent=n);continue}const s=document.createElement("span");s.id="incident-change-description-"+ ++dl,s.hidden=!0,s.textContent=n,this._host.append(s);const r=e.getAttribute("aria-describedby");e.setAttribute("aria-describedby",r?`${r} ${s.id}`:s.id),this._described.set(e,s.id)}}_draw(){for(const t of this._host.querySelectorAll(".incident-change-chip"))t.remove();if(this._tracker.expire(Date.now()),!this._animationsOff&&!this._media?.matches||!this._tracker.active.size)return void this._syncDescriptions(new Map);const t=this._container,e=t.getBoundingClientRect(),i=Array.from(t.querySelectorAll(".leaflet-control, .leaflet-popup, .leaflet-tooltip, .entity-marker:not(.zoom-hidden), .group-spot, .area-level-badge, .incident-keyboard-opener:focus, .leaflet-marker-icon:not(.incident-keyboard-opener):not(.group-target-icon):not(.entity-marker)"),t=>t.getBoundingClientRect()).filter(t=>t.width&&t.height),n=new Map;for(const[o,s]of this._tracker.active){const r=Ps(this._locale),a=cl(s.kind,r);for(const r of this._targets(o)){if(!r.anchor.isConnected)continue;let l=n.get(r.opener);if(l||n.set(r.opener,l=new Set),l.add(`${s.name}: ${a}`),r.geometry){const e=t.querySelector(`.area-level-badge[data-area-level="${CSS.escape(o)}"]`);e&&n.set(e,l)}const h=r.anchor.getBoundingClientRect(),c=(h.left+h.right)/2,d=(h.top+h.bottom)/2;if(!r.geometry&&(c<e.left||c>e.right||d<e.top||d>e.bottom))continue;const p=document.createElement("span");p.className="incident-change-chip",p.dataset.change=s.kind,p.setAttribute("aria-hidden","true"),p.textContent=`${"new"===s.kind?"+":"↻"} ${a}`,this._host.append(p);const{width:u,height:m}=p.getBoundingClientRect(),f=4,_=(t,n)=>{const o={left:t,top:n,right:t+u,bottom:n+m};return t>=e.left+f&&n>=e.top+f&&o.right<=e.right-f&&o.bottom<=e.bottom-f&&ll(o,i)};let g=r.geometry?void 0:[[h.right-3,h.top-m-f],[h.left-u+3,h.top-m-f],[c-u/2,h.bottom+f],[c-u/2,h.top-m-f]].find(([t,e])=>_(t,e));if(r.geometry){const t=hl(r.geometry,e,(t,i)=>{const n=this._map.latLngToContainerPoint([t,i]);return{x:n.x+e.left,y:n.y+e.top}},(t,e)=>_(t-u/2,e-m/2));t&&(g=[t[0]-u/2,t[1]-m/2])}if(g){const[t,n]=g;Object.assign(p.style,{left:t-e.left+"px",top:n-e.top+"px"}),i.push({left:t,top:n,right:t+u,bottom:n+m})}else p.remove()}}this._syncDescriptions(n)}destroy(){this._map.off("move zoom resize popupopen popupclose",this._queue),this._container.removeEventListener("focusin",this._queue),this._container.removeEventListener("focusout",this._queue),this._container.removeEventListener("abc-area-level-layout",this._queue),this._media?.removeEventListener?.("change",this._queue),window.clearTimeout(this._expiry),void 0!==this._frame&&window.cancelAnimationFrame(this._frame),this._syncDescriptions(new Map),this._host.remove()}}const ul=24,ml={extreme:4,severe:3,moderate:2,minor:1},fl=t=>ml[t]??0;function _l(t){return[...t].sort((t,e)=>Number(e.warning)-Number(t.warning)||fl(e.level)-fl(t.level)||t.name.localeCompare(e.name)||t.id.localeCompare(e.id))}function gl(t){const e=_l(t.filter(t=>fl(t.level)>0))[0];return e?.level}function vl(t,e,i){let n=!1;for(let o=0,s=i.length-1;o<i.length;s=o++){const[r,a]=i[o],[l,h]=i[s];a>t!=h>t&&e<(l-r)*(t-a)/(h-a)+r&&(n=!n)}return n}function yl(t,e,i){const n=i,o=i=>!!i[0]&&vl(t,e,i[0])&&!i.slice(1).some(i=>vl(t,e,i));switch(n?.type){case"Polygon":return o(n.coordinates);case"MultiPolygon":return n.coordinates.some(o);case"GeometryCollection":return(n.geometries??[]).some(i=>yl(t,e,i));case"Feature":return yl(t,e,n.geometry);case"FeatureCollection":return(n.features??[]).some(i=>yl(t,e,i));default:return!1}}class bl{constructor(t){this._host=t,this._items=[],this._places=[],this._context={config:{},markers:new Set},this._letters=new Map,this._rail=new Map,this._targets=new Map,this._clusters=[],this._hidden=[],this._links=[],this._rings=[],this._stack=[],this._panelView="",this._panelContext="",this._panelSignature="",this._markersVisible=!0,this._fr=!1,this._onMove=()=>this._layout(),this._onKey=t=>{const e=t;"Escape"!==e.key||e.defaultPrevented||Qs(e)||!this._view||(e.preventDefault(),e.stopPropagation(),this.close())},this._onHandoffResize=t=>{t.target.closest?.(".group-panel")&&queueMicrotask(()=>{const t=this._host.root.activeElement;t?.closest(".group-panel")&&this._reveal(t)})};const{map:e,root:i}=t;for(const[t,i]of[["abcGroupLinks","390"],["abcGroupHighlight","450"]]){const n=e.getPane(t)??e.createPane(t);n.style.zIndex=i,n.style.pointerEvents="none"}e.on("zoomend moveend resize",this._onMove),i.addEventListener("keydown",this._onKey),i.addEventListener(Xs,this._onHandoffResize)}captureFocus(){this._pending=this._focusState()}update(t,e){const i=this._pending??this._focusState();this._pending=void 0,this._resume=void 0,this._context=e,this._fr=Ps(e.locale);const n=t.map(t=>({id:t.entityId,name:t.name,lat:t.latitude,lng:t.longitude,warning:"geo_location"===t.domain,level:"geo_location"===t.domain?t.incidentDetails?.alert_level??"unknown":"unknown",data:t})),o=this._items.filter(t=>!n.some(e=>e.id===t.id));this._items=n,this._places=function(t){const e=new Map;for(const i of _l(t)){const t=i.warning?`${i.lat},${i.lng}`:i.id,n=e.get(t);n?n.items.push(i):e.set(t,{key:t,warning:i.warning,lat:i.lat,lng:i.lng,items:[i]})}return[...e.values()]}(n);const s=n.map(t=>`${t.id}:${t.level}`).sort().join("|");let r=!1;this._view&&(r=!this._repairView()),this._layout(),this._drawPanel(),this._restoreFocus(i),void 0!==this._signature&&this._signature!==s&&this._announce(o,r),this._signature=s}openItem(t,e){return!!this._items.some(e=>e.id===t)&&(this._open({kind:"item",id:t},e),!0)}openAreas(t,e){const i=_l(this._items.filter(e=>t.includes(e.id))).map(t=>t.id);i.length>1?this._open({kind:"areas",ids:i},e):1===i.length&&this._open({kind:"item",id:i[0]},e)}highlightArea(t){this._hot=t?{ids:[t],keys:[]}:void 0,this._paint()}refreshConnectors(){this._paint()}get isOpen(){return!!this._view}changeTarget(t){const e=this._places.find(e=>e.items.some(e=>e.id===t));if(!e)return;const i=this._clusters.find(t=>t.keys.includes(e.key)),n=i&&this._targets.get(i.keys.join("|"))?.button;if(!n)return;const o=Array.from(n.children).find(t=>t instanceof HTMLElement&&t.dataset.glyph===e.key);return o?{anchor:o,opener:n}:void 0}setMarkersVisible(t){this._markersVisible!==t&&(this._markersVisible=t,this._layout())}close(){if(!this._view)return;const t=this._origin;this._view=void 0,this._stack=[],this._hot=void 0,this._drawPanel(),this._paint();const e=t?.();this._reveal(e?.isConnected?e:this._neighbour(0))}destroy(){const{map:t,root:e}=this._host;t.off("zoomend moveend resize",this._onMove),e.removeEventListener("keydown",this._onKey),e.removeEventListener(Xs,this._onHandoffResize);for(const{marker:t}of this._targets.values())t.remove();for(const t of[...this._links,...this._rings])t.remove();this._targets.clear(),this._links=[],this._rings=[],this._rail.clear(),this._view=void 0;for(const t of[".group-rail-top",".group-rail-bottom",".group-panel"])this._el(t)?.replaceChildren();const i=this._el(".group-connectors");i?.replaceChildren()}_t(t,e){return Ps(this._context.locale)?e:t}_level(t){return Ns(t,Ps(this._context.locale))}_highest(t){const e=gl(t);return e?this._level(e):this._t("none","aucun")}_placeTitle(t){return t.items.length>1?this._t(`${t.items.length} warnings`,`${t.items.length} alertes`):t.warning?this._level(t.items[0].level):t.items[0].name}_symbolLevel(t){return"extreme"===t||"severe"===t||"moderate"===t||"minor"===t?t:"unknown"}_symbolInk(t){return Ko(t,"#212121")}_describe(t){if(t.items.length>1)return this._t(`${t.items.length} warnings, highest known level ${this._highest(t.items)}`,`${t.items.length} alertes, niveau connu le plus élevé ${this._highest(t.items)}`);const e=t.items[0];return e.warning?`${this._level(e.level)}, ${e.name}`:`${e.name}, ${this._t("not a warning","pas une alerte")}`}_direction(t){const{map:e}=this._host,i=e.latLngToContainerPoint([t.lat,t.lng]),n=e.getSize();return[i.y<12?this._t("north","nord"):i.y>n.y-12?this._t("south","sud"):"",i.x<12?this._t("west","ouest"):i.x>n.x-12?this._t("east","est"):""].filter(Boolean).join("-")}_offMap(t){const e=this._direction(t);return e?this._t(`Off map: ${e}`,`Hors carte : ${e}`):""}_letter(t){let e=this._letters.get(t.key);if(!e){const i=[...this._letters.values()].filter(e=>/^[A-Z]+$/.test(e)===t.warning).length;e=t.warning?(i<26?"":String.fromCharCode(64+Math.floor(i/26)))+String.fromCharCode(65+i%26):`P${i+1}`,this._letters.set(t.key,e)}return e}_nearby(t){return this._items.filter(e=>!e.warning&&this._host.map.distance([e.lat,e.lng],[t.lat,t.lng])<500)}_el(t){return this._host.root.querySelector(t)}_button(t,e,i,n){const o=document.createElement("button");return o.type="button",o.className=t,this._fill(o,e,i,n),o}_fill(t,e,i,n){const o=`${n}|${e}|${i.join("|")}`;t.dataset.sig!==o&&(t.dataset.sig=o,t.style.borderLeftColor=n?ss(n,this._context.config):"",t.replaceChildren(...[e,...i].map((t,e)=>{const i=document.createElement("span");return i.textContent=t,0===e&&(i.className="group-title"),i})))}_reveal(t){if(!t)return;t.focus({preventScroll:!0});const e=t.closest(".group-panel");if(e){const i=e.getBoundingClientRect(),{top:n,bottom:o}=t.getBoundingClientRect(),s=e.querySelector(".map-handoff-footer"),r=s&&!s.contains(t)?Math.min(i.bottom,(s.getBoundingClientRect().top||i.bottom)-6):i.bottom;n<i.top?e.scrollTop+=n-i.top:o>r&&(e.scrollTop+=Math.min(o-r,n-i.top))}const i=t.getBoundingClientRect(),n=parseFloat(getComputedStyle(t).scrollMarginTop)||0;i.height&&(i.top<n||i.bottom>window.innerHeight)&&t.scrollIntoView?.({block:"nearest"})}_railButtons(){return[...this._host.root.querySelectorAll(".group-rail button")]}_neighbour(t){const e=this._railButtons();return e[Math.min(Math.max(t,0),e.length-1)]??this._el("#map")}_layout(){const t=this._host.root.activeElement,e=t?.dataset.cluster?.split("|");if(this._drawRails(),this._drawTargets(),this._paint(),t&&!t.isConnected&&e){const t=this._clusters.find(t=>t.keys.some(t=>e.includes(t)));this._reveal(t?this._targets.get(t.keys.join("|"))?.button:this._neighbour(0))}else t?.isConnected&&this._host.root.activeElement!==t&&t.focus({preventScroll:!0})}_railButton(t){let e=this._rail.get(t);if(!e){e=this._button("group-control","",[],""),e.dataset.key=t;const i=e;e.addEventListener("click",()=>{const e=()=>this._rail.get(t);this._open("more"===t?{kind:"choose",keys:[...this._hidden],more:!0}:this._viewForPlace(t),e)});const n=()=>"more"===t?this._hidden:[t];e.addEventListener("focus",()=>this._focusPlaces(i,n())),e.addEventListener("blur",()=>this._focusPlaces(i,void 0)),this._rail.set(t,e)}return e}_focusPlaces(t,e){e&&!t.matches(":focus-visible")||(this._hot=e?{keys:e,ids:this._places.filter(t=>e.includes(t.key)).flatMap(t=>t.items.map(t=>t.id))}:void 0,this._paint())}_setRail(t,e){e.forEach((e,i)=>{if(t.children[i]!==e){const n=this._host.root.activeElement===e;t.insertBefore(e,t.children[i]??null),n&&e.focus({preventScroll:!0})}}),[...t.children].slice(e.length).forEach(t=>t.remove())}_drawRails(){const t=this._el(".group-rail-top"),e=this._el(".group-rail-bottom");if(!t||!e)return;const i=this._places.filter(t=>t.warning),n=Math.max(2,Math.floor(this._host.map.getSize().x/120));let o=i,s=[];if(i.length>n){const t=t=>(this._direction(t)?0:1e3)+10*t.items.length+fl(t.items[0].level),e=[...i].sort((e,i)=>t(i)-t(e));o=e.slice(0,n-1),s=e.slice(n-1)}i.forEach(t=>this._letter(t)),this._hidden=s.map(t=>t.key);const r=t=>this._host.map.latLngToContainerPoint([t.lat,t.lng]).x,a=[...o].sort((t,e)=>r(t)-r(e)).map(t=>{const e=this._railButton(t.key),i=t.items.length>1?[this._t(`Highest known: ${this._highest(t.items)}`,`Plus élevé connu : ${this._highest(t.items)}`)]:[t.items[0].name],n=this._offMap(t);return n&&i.push(n),this._fill(e,`${this._letter(t)} · ${this._placeTitle(t)}`,i,t.items[0].level),e.dataset.level=this._symbolLevel(t.items[0].level),e.classList.add("group-warning-control"),e.querySelector("svg")||e.prepend(Qo(t.items[0].level,14)),e.setAttribute("aria-label",`${this._t("Location","Lieu")} ${this._letter(t)}${this._fr?" :":":"} ${this._describe(t)}${n?`. ${n}`:""}`),e});if(s.length){const t=s.flatMap(t=>t.items),e=this._railButton("more"),i=this._t(`+${s.length} more places`,`+${s.length} autres lieux`),n=this._t(`Highest known: ${this._highest(t)}`,`Plus élevé connu : ${this._highest(t)}`);this._fill(e,i,[n],gl(t)??"unknown"),e.setAttribute("aria-label",`${i}. ${n}`),a.push(e)}const l=this._places.filter(t=>!t.warning).map(t=>{const e=this._railButton(t.key),n=i.map(e=>({w:e,d:this._host.map.distance([t.lat,t.lng],[e.lat,e.lng])})).sort((t,e)=>t.d-e.d)[0],o=[];n&&n.d<500&&o.push(this._t(`${Math.round(n.d)} m from ${this._letter(n.w)}`,`à ${Math.round(n.d)} m de ${this._letter(n.w)}`));const s=this._offMap(t);return s&&o.push(s),this._fill(e,`${this._letter(t)} · ${t.items[0].name}`,o,""),e.dataset.level="person",e.classList.add("group-person"),e.setAttribute("aria-label",[this._describe(t),...o].join(". ")),e});this._setRail(t,a),this._setRail(e,l);for(const[t,e]of this._rail)e.isConnected||this._rail.delete(t)}_drawTargets(){const{map:t}=this._host,e=Tn(),i=this._markersVisible?this._places.filter(t=>!this._direction(t)).map(e=>{const i=t.latLngToContainerPoint([e.lat,e.lng]);return{key:e.key,x:i.x,y:i.y,kept:e.items.length>1||this._context.markers.has(e.items[0].id)}}):[];this._clusters=function(t,e=24){const i=e/2,n=[...t],o=[];for(;n.length;){const t=n.splice(0,1);for(let i=0;i<t.length;i++)for(let o=n.length-1;o>=0;o--)Math.abs(n[o].x-t[i].x)<e&&Math.abs(n[o].y-t[i].y)<e&&t.push(...n.splice(o,1));o.push({keys:t.map(t=>t.key).sort(),left:Math.min(...t.map(t=>t.x))-i,top:Math.min(...t.map(t=>t.y))-i,right:Math.max(...t.map(t=>t.x))+i,bottom:Math.max(...t.map(t=>t.y))+i})}return o}(i.filter(t=>t.kept||(t=>i.some(e=>e.kept&&Math.abs(t.x-e.x)<ul&&Math.abs(t.y-e.y)<ul))(t)));const n=new Set;for(const i of this._clusters){const o=i.keys.join("|");n.add(o);const s=i.keys.map(t=>this._places.find(e=>e.key===t)),r=i.right-i.left,a=i.bottom-i.top,l=t.containerPointToLatLng([(i.left+i.right)/2,(i.top+i.bottom)/2]);let h=this._targets.get(o);if(!h){const i=document.createElement("button");i.type="button",i.className="group-target",i.dataset.cluster=o;const n=document.createElement("div");n.appendChild(i);const s=e.marker(l,{keyboard:!1,interactive:!1,icon:e.divIcon({className:"group-target-icon",html:n,iconSize:[r,a],iconAnchor:[r/2,a/2]})}).addTo(t);e.DomEvent.disableClickPropagation(i),i.addEventListener("click",()=>{const t=i.dataset.cluster.split("|");this._open(t.length>1?{kind:"choose",keys:t}:this._viewForPlace(t[0]),()=>{const e=this._clusters.find(e=>e.keys.some(e=>t.includes(e)));return e?this._targets.get(e.keys.join("|"))?.button:void 0})}),i.addEventListener("focus",()=>this._focusPlaces(i,o.split("|"))),i.addEventListener("blur",()=>this._focusPlaces(i,void 0)),h={marker:s,button:i},this._targets.set(o,h)}h.marker.setLatLng(l);const c=h.button.parentElement?.parentElement;c&&Object.assign(c.style,{width:`${r}px`,height:`${a}px`,marginLeft:-r/2+"px",marginTop:-a/2+"px"});const d=s.map(e=>({place:e,point:t.latLngToContainerPoint([e.lat,e.lng])})),p=d.filter(({place:t})=>t.warning).map(t=>({...t,rank:fl(t.place.items[0].level)})).sort((t,e)=>e.rank-t.rank||t.place.key.localeCompare(e.place.key)),u=new Set,m=[];for(const t of p){m.some(({point:e})=>Math.abs(e.x-t.point.x)<ul&&Math.abs(e.y-t.point.y)<ul)?u.add(t.place.key):m.push(t)}h.button.replaceChildren(...d.map(({place:t,point:e})=>{const n=document.createElement("span");if(n.className="group-spot "+(t.warning?"group-warning":"group-person"),n.dataset.glyph=t.key,n.style.left=e.x-i.left+"px",n.style.top=e.y-i.top+"px",t.warning){const e=gl(t.items)??t.items[0].level;n.dataset.level=this._symbolLevel(e);const i=rs(e,this._context.config),o=this._symbolInk(i);n.style.setProperty("--group-fill",i),n.style.setProperty("--group-ink",o),n.style.setProperty("--group-edge",o),u.has(t.key)?n.classList.add("group-glyph-suppressed"):n.appendChild(Qo(e,14))}return n}));const f=s.every(t=>t.lat===s[0].lat&&t.lng===s[0].lng),_=1===s.length?"":f?this._t(`${s.length} items here: `,`${s.length} éléments ici : `):this._t(`${s.length} nearby items: `,`${s.length} éléments proches : `);h.button.setAttribute("aria-label",_+s.map(t=>this._describe(t)).join(this._t("; "," ; ")))}for(const[t,e]of this._targets)n.has(t)||(e.marker.remove(),this._targets.delete(t))}_viewKeys(){const t=this._view;if(!t)return[];if("place"===t.kind)return[t.key];if("choose"===t.kind)return t.keys;const e="item"===t.kind?[t.id]:t.ids;return this._places.filter(t=>t.items.some(t=>e.includes(t.id))).map(t=>t.key)}_paint(){for(const t of[...this._links,...this._rings])t.remove();this._links=[],this._rings=[];const{map:t}=this._host,e=Tn(),i=getComputedStyle(this._el("ha-card")??document.documentElement),n=(t,e)=>i.getPropertyValue(t).trim()||e,o=n("--ha-card-background",n("--card-background-color","#ffffff")),s=n("--primary-text-color","#111111"),r=this._hot?.ids??("item"===this._view?.kind?[this._view.id]:[]);for(const i of r){const s=this._host.geometry(i),r=this._items.find(t=>t.id===i);if(s&&r)for(const[i,a]of[[o,11],[n("--primary-color","#1a3fb0"),7],[ss(r.level,this._context.config),3]]){const n=e.geoJSON(s,{pane:"abcGroupHighlight",style:{fill:!1,color:i,weight:a,opacity:1,interactive:!1}});n.addTo(t),this._rings.push(n)}}const a=this._el(".group-connectors"),l=this._el("#map");if(!a||!l)return;const h=a.getBoundingClientRect(),c=l.getBoundingClientRect(),d=c.left+l.clientLeft,p=c.top+l.clientTop,u=this._hidden.length>0||this._clusters.some(t=>t.keys.filter(t=>this._places.find(e=>e.key===t)?.warning).length>1),m=this._hot?.keys??this._viewKeys(),f=[];for(const i of this._places){if(!this._markersVisible||this._direction(i)||u&&!m.includes(i.key))continue;const n=this._rail.get(this._hidden.includes(i.key)?"more":i.key);if(!n?.isConnected)continue;const r=n.getBoundingClientRect(),a=t.latLngToContainerPoint([i.lat,i.lng]),c=r.left+r.width/2-d,_=(i.warning?r.bottom:r.top)-p,g=i.warning?0:l.clientHeight,v=a.y===_?c:c+(a.x-c)*(g-_)/(a.y-_),y=i.warning?void 0:"5 3";for(const[n,r]of[[o,4],[s,1.5]]){const o=document.createElementNS("http://www.w3.org/2000/svg","path");o.setAttribute("d",`M${c+d-h.left} ${_+p-h.top}L${v+d-h.left} ${g+p-h.top}`),o.setAttribute("stroke",n),o.setAttribute("stroke-width",String(r)),y&&r<4&&o.setAttribute("stroke-dasharray",y),f.push(o);const s=e.polyline([t.containerPointToLatLng([v,g]),[i.lat,i.lng]],{pane:"abcGroupLinks",color:n,weight:r,opacity:1,dashArray:r<4?y:void 0,interactive:!1});s.addTo(t),this._links.push(s)}}a.replaceChildren(...f)}_viewForPlace(t){const e=this._places.find(e=>e.key===t);return!e||e.items.length>1?{kind:"place",key:t}:{kind:"item",id:e.items[0].id}}_itemRow(t,e=""){const i=t.warning?this._level(t.level):`${e}${t.name}`,n=t.warning?[[t.data.incidentDetails?.event_type,t.name].filter(Boolean).join(" — ")]:[this._t("Not a warning, not counted","Pas une alerte, non comptée")];return t.warning&&!this._host.geometry(t.id)&&n.push(this._t("No area drawn","Aucune zone tracée")),{f:`i:${t.id}`,level:t.warning?t.level:"",title:i,lines:n,go:{kind:"item",id:t.id},ids:[t.id]}}_rows(t){if("areas"===t.kind)return t.ids.flatMap(t=>this._items.filter(e=>e.id===t)).map(t=>this._itemRow(t));if("choose"===t.kind)return t.keys.flatMap(t=>this._places.filter(e=>e.key===t)).map(t=>{const e=1===t.items.length?this._itemRow(t.items[0]):{f:`k:${t.key}`,level:t.items[0].level,title:`${this._letter(t)} · ${this._placeTitle(t)}`,lines:[this._t(`Highest known: ${this._highest(t.items)}`,`Plus élevé connu : ${this._highest(t.items)}`)],go:{kind:"place",key:t.key},ids:t.items.map(t=>t.id)},i=this._offMap(t);return i?{...e,lines:[...e.lines,i]}:e});if("place"===t.kind){const e=this._places.find(e=>e.key===t.key);return e?[...e.items.map(t=>this._itemRow(t)),...this._nearby(e).map(t=>this._itemRow(t,this._t("Nearby: ","À proximité : ")))]:[]}return[]}_valid(t){return"item"===t.kind?this._items.some(e=>e.id===t.id):"place"===t.kind?!!this._places.find(e=>e.key===t.key):this._rows(t).length>0}_repairView(){if(this._view&&this._valid(this._view))return!0;let t=this._stack.pop();for(;t&&!this._valid(t.view);)t=this._stack.pop();return this._view=t?.view,this._resume=t,this._hot=void 0,!!t}_title(t){const e=this._rows(t).length;if("areas"===t.kind)return this._t(`${e} warning areas here`,`${e} zones d’alerte ici`);if("choose"===t.kind){if(t.more)return this._t(1===e?"1 more place":`${e} more places`,1===e?"1 autre lieu":`${e} autres lieux`);const i=this._places.filter(e=>t.keys.includes(e.key)),n=i.every(t=>t.lat===i[0].lat&&t.lng===i[0].lng);return n?this._t(1===e?"1 item here":`${e} items here`,1===e?"1 élément ici":`${e} éléments ici`):this._t(`${e} nearby items`,`${e} éléments proches`)}if("place"===t.kind){const e=this._places.find(e=>e.key===t.key);return`${this._letter(e)}${this._fr?" :":":"} ${1===e.items.length?this._t("1 warning at this location","1 alerte à cet endroit"):this._t(`${e.items.length} warnings at this location`,`${e.items.length} alertes à cet endroit`)}`}const i=this._items.find(e=>e.id===t.id);return i.warning?`${this._level(i.level)}${this._fr?" :":":"} ${i.name}`:i.name}_open(t,e){this._origin=e,this._stack=[],this._view=t,this._hot=void 0,this._drawPanel(),this._paint(),this._focusStart()}_focusStart(t){const e=this._el(".group-panel"),i=t?e?.querySelector(`[data-f="${CSS.escape(t)}"]`):void 0;this._reveal(i??e?.querySelector(".group-row")??e?.querySelector('[data-f="title"]'))}_back(){let t=this._stack.pop();for(;t&&!this._valid(t.view);)t=this._stack.pop();if(!t)return this.close();this._view=t.view,this._hot=void 0,this._drawPanel(),this._paint(),this._focusStart(t.f)}_drawPanel(){const t=this._el(".group-panel");if(!t)return;const e=this._view;if(this._host.onActiveItem?.("item"===e?.kind?e.id:void 0),!e)return this._panelView=this._panelSignature="",void t.replaceChildren();const{config:i,locale:n,timeZone:o}=this._context,s="item"===e.kind?this._items.find(t=>t.id===e.id):void 0,r=this._rows(e),a=this._title(e),l=JSON.stringify([e,this._stack.length,a,r.map(t=>[t.f,t.title,t.lines]),s?Mr(s.data,i,n,o):""]);if(l===this._panelSignature)return;this._panelSignature=l;const h=JSON.stringify(e),c=JSON.stringify([i,n,o]),d=h===this._panelView&&c===this._panelContext;if(this._panelContext=c,d&&s&&!s.warning&&this._refreshPerson(t,s,a))return;const p=document.createElement("div");p.className="group-bar";const u=(t,e,i,n)=>{const o=this._button("group-action",e,[],"");o.dataset.f=t,o.setAttribute("aria-label",i),o.addEventListener("click",n),p.appendChild(o)};this._stack.length&&u("back",this._t("Back","Retour"),this._t("Back to the previous list","Retour à la liste précédente"),()=>this._back()),u("close",this._t("Close","Fermer"),this._t("Close and return to the map","Fermer et revenir à la carte"),()=>this.close());const m=document.createElement("h3");m.tabIndex=-1,m.dataset.f="title",m.textContent=a;const f=[p,m];if(s)f.push(Cr(s.data,i,n,o));else{const t=document.createElement("ul");r.forEach(i=>{const n=this._button("group-row",i.title,i.lines,i.level);n.dataset.f=i.f,n.dataset.role=this._items.some(t=>!t.warning&&i.ids.includes(t.id))?"person":"warning",n.addEventListener("click",()=>{this._stack.push({view:e,f:i.f,rows:this._rowOrder()}),this._view=i.go,this._hot=void 0,this._drawPanel(),this._paint(),this._reveal(this._el('.group-panel [data-f="title"]'))}),n.addEventListener("focus",()=>{this._hot={ids:i.ids,keys:this._places.filter(t=>t.items.some(t=>i.ids.includes(t.id))).map(t=>t.key)},this._paint()});const o=document.createElement("li");o.appendChild(n),t.appendChild(o)}),f.push(t)}t.setAttribute("aria-label",a),t.replaceChildren(...f),h!==this._panelView&&(t.scrollTop=0),this._panelView=h}_refreshPerson(t,e,i){const n=t.querySelector(".entity-popup"),o=n?.querySelector(":scope > .map-handoff");if(!n||!o||!function(t,e,i){const n=lr.get(t);return!(!n||!sr(e,i)||(n(e,i),0))}(o,e.data.latitude,e.data.longitude))return!1;const{config:s,locale:r,timeZone:a}=this._context,l=Cr(e.data,s,r,a);for(const t of[...n.children])t!==o&&t.remove();return o.before(...[...l.children].filter(t=>!t.classList.contains("map-handoff"))),t.querySelector("h3").textContent=i,t.setAttribute("aria-label",i),!0}_focusState(){const t=this._host.root.activeElement,e=!!t?.closest(".group-panel"),i=this._rowOrder(),n=t?this._items.find(e=>this._host.polygonOpener(e.id)===t):void 0;return{active:t,place:n?this._places.find(t=>t.items.includes(n))?.key:void 0,f:e?t.dataset.f:void 0,inPanel:e,rows:i,rail:t?this._railButtons().indexOf(t):-1,grouped:e||!!n||!!t?.closest(".group-rail, .group-target-icon")}}_rowOrder(){return[...this._host.root.querySelectorAll(".group-row")].map(t=>({f:t.dataset.f,role:t.dataset.role}))}_restoreFocus(t){if(!t.grouped)return;const e=this._host.root.activeElement;if(e&&e!==this._host.root.host&&e.isConnected)return;if(t.inPanel){if(!this._view){const t=this._origin?.();return this._reveal(t?.isConnected?t:this._neighbour(0))}const e=this._resume??{f:t.f??"",rows:t.rows},i=[...this._host.root.querySelectorAll(".group-row")],n=t=>i.find(e=>e.dataset.f===t),o=this._el('.group-panel [data-f="title"]'),s=e.rows.findIndex(t=>t.f===e.f);if(s<0)return this._reveal(this._el(`.group-panel [data-f="${CSS.escape(e.f)}"]`)??i[0]??o);const{role:r}=e.rows[s],a=[...e.rows.slice(s),...e.rows.slice(0,s).reverse()].find(t=>t.role===r&&n(t.f));return this._reveal((a&&n(a.f))??i.find(t=>t.dataset.role===r)??i[Math.min(s,i.length-1)]??o)}const i=t.place?this._rail.get(t.place):void 0;this._reveal(i?.isConnected?i:this._neighbour(t.rail))}_announce(t,e){const i=this._items.filter(t=>t.warning),n=t.length?this._t(`Removed: ${t.map(t=>t.name).join(", ")}. `,`Retiré : ${t.map(t=>t.name).join(", ")}. `):"",o=this._t(`${i.length} warnings, highest known level ${this._highest(i)}.`,`${i.length} alertes, niveau connu le plus élevé ${this._highest(i)}.`);this._host.announce(n+o+(e?this._t(" The panel was closed."," Le panneau a été fermé."):""))}}const xl=new WeakMap;function wl(t){let e=xl.get(t);if(void 0===e){const{type:i,coordinates:n}=t;e=Math.max(0,...("Polygon"===i?[n]:n).map(t=>function(t){let e=1/0,i=-1/0,n=1/0,o=-1/0;for(const[s,r]of t){const t=s/360*256,a=Math.sin(Math.max(-85,Math.min(85,r))*Math.PI/180),l=Math.log((1+a)/(1-a))/(4*Math.PI)*256;e=Math.min(e,t),i=Math.max(i,t),n=Math.min(n,l),o=Math.max(o,l)}return Math.max(i-e,o-n)}(t[0]))),xl.set(t,e)}return e}function kl(t,e){const i=2**e;return t.filter(t=>t.areaSize*i<12)}function Cl(t,e){return`${zs(t,e)} incident${1===t?"":"s"}`}function Ml(t,e,i){const n=1===t?"":"s";return Ps(i)?e?`affiché${n} à tous les niveaux de zoom`:`masqué${n} à ce niveau de zoom`:e?"shown at every zoom":"hidden at this zoom"}function Ll(t,e){return 0===t?Ps(e)?"Aucun incident masqué à ce niveau de zoom":"No incidents hidden at this zoom":`${Cl(t,e)} ${Ml(t,!1,e)}`}const Sl=2,Tl=t=>(...e)=>({_$litDirective$:t,values:e});let Al=class{constructor(t){}get _$AU(){return this._$AM._$AU}_$AT(t,e,i){this._$Ct=t,this._$AM=e,this._$Ci=i}_$AS(t,e){return this.update(t,e)}update(t,e){return this.render(...e)}};const Pl={},El=Tl(class extends Al{constructor(){super(...arguments),this.ot=Pl}render(t,e){return e()}update(t,[e,i]){if(Array.isArray(e)){if(Array.isArray(this.ot)&&this.ot.length===e.length&&e.every((t,e)=>t===this.ot[e]))return yo}else if(this.ot===e)return yo;return this.ot=Array.isArray(e)?Array.from(e):e,this.render(e,i)}}),{I:zl}=$o,$l=t=>t,Il=()=>document.createComment(""),Bl=(t,e,i)=>{const n=t._$AA.parentNode,o=void 0===e?t._$AB:e._$AA;if(void 0===i){const e=n.insertBefore(Il(),o),s=n.insertBefore(Il(),o);i=new zl(e,s,t,t.options)}else{const e=i._$AB.nextSibling,s=i._$AM,r=s!==t;if(r){let e;i._$AQ?.(t),i._$AM=t,void 0!==i._$AP&&(e=t._$AU)!==s._$AU&&i._$AP(e)}if(e!==o||r){let t=i._$AA;for(;t!==e;){const e=$l(t).nextSibling;$l(n).insertBefore(t,o),t=e}}}return i},Ol=(t,e,i=t)=>(t._$AI(e,i),t),Nl={},Zl=(t,e=Nl)=>t._$AH=e,Rl=t=>{t._$AR(),t._$AA.remove()},Dl=(t,e,i)=>{const n=new Map;for(let o=e;o<=i;o++)n.set(t[o],o);return n},Hl=Tl(class extends Al{constructor(t){if(super(t),t.type!==Sl)throw Error("repeat() can only be used in text expressions")}dt(t,e,i){let n;void 0===i?i=e:void 0!==e&&(n=e);const o=[],s=[];let r=0;for(const e of t)o[r]=n?n(e,r):r,s[r]=i(e,r),r++;return{values:s,keys:o}}render(t,e,i){return this.dt(t,e,i).values}update(t,[e,i,n]){const o=(t=>t._$AH)(t),{values:s,keys:r}=this.dt(e,i,n);if(!Array.isArray(o))return this.ut=r,s;const a=this.ut??=[],l=[];let h,c,d=0,p=o.length-1,u=0,m=s.length-1;for(;d<=p&&u<=m;)if(null===o[d])d++;else if(null===o[p])p--;else if(a[d]===r[u])l[u]=Ol(o[d],s[u]),d++,u++;else if(a[p]===r[m])l[m]=Ol(o[p],s[m]),p--,m--;else if(a[d]===r[m])l[m]=Ol(o[d],s[m]),Bl(t,l[m+1],o[d]),d++,m--;else if(a[p]===r[u])l[u]=Ol(o[p],s[u]),Bl(t,o[d],o[p]),p--,u++;else if(void 0===h&&(h=Dl(r,u,m),c=Dl(a,d,p)),h.has(a[d]))if(h.has(a[p])){const e=c.get(r[u]),i=void 0!==e?o[e]:null;if(null===i){const e=Bl(t,o[d]);Ol(e,s[u]),l[u]=e}else l[u]=Ol(i,s[u]),Bl(t,o[d],i),o[e]=null;u++}else Rl(o[p]),p--;else Rl(o[d]),d++;for(;u<=m;){const e=Bl(t,l[m+1]);Ol(e,s[u]),l[u++]=e}for(;d<=p;){const t=o[d++];null!==t&&Rl(t)}return this.ut=r,Zl(t,l),yo}}),Fl={unknown:-1,minor:0,moderate:1,severe:2,extreme:3},jl={unknown:"Unknown",minor:"Minor",moderate:"Moderate",severe:"Severe",extreme:"Extreme"},Ul=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];function Wl(t){if("string"!=typeof t)return;const e=t.trim(),i=/^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(?:\.\d+)?(?:Z|[+-](\d{2}):(\d{2}))$/i.exec(e);if(!i)return;const[n,o,s,r,a,l]=i.slice(1,7).map(Number);if(o<1||o>12||s<1||s>[31,n%4==0&&n%100!=0||n%400==0?29:28,31,30,31,30,31,31,30,31,30,31][o-1])return;if(r>23||a>59||l>59)return;if(void 0!==i[7]&&(Number(i[7])>23||Number(i[8])>59))return;const h=Date.parse(e);return Number.isFinite(h)?new Date(h).toISOString():void 0}function ql(t){return!0===t.show_incident_list}function Vl(t,e){const i=[];for(const n of new Set(e)){const e=t.states[n];if(!e)continue;const{latitude:o,longitude:s,alert_level:r,friendly_name:a,updated:l}=e.attributes;if("number"!=typeof o||"number"!=typeof s)continue;const h="string"==typeof r?r.toLowerCase():"",c="extreme"===h||"severe"===h||"moderate"===h||"minor"===h?h:"unknown";i.push({id:n,headline:"string"==typeof a&&a?a:n,severity:c,severityText:jl[c],updated:Wl(l)})}return function(t){return[...t].sort((t,e)=>{const i=Fl[e.severity]-Fl[t.severity];return 0!==i?i:t.id<e.id?-1:t.id>e.id?1:0})}(i)}function Gl(t,e,i,n=!1,o,s,r,a){if(!ql(t))return bo;const l=Ps(o);return 0===e.length?vo`<div class="incident-list-empty" data-incident-list>${l?"Aucun incident à afficher.":"No incidents to list."}</div>`:vo`
    <ul class="incident-list" data-incident-list aria-label="Incidents" @scroll=${()=>r?.()}>
      ${Hl(e,t=>t.id,t=>vo`
          <li>
            <button
              type="button"
              class="incident-row"
              data-incident-id=${t.id}
              @click=${()=>i(t.id)}
              @keydown=${e=>a?.(e,t.id)}
            >
              <span class="incident-row-severity">${El([t.severity],()=>Qo(t.severity,14))}${l?{unknown:"Inconnu",minor:"Mineur",moderate:"Modéré",severe:"Grave",extreme:"Extrême"}[t.severity]:t.severityText}</span>
              <span class="incident-row-headline" lang=${l?"en":""}>${t.headline}</span>
              ${t.updated&&!Number.isNaN(Date.parse(t.updated))?vo`<time class="incident-row-time" datetime=${t.updated}>${l?"Mis à jour ":"Updated "}${o?$s(new Date(t.updated),o,s):function(t){const e=Date.parse(t);if(Number.isNaN(e))return t;const i=new Date(e);return`${String(i.getUTCHours()).padStart(2,"0")}:${String(i.getUTCMinutes()).padStart(2,"0")} ${i.getUTCDate()} ${Ul[i.getUTCMonth()]} ${i.getUTCFullYear()} UTC`}(t.updated)}</time>`:vo`<span class="incident-row-time">${l?"Heure de mise à jour non disponible":"Update time not available"}</span>`}
            </button>
          </li>
        `)}
    </ul>
    ${n?vo`<div class="incident-list-more" aria-hidden="true">${l?"Autres incidents ci-dessous":"More incidents below"}</div>`:bo}
  `}const Kl=[["extreme","Danger in the area. Act immediately.","Danger dans la zone. Agissez immédiatement."],["severe","Conditions are changing. Start taking action.","La situation évolue. Commencez à agir."],["moderate","No immediate danger. Stay up to date.","Pas de danger immédiat. Suivez la situation."],["minor","General information about an incident.","Informations générales sur un incident."],["unknown","The source gives no known level.","La source n’indique aucun niveau connu."]];function Jl(t){return!1!==t.show_legend}function Yl(t,e,i,n){if(!Jl(t))return bo;const o=Ps(e);return vo`<details class="level-legend" @toggle=${t=>n?.(t)}>
    <summary @click=${i}><ha-icon aria-hidden="true" icon="mdi:chevron-right"></ha-icon> <span>${o?"Niveaux d’alerte":"Warning levels"}</span></summary>
    <ul>
      ${Kl.map(([e,i,n])=>vo`<li>
        ${El([e,t],()=>function(t,e){const i=kr({domain:"geo_location",incidentDetails:{alert_level:t}},24,e);return i.setAttribute("aria-hidden","true"),i}(e,t))}
        <span><strong class="legend-name">${Ns(e,o)}</strong> <span class="legend-meaning">${o?n:i}</span></span>
      </li>`)}
    </ul>
  </details>`}Object.fromEntries(Kl.map(([t,,e])=>[t,e]));const Xl=["entity_ids","containing_entity_ids"];class Ql{constructor(t,e,i=!0){this.configured=new Set,this.sources=new Set,this.members=new Map,this.zones=new Set,this.pending=new Set,this.changedSources=new Set,this.pendingRelevant=!1,this.changedZoneIds=new Set,this.zonesEnabled=i;for(const e of t)this.configured.add(e);for(const t of e)this.sources.add(t)}setZonesEnabled(t){this.zonesEnabled=t,t||this.zones.clear()}seedSource(t,e){this.sources.has(t)&&!this.changedSources.has(t)&&this.members.set(t,this.readMembers(e))}seedZone(t){this.zonesEnabled&&t.startsWith("zone.")&&!this.changedZoneIds.has(t)&&this.zones.add(t)}clearZones(){this.zones.clear(),this.zonesEnabled=!1}handle(t){const e=t.data?.entity_id;if(e){if(this.sources.has(e)){const i=this.members.get(e)??new Set,n=this.readMembers(t.data?.new_state?.attributes);this.members.set(e,n),this.changedSources.add(e),this.pending.add(e),this.pendingRelevant=!0;for(const t of i)this.pending.add(t);for(const t of n)this.pending.add(t);return}if(e.startsWith("zone.")){if(!this.zonesEnabled)return;return this.changedZoneIds.add(e),null===t.data?.new_state?this.zones.delete(e):this.zones.add(e),this.pending.add(e),void(this.pendingRelevant=!0)}this.isRelevant(e)&&this.pending.add(e)}}isRelevant(t){if(this.configured.has(t)||this.sources.has(t)||this.zones.has(t))return!0;for(const e of this.members.values())if(e.has(t))return!0;return!1}consume(){const t=this.pendingRelevant||this.pending.size>0;return this.pending.clear(),this.changedSources.clear(),this.pendingRelevant=!1,t}getZoneIds(){return this.zones}readMembers(t){const e=new Set;for(const i of Xl){const n=t?.[i];if(Array.isArray(n))for(const t of n)"string"==typeof t&&e.add(t)}return e}}class th{constructor(){this.generation=0}start(t,e,i){const n=++this.generation;this.unsubscribe?.(),this.unsubscribe=void 0,t(t=>{this.generation===n&&e(t)}).then(t=>{this.generation===n?(this.unsubscribe=t,i?.()):t()}).catch(()=>{})}stop(){this.generation++;const t=this.unsubscribe;this.unsubscribe=void 0,t&&t()}}class eh{constructor(t){this.pending=!1,this.visible=t}setVisible(t){this.visible=t}request(){return!!this.visible||(this.pending=!0,!1)}takePending(){const t=this.pending;return this.pending=!1,t}}const ih="abc-emergency-map-card-editor-loader";class nh extends HTMLElement{constructor(){super(...arguments),this._loading=!1}set hass(t){this._hass=t,this._editor&&(this._editor.hass=t)}get hass(){return this._hass}setConfig(t){this._config=t,this._editor?.setConfig&&this._editor.setConfig(t)}connectedCallback(){this._editor||this._loading||(this._loading=!0,import("./editor-CKa5dhra.js").then(()=>{this._loading=!1;const t=document.createElement("abc-emergency-map-card-editor");this._hass&&(t.hass=this._hass),this._config&&t.setConfig&&t.setConfig(this._config),this._editor=t,this.appendChild(t)}))}}customElements.get(ih)||customElements.define(ih,nh);const oh=(t,e)=>!t.hidden_by&&!t.disabled_by&&!!e[t.entity_id],sh=(t,e)=>e.filter(e=>e.config_entry_id===t&&"abcemergency"===e.platform&&e.unique_id===`${t}_incidents_total`&&e.entity_id.startsWith("sensor."));function rh(t,e=[t]){const i=t=>t.length>6?t.slice(-6):t;return 1===e.filter(e=>i(e)===i(t)).length&&t.length>6?`…${i(t)}`:t}function ah(t,e){const i="The list of incidents that contain the tracked location is unavailable";if(!t)return e?`Map may be incomplete: ${i.toLowerCase()}.`:"";const n=1===t;return`Map incomplete: ${`${e?"at least ":""}${t} listed incident${n?" is":"s are"} hidden, not permitted, or not linked to this instance, so the map does not show ${n?"it":"them"}.`}${e?` ${i}, so more can be missing.`:""}`}function lh(t,e,i=[]){const n=e.config_entry_id,o=t?i.filter(e=>e.title===t).map(t=>t.entry_id):[],s=t=>rh(t,o.includes(t)?o:[t]);return t?vo`<p class="identity">
      Instance:
      <strong>${t}</strong
      >${n?vo` <span class="id">(ID ${s(n)})</span>`:""}
    </p>`:e.last_known_title?vo`<p class="identity">
      Last-known instance title: ${e.last_known_title}
      (historical)${n?vo`, <span class="id">ID ${s(n)}</span>`:""}
    </p>`:""}async function hh(t){const[e,i]=await Promise.all([t.callWS({type:"config_entries/get",domain:"abcemergency"}),t.callWS({type:"config/entity_registry/list"})]);return{entries:e,entities:i}}class ch extends HTMLElement{static{this.registryDependencies=["entities"]}static getStubConfig(){return{type:"custom:abc-emergency-overview"}}static getConfigElement(){return document.createElement("abc-emergency-overview-editor")}static generate(t){return{type:"grid",cards:[{...t,type:"custom:abc-emergency-overview-card"}]}}}class dh extends Oo{constructor(){super(...arguments),this.config=ch.getStubConfig(),this.options=[],this.error=""}setConfig(t){this.config=t}updated(){this.hass&&this.registryRef!==this.hass.entities&&(this.registryRef=this.hass.entities,this.load())}async load(){try{const t=await hh(this.hass);this.options=function(t,e,i){const n=t.filter(t=>"abcemergency"===t.domain&&sh(t.entry_id,e).some(t=>oh(t,i)));return n.map(t=>{const e=n.filter(e=>e.title===t.title);return{value:t.entry_id,title:t.title,label:e.length>1?`${t.title} — ID ${rh(t.entry_id,e.map(t=>t.entry_id))}`:t.title}})}(t.entries,t.entities,this.hass.states),this.error=""}catch{this.options=[],this.error="Registry access failed. Check your Home Assistant permissions."}}select(t){this.config={type:"custom:abc-emergency-overview",config_entry_id:t,last_known_title:this.options.find(e=>e.value===t)?.title},this.dispatchEvent(new CustomEvent("config-changed",{detail:{config:this.config},bubbles:!0,composed:!0}))}render(){const t=this.config.config_entry_id,e=[...this.options];return t&&!e.some(e=>e.value===t)&&e.unshift({value:t,title:"",label:`Previously selected instance (unavailable) — ID ${rh(t)}`}),vo`<fieldset>
        <legend>ABC Emergency instance</legend>
        ${Hl(e,t=>t.value,e=>vo`<label
              ><input
                type="radio"
                name="instance"
                value=${e.value}
                .checked=${t===e.value}
                @change=${()=>this.select(e.value)}
              />
              <span>${e.label}</span></label
            >`)}
        ${e.length?"":vo`<p>No instance is available.</p>`}
      </fieldset>
      <p>
        One instance only. When two instances have the same title, each option
        ends with "ID" and the last characters of its internal ID. To tell them
        apart by name, rename one in Settings → Devices & services → ABC
        Emergency.
      </p>
      <p>
        ${this.error||(this.options.length?"Count reports total incidents; the map badge counts visible mapped incidents. They can differ.":"Configure ABC Emergency in Settings → Devices & services. Enable and show its incident count sensor, then reload.")}
      </p>`}static{this.styles=In`
    :host {
      display: block;
      color: var(--primary-text-color);
    }
    fieldset {
      border: 1px solid var(--secondary-text-color);
      border-radius: 8px;
      margin: 0;
      padding: 4px 12px;
    }
    label {
      display: flex;
      align-items: center;
      gap: 12px;
      min-height: 44px;
      overflow-wrap: anywhere;
      cursor: pointer;
    }
    input {
      width: 20px;
      height: 20px;
      flex: none;
      margin: 0;
      accent-color: var(--primary-color);
    }
    p {
      line-height: 1.5;
    }
  `}}t([Ho({attribute:!1})],dh.prototype,"hass",void 0),t([Fo()],dh.prototype,"config",void 0),t([Fo()],dh.prototype,"options",void 0),t([Fo()],dh.prototype,"error",void 0);class ph extends Oo{constructor(){super(...arguments),this.error="",this.mapKey="",this.countKey="",this.loading=!1,this.generation=0}setConfig(t){this.config=t,this.data=void 0,this.error="",this.registryRef=void 0,this.generation++}getCardSize(){return 7}updated(){this.hass&&this.config&&(this.loading||this.registryRef===this.hass.entities&&(this.data||this.error)||(this.registryRef=this.hass.entities,this.data=void 0,this.load()),this.mapCard&&(this.mapCard.hass=this.hass),this.countCard&&(this.countCard.hass=this.hass))}async load(){this.loading=!0;const t=this.generation;try{const e=await hh(this.hass);t===this.generation&&(this.data=e,this.error="")}catch{t===this.generation&&(this.data=void 0,this.error="Registry access failed. Check Home Assistant permissions. Map and count are hidden. Reload or reconnect to retry.")}finally{this.loading=!1,this.requestUpdate()}}render(){if(!this.config||!this.hass)return vo``;const t=this.data?function(t,e,i,n){const o=(t,e,i,n)=>({ready:!1,heading:t,message:e,nextStep:i,title:n,containment:"Unknown",entityIds:[]});if(!t)return o("No instance selected","This section shows one ABC Emergency instance. No instance is selected, so map and count are hidden.","Edit this section and select an instance. If the list is empty, add ABC Emergency in Settings → Devices & services, then enable and show its incident count sensor.");const s=e.find(e=>e.entry_id===t&&"abcemergency"===e.domain);if(!s)return o("Selected instance removed","The selected ABC Emergency instance is no longer in Home Assistant. No other instance replaces it. Map and count are hidden.","Edit this section and select an available instance. If you add the integration again, it gets a new ID: you must then select it here.");const r=sh(t,i);if(1!==r.length||!oh(r[0],n))return o("Count sensor not available","The incident count sensor of this instance is hidden, disabled, missing or not permitted. Map and count are hidden.","In Settings → Devices & services → ABC Emergency, enable and show the total incidents sensor, then reload.",s.title);const a=n[r[0].entity_id];if(!/^\d+$/.test(a.state)||!Array.isArray(a.attributes.entity_ids))return o("Incident data unavailable","The instance did not report a current incident list. Map and count are hidden to prevent stale incidents.","Check the ABC Emergency integration status and logs. The section updates when data returns.",s.title);const l=i.filter(e=>e.config_entry_id===t&&"abcemergency"===e.platform&&e.unique_id===`${t}_inside_polygon`&&e.entity_id.startsWith("binary_sensor."));let h="Not applicable (state instance)";if(l.length||null!==a.attributes.inside_polygon||null!==a.attributes.containing_count){const t=l[0],e=a.attributes.inside_polygon;if(1!==l.length||!oh(t,n)||"boolean"!=typeof e||n[t.entity_id].state!==(e?"on":"off"))return o("Location unknown","Containment: Unknown. Location or containment data is unavailable or inconsistent. Map and count are hidden because this location snapshot is not trusted. Unknown does not mean safe.","Check the tracked person or zone location and the inside-incident-area sensor. The section updates when data returns.",s.title);h=e?"Yes":"No"}const c=new Set(i.filter(e=>e.config_entry_id===t&&"abcemergency"===e.platform&&e.entity_id.startsWith("geo_location.")&&oh(e,n)).map(t=>t.entity_id)),d=l[0]?n[l[0].entity_id].attributes.containing_entity_ids:[],p=[...a.attributes.entity_ids,...Array.isArray(d)?d:[]],u=[...new Set(p.filter(t=>"string"==typeof t&&c.has(t)))],m=new Set(p.filter(t=>"string"!=typeof t||!c.has(t))).size,f="Yes"===h&&!Array.isArray(d);return{ready:!0,title:s.title,countEntity:r[0].entity_id,containment:h,omitted:m,message:ah(m,f),entityIds:u}}(this.config.config_entry_id,this.data.entries,this.data.entities,this.hass.states):void 0;if(!t?.ready){this.mapCard=void 0,this.mapKey="",this.countCard=void 0,this.countKey="";const e=this.error?"Registry access failed":t?.heading||"Checking source access";return vo`<ha-card
        ><h2 id="title">Emergency overview</h2>
        ${lh(t?.title,this.config,this.data?.entries)}
        <div class="diagnostic" role="status" aria-labelledby="diag">
          <h3 id="diag">${e}</h3>
          <p>
            ${this.error||t?.message||"Map and count are hidden until the source is verified."}
          </p>
          ${!this.error&&t?.nextStep?vo`<p><strong>Next step:</strong> ${t.nextStep}</p>`:""}
        </div></ha-card
      >`}const e=JSON.stringify([t.entityIds,!!t.message]);if(this.mapCard&&e===this.mapKey||(this.mapCard||=document.createElement("abc-emergency-map-card"),this.mapCard.setConfig({type:"custom:abc-emergency-map-card",entities:t.entityIds,title:t.message?"Incident map (incomplete)":"Incident map",show_zones:!1}),this.mapKey=e),this.mapCard.classList.toggle("incomplete",!!t.message),this.mapCard.hass=this.hass,this.countKey!==t.countEntity){this.countKey=t.countEntity;const e=this.countKey,i=window;i.loadCardHelpers&&i.loadCardHelpers().then(t=>{if(this.countKey!==e)return;const i=t.createCardElement({type:"tile",entity:e,name:"Total incidents",color:"var(--primary-text-color)"});i.hass=this.hass,this.countCard=i}).catch(()=>{this.error="Native count card could not load. Reload Home Assistant."})}return vo`<ha-card
      ><h2 id="title">Emergency overview</h2>
      ${lh(t.title,this.config,this.data?.entries)}
      ${this.countCard||vo`<p role="status">${this.error||"Loading incident count…"}</p>`}
      <p class="containment">
        Tracked location inside an incident area:
        <strong>${t.containment}</strong>
      </p>
      <p class="advice">${i=t.containment,"Yes"===i?"The location this instance tracks is inside at least one incident area. Follow official emergency advice now.":"No"===i?"No means the location this instance tracks is not inside a mapped incident area. It does not mean safe, and it says nothing about other locations. Follow official emergency advice.":i.startsWith("Not applicable")?"This instance covers a whole state, not one location, so containment does not apply. Follow official emergency advice.":"Unknown does not mean safe. Follow official emergency advice."}</p>
      <p class="note">
        Total incidents counts every incident this instance reports. The map
        badge counts visible mapped incidents. They can differ.
      </p>
      ${t.message?vo`<p role="status">${t.message}</p>`:""}${t.entityIds.length?this.mapCard:vo`<p>No visible mapped incidents for this instance.</p>`}</ha-card
    >`;var i}static{this.styles=In`
    :host {
      display: block;
      min-width: 0;
      color: var(--primary-text-color);
    }
    ha-card {
      padding: 16px;
      overflow: hidden;
    }
    h2 {
      font-size: 20px;
      margin: 0 0 12px;
    }
    h3 {
      font-size: 16px;
      margin: 0 0 4px;
    }
    p {
      line-height: 1.5;
    }
    .identity {
      color: var(--secondary-text-color);
      margin: 0 0 12px;
    }
    .id {
      white-space: nowrap;
    }
    .diagnostic {
      border-inline-start: 4px solid var(--warning-color, #b45309);
      padding-inline-start: 12px;
    }
    /* An incomplete map must not show a clear status line (#138). */
    abc-emergency-map-card.incomplete::part(source-status-populated) {
      display: none;
    }
    abc-emergency-map-card {
      display: block;
      min-width: 0;
    }
  `}}t([Ho({attribute:!1})],ph.prototype,"hass",void 0),t([Fo()],ph.prototype,"config",void 0),t([Fo()],ph.prototype,"data",void 0),t([Fo()],ph.prototype,"error",void 0),t([Fo()],ph.prototype,"countCard",void 0),customElements.get("ll-strategy-section-abc-emergency-overview")||customElements.define("ll-strategy-section-abc-emergency-overview",ch),customElements.get("abc-emergency-overview-editor")||customElements.define("abc-emergency-overview-editor",dh),customElements.get("abc-emergency-overview-card")||customElements.define("abc-emergency-overview-card",ph);const uh=window;uh.customStrategies||=[],uh.customStrategies.some(t=>"abc-emergency-overview"===t.type&&"section"===t.strategyType)||uh.customStrategies.push({type:"abc-emergency-overview",strategyType:"section",name:"Emergency overview",description:"Map, total incident count and containment for one ABC Emergency instance."});const mh=[-25.2744,133.7751];let fh=class extends Oo{constructor(){super(...arguments),this._loadingState="loading",this._lastErrorWasCast=!1,this._currentDarkMode=!1,this._initRun=0,this._basemapNeutral=!1,this._popupOpen=!1,this._tileErrors=0,this._badgeTracker=new ol,this._badgeState={count:0,newCount:0},this._incidentRows=[],this._incidentOverflow=!1,this._nativeSourceSubscription=new wa,this._visibilityGate=new eh(!0),this._externalMapChrome=!1,this._heldWidth=0,this._zoomListenerAttached=!1,this._previousMarkerCount=0,this._hiddenCount=0,this._ignoreMinZoom=!1,this._showBusy=!1,this._viewIsEmpty=!1,this._showRun=0,this._hiddenNow=0,this._hiddenSettled=!1,this._zoomGesture=!1,this._lastZoomMessage="",this._previousClearCount=0,this._lastNotice="markers",this._mapIncidents=[],this._smallAreas=new Set,this._entityData=new Map,this._extraMarkers=new Set,this._hiddenButtonHadFocus=!1,this._labelMeetsControl=!1,this._stateEventSubscription=new th}static{this.styles=[Uo,jo]}setConfig(t){if(!t)throw new Error("Invalid configuration");if(hs(t).forEach(t=>{const e="ABC Emergency Map: Config";"warning"===t.severity?(console.warn(`${e} Warning - ${t.message}`),t.suggestion&&console.warn(`${e} Suggestion - ${t.suggestion}`)):(console.info(`${e} Info - ${t.message}`),t.suggestion&&console.info(`${e} Suggestion - ${t.suggestion}`))}),!(void 0===t.fit_excluded_event_types||Array.isArray(t.fit_excluded_event_types)&&t.fit_excluded_event_types.every(t=>"string"==typeof t)))throw new Error("fit_excluded_event_types must be a list of exact event_type strings");this._config?.marker_min_zoom!==t.marker_min_zoom&&this._resetShowHidden(),this._config={title:"ABC Emergency Map",hours_to_show:24,dark_mode:ts,show_warning_levels:!0,...t},this._map&&(this._reconcileZoomListener(),this._checkThemeChange(),this._updateTileLayer()),this._map&&this.hass&&(this._configureStateTracker(this.hass),this._updateMapData())}_reconcileZoomListener(){if(!this._map)return;const t=void 0!==this._config?.marker_min_zoom;t&&!this._zoomListenerAttached?(this._boundZoomHandler=()=>this._updateMarkerZoomVisibility(),this._map.on("zoomend",this._boundZoomHandler),this._zoomListenerAttached=!0,this._updateMarkerZoomVisibility()):!t&&this._zoomListenerAttached&&this._boundZoomHandler?(this._map.off("zoomend",this._boundZoomHandler),this._boundZoomHandler=void 0,this._zoomListenerAttached=!1,this._markerManager?.setZoomVisibility(!0),this._incidentManager?.replaceOpeners(new Set),this._refreshHidden()):t&&this._zoomListenerAttached&&this._updateMarkerZoomVisibility()}render(){if(!this._config)return vo`<ha-card>${Ss(Ls.errors.invalidConfiguration,this.hass?.locale)}</ha-card>`;const t=this._currentDarkMode?"theme-dark":"theme-light",e=this._config.title||Ss(Ls.map.title,this.hass?.locale);return vo`
      <ha-card class="${t}">
        <!-- Skip link for keyboard navigation -->
        <a
          href="#map-content-end"
          class="skip-link"
          @click=${this._handleSkipLink}
        >
          ${Ss(Ls.map.skip,this.hass?.locale)}
        </a>

        ${this._config.title?vo`
            <div class="card-header">
              <span class="header-title" id="map-title">${this._config.title}</span>
            </div>
          `:""}
        ${this._sourceStatusMessage?vo`<div class="source-status" part="source-status source-status-${this._sourceStatusState??"none"}" role="status" data-testid="source-status" data-state="${this._sourceStatusState??""}">
              <ha-icon aria-hidden="true" icon="${function(t){switch(t){case"unavailable":case"partial":return"mdi:alert-circle-outline";default:return"mdi:information-outline"}}(this._sourceStatusState)}"></ha-icon>
              <span>${this._sourceStatusMessage}${"unavailable"===this._sourceStatusState||"partial"===this._sourceStatusState?`${/[.!?…]$/u.test(this._sourceStatusMessage)?"":"."} ${Ss(Ls.map.incidentCoverageIncomplete,this.hass?.locale)}`:""}</span>
            </div>`:""}
        ${this._config.fit_excluded_event_types?.length?vo`<div class="fit-control-explanation">${Ts(Ls.fit.localExplanation,this.hass?.locale,{eventTypes:this._config.fit_excluded_event_types.map(t=>Ia(t,this.hass?.locale)).join(", ")})}</div>`:""}
        ${this._renderHaBasemapWarning()}
        <!-- The live region stays; only a new or changed notice is announced. In Sections the title and the text share a line (#351). -->
        <div role="status" aria-live="polite" aria-atomic="true" data-testid="basemap-live">${this._basemapMessage&&"ready"===this._loadingState?vo`<div class="basemap-status" data-testid="basemap-status">
              <strong><ha-icon aria-hidden="true" icon="mdi:alert-circle-outline"></ha-icon> ${Ss(Ls.basemap.unavailable,this.hass?.locale)}${"grid"===this.layout?Ps(this.hass?.locale)?" :":":":""}</strong>
              <span>${this._basemapMessage}</span>
            </div>`:""}</div>
        ${this._config.group_markers?vo`<div class="group-rail group-rail-top" role="group" aria-label=${Ss(Ls.map.warningLocations,this.hass?.locale)}></div>`:""}
        <div class="map-external-toolbar" ?hidden=${!this._externalMapChrome}>
          <div class="map-external-controls"></div>
          ${this._externalMapChrome?this._renderBadge():""}
        </div>
        <div
          class="map-wrapper"
          role="region"
          aria-label=${e}
        >
          ${this._renderMapContent()}
          ${"loading"===this._haBasemap&&"ready"===this._loadingState?vo`<div class="ha-tile-loading" role="status">${Ss(Ls.map.loadingBase,this.hass?.locale)}</div>`:""}
          ${this._basemapNeutral&&!this._basemapMessage&&"ready"===this._loadingState?vo`<div class="basemap-neutral ${this._popupOpen||this._labelMeetsControl?"is-visually-hidden":""}" data-testid="basemap-neutral">${Ss(Ls.basemap.neutral,this.hass?.locale)}</div>`:""}
          ${this._externalMapChrome?"":this._renderBadge()}
          ${this._hiddenCount&&!this._ignoreMinZoom&&this._viewIsEmpty&&!this._popupOpen&&"ready"===this._loadingState?vo`<div class="hidden-incidents-line" aria-hidden="true">${Ll(this._hiddenCount,this.hass?.locale)}</div>`:""}
        </div>
        <div class="map-focus-caption"></div>
        <div class="map-external-attribution" ?hidden=${!this._externalMapChrome}></div>
        ${this._renderHiddenNotice()}
        <div class="area-level-recovery"></div>
        ${"error"===this._loadingState?"":Yl(this._config,this.hass?.locale,t=>this._holdMapHeight(t),t=>this._afterLegendToggle(t))}
        ${this._config.group_markers?vo`<div class="group-rail group-rail-bottom" role="group" aria-label=${Ss(Ls.map.peopleDevices,this.hass?.locale)}></div>
              <svg class="group-connectors" aria-hidden="true" fill="none"></svg>
              <div class="group-panel" role="group"></div>`:""}
        ${"ready"===this._loadingState?Gl(this._config,this._incidentRows,t=>this._selectIncident(t),this._incidentOverflow,this.hass?.locale,this.hass?.config?.time_zone,()=>this._measureListOverflow(),(t,e)=>this._handleRowKeydown(t,e)):""}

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
    `}_holdMapHeight(t){const e=this.shadowRoot?.querySelector(".map-wrapper"),i=!t.currentTarget.closest("details").open;e&&i&&this.layout&&e.style.setProperty("--map-held-flex",`0 0 ${e.offsetHeight}px`),this._heldWidth=this.offsetWidth}_afterLegendToggle(t){const e=t.currentTarget;e.open&&this.layout&&e.scrollIntoView?.({block:"nearest"}),this._grouping?.refreshConnectors()}_renderHaBasemapWarning(){if("partial"!==this._haBasemap&&"unavailable"!==this._haBasemap||"ready"!==this._loadingState)return;return vo`<div class="ha-tile-error">
      <span role="status">${"partial"===this._haBasemap?vo`<strong>${Ss(Ls.basemap.partialTitle,this.hass?.locale)}</strong> ${Ss(Ls.basemap.partial,this.hass?.locale)}`:Ss(Ls.basemap.nativeUnavailable,this.hass?.locale)}</span>
      ${this._haBasemapRetry?vo`<button type="button" @click=${this._haBasemapRetry}>${Ss(Ls.basemap.retry,this.hass?.locale)}</button>`:""}
    </div>`}_renderHiddenNotice(){if(!this._hiddenCount||"ready"!==this._loadingState)return"";const t=this.hass?.locale,e=this._ignoreMinZoom,{label:i,name:n}=function(t,e,i,n){const o=zs(t,n),s=1===t;return Ps(n)?i?{label:"Affichage…",name:"Affichage…"}:e?{label:"Masquer",name:s?"Masquer de nouveau cet incident":`Masquer de nouveau ces ${o} incidents`}:{label:"Afficher",name:s?"Afficher l’incident masqué":`Afficher les ${o} incidents masqués`}:i?{label:"Showing…",name:"Showing…"}:e?{label:"Hide",name:s?"Hide this incident again":`Hide these ${o} incidents again`}:{label:"Show",name:s?"Show the hidden incident":`Show the ${o} hidden incidents`}}(this._hiddenCount,e,this._showBusy,t);return vo`<div class="hidden-incidents" data-testid="hidden-incidents">
      <ha-icon aria-hidden="true" icon=${e?"mdi:eye-outline":"mdi:eye-off-outline"}></ha-icon>
      <span id="hidden-incidents-text"><strong>${Cl(this._hiddenCount,t)}</strong>${` ${Ml(this._hiddenCount,e,t)}`}</span>
      <button type="button" class="hidden-incidents-toggle" aria-label=${n} aria-busy=${this._showBusy?"true":bo}
        @click=${()=>e?this._hideAgain():void this._showHidden()}>${i}</button>
      ${e?vo`<button type="button" class="hidden-incidents-go" @click=${this._focusShownMarker}>${Ps(t)?"Aller aux repères":"Go to the markers"}</button>`:""}
    </div>`}_markerLimit(){const t=this._config?.marker_min_zoom;return void 0!==t&&t>0?t:void 0}_belowLimit(){const t=this._markerLimit();return void 0!==t&&this._map.getZoom()<t}_markersShown(){return this._ignoreMinZoom||!this._belowLimit()}_limitedIncidents(){if(!this._belowLimit())return[];const t=this._incidentManager?.representedAreas;return kl(this._mapIncidents,this._map.getZoom()).filter(e=>!e.areaSize||!t?.has(e.id))}async _showHidden(){if(!this._map||this._showBusy||this._ignoreMinZoom||!this._limitedIncidents().length)return;const t=++this._showRun,e=window.setTimeout(()=>{this._showBusy=!0},300),i=await this._prepareSmallAreaMarkers(t);if(window.clearTimeout(e),!i||t!==this._showRun||!this._map)return;this._showBusy=!1;const n=this._limitedIncidents().map(t=>t.position),o=this._map.getBounds();this._ignoreMinZoom=!0,this._updateMapData(),this._sayNow(),n.some(t=>o.contains(t))||this._boundsManager?.showPositions(n)}async _prepareSmallAreaMarkers(t){let e=performance.now();for(const{id:i,areaSize:n}of this._limitedIncidents()){if(n<=0||this._smallAreas.has(i))continue;this._smallAreas.add(i);const o=this._grouping?void 0:this._entityData.get(i);if(o&&this._markerManager?.addHidden(o),!(performance.now()-e<40)){if(await new Promise(t=>window.setTimeout(t,0)),t!==this._showRun||!this._map)return!1;e=performance.now()}}return!0}_hideAgain(){if(!this._map)return;const t=this._currentPopup();t?._source?.getLatLng&&(this._listOpenerId=this._keyboardOpener=this._openerPopup=void 0,this._map.closePopup()),this._resetShowHidden(),this._updateMapData(),this._sayNow()}_resetShowHidden(){this._showRun++,this._showBusy=!1,this._ignoreMinZoom=!1,this._smallAreas.clear()}_focusShownMarker(){const t=this._limitedIncidents(),e=this._map?.getBounds(),i=t.find(t=>e?.contains(t.position))??t[0],n=this._grouping?this.shadowRoot?.querySelector(".group-target, .group-rail button"):i&&this._markerManager?.elementFor(i.id);(n??this.shadowRoot?.getElementById("map"))?.focus()}_trackZoomGesture(t){window.clearTimeout(this._zoomGestureTimer),this._zoomGesture=!0,t||(this._zoomGestureTimer=window.setTimeout(()=>{this._zoomGesture=!1,this._refreshHidden()},300))}_refreshHidden(){if(!this._map||"ready"!==this._loadingState||this._zoomGesture)return;const t=this._limitedIncidents().length,e=t!==this._hiddenNow;if(this._hiddenNow=t,this._hiddenSettled&&this._publishHidden(),void 0!==this._hiddenTimer&&!e)return;const i=this._zoomMessage();if(!i||i===this._lastZoomMessage)return window.clearTimeout(this._hiddenTimer),void(this._hiddenTimer=void 0);window.clearTimeout(this._hiddenTimer),this._hiddenTimer=window.setTimeout(()=>{this._hiddenTimer=void 0,this._zoomGesture||"ready"!==this._loadingState||(this._hiddenSettled=!0,this._publishHidden(),this._announceHidden())},1e3)}_publishHidden(){this._hiddenCount=this._hiddenNow,this._refreshViewIsEmpty()}_refreshViewIsEmpty(){if(!this._map||!this._hiddenCount)return;const t=this._map.getBounds(),e=new Set(this._limitedIncidents().map(t=>t.id));this._viewIsEmpty=this._mapIncidents.length===this._hiddenCount||!this._incidentManager?.hasAreaIn(t,e)}_markerText(t){return Ts(1===t?Ls.map.markerCountOne:Ls.map.markerCountMany,this.hass?.locale,{count:zs(t,this.hass?.locale)})}_noticeKind(){return this._hiddenNow?this._ignoreMinZoom?"shown":"hidden":"hidden"===this._lastNotice||"clear"===this._lastNotice&&this._previousMarkerCount===this._previousClearCount?"clear":"markers"}_zoomMessage(){switch(this._noticeKind()){case"shown":return t=this._hiddenNow,e=this.hass?.locale,`${Cl(t,e)} ${Ps(e)?`désormais affiché${1===t?"":"s"} sur la carte`:"now shown on the map"}`;case"hidden":return Ll(this._hiddenNow,this.hass?.locale);case"clear":return Ll(0,this.hass?.locale);case"markers":return this._previousMarkerCount&&this._markersShown()?this._markerText(this._previousMarkerCount):""}var t,e}_announceHidden(){const t=this._zoomMessage();t&&t!==this._lastZoomMessage&&(this._lastZoomMessage=t,this._lastNotice=this._noticeKind(),this._previousClearCount=this._previousMarkerCount,this._announceChange(t))}_sayNow(){window.clearTimeout(this._hiddenTimer),this._hiddenTimer=void 0,this._zoomGesture||"ready"!==this._loadingState||this._announceHidden()}_growSmallAreas(){if(!this._map||void 0===this._markerLimit()||!this._markersShown())return!1;const t=this._smallAreas.size;for(const{id:t,areaSize:e}of kl(this._mapIncidents,this._map.getZoom()))e>0&&this._smallAreas.add(t);return this._smallAreas.size>t}_fitNotices(){const t=this.shadowRoot?.querySelector("ha-card");if(!t)return;t.removeAttribute("data-compact"),"grid"===this.layout&&this._hiddenCount&&t.querySelector(".basemap-status")&&t.toggleAttribute("data-compact",t.scrollHeight>t.clientHeight);const e=t.querySelector(".basemap-neutral");if(!e||this._popupOpen)return;e.classList.remove("is-visually-hidden");const i=e.getBoundingClientRect(),n=[...t.querySelectorAll(".fit-control, .leaflet-control-zoom")].some(t=>{const e=t.getBoundingClientRect();return e.width>0&&e.left<i.right&&e.right>i.left&&e.bottom>i.top&&e.top<i.bottom});e.classList.toggle("is-visually-hidden",n),this._labelMeetsControl=n}_handleSkipLink(t){t.preventDefault();const e=this.shadowRoot?.getElementById("map-content-end");e&&e.focus()}_selectIncident(t){if(this._grouping)return void this._grouping.openItem(t,()=>this.shadowRoot?.querySelector(`[data-incident-id="${CSS.escape(t)}"]`)??void 0);const e=this.hass?.states[t],i=e?.attributes.latitude,n=e?.attributes.longitude;this._map&&"number"==typeof i&&"number"==typeof n&&Number.isFinite(i)&&Number.isFinite(n)&&!this._map.getBounds().contains([i,n])&&this._map.panTo([i,n],{animate:!1}),this._openFrom(t,void 0,()=>!(!this._markerManager?.openMarkerPopup(t)&&!this._incidentManager?.openPolygonPopup(t)))}_syncGrouping(){const t=!0===this._config?.group_markers;if(t===!!this._grouping||!this._map||!this.shadowRoot)return;this._map.closePopup?.();const e=this._incidentManager;if(t){this._grouping=new bl({map:this._map,root:this.shadowRoot,onActiveItem:t=>this._incidentManager?.selectAreaLevel(t),geometry:t=>this._incidentManager?.geometryFor(t),polygonOpener:t=>this._incidentManager?.openerElement(t),announce:t=>this._announceChange(t)}),this._markerManager?.clear(),this._previousMarkerCount=0}else this._grouping?.destroy(),this._grouping=void 0;e&&(e.clear(),e.onPick=t?(t,e)=>this._pickArea(t,e):void 0,e.onOpenerFocus=t?t=>this._grouping?.highlightArea(t):void 0)}_pickArea(t,e){const i=this._incidentManager;if(!i)return;const n=e?i.drawnIds.filter(n=>n===t||yl(e.lat,e.lng,i.geometryFor(n))):[t];this._grouping?.openAreas(n,()=>i.openerElement(t))}_openFrom(t,e,i){const n=[this._listOpenerId,this._keyboardOpener,this._openerPopup];this._listOpenerId=void 0,this._keyboardOpener=void 0,this._openerPopup=void 0,!1!==i()?(this._listOpenerId=t,this._keyboardOpener=e,this._openerPopup=this._currentPopup()):[this._listOpenerId,this._keyboardOpener,this._openerPopup]=n}_handleRowKeydown(t,e){if("Escape"!==t.key||t.defaultPrevented||Qs(t))return;const i=this._currentPopup();i&&this._openerPopup===i&&this._listOpenerId===e&&(t.preventDefault(),t.stopPropagation(),this._map?.closePopup())}_currentPopup(){const t=this._map?._popup;return t&&this._map?.hasLayer(t)?t:void 0}_bindPopupLifecycle(){this._map&&(this._map.on("zoomstart",()=>this._trackZoomGesture(!0)),this._map.on("moveend",()=>this._refreshViewIsEmpty()),this._map.on("zoomend",()=>{this._trackZoomGesture(!1),this._grouping?.setMarkersVisible(this._markersShown()),this._map&&!Us(this._map)&&this._placeOpenPopup()}),this._map.on("popupopen",t=>{this._popupOpen=!0,this._map?.getContainer?.()?.classList.add(Hs);const e=t?.popup?.getElement?.()?.querySelector("a.leaflet-popup-close-button");e&&!e.dataset.spaceBound&&(e.dataset.spaceBound="1",e.addEventListener("keydown",t=>{" "!==t.key||t.isComposing||(t.preventDefault(),t.stopPropagation(),e.click())})),this._fitPopup=t?.popup,this._syncFitSuppression(),requestAnimationFrame(()=>Ms(this._map?.getContainer?.(),{scroll:!!this._keyboardOpener}))}),this._map.on("moveend zoomend",()=>this._scheduleFocusReveal()),this._map.on("popupclose",t=>{if(bs(this._map?.getContainer?.()),this._popupOpen=!1,this._fitPopup=void 0,this._map?.getContainer?.()?.classList.remove("fit-control-suppressed",Hs),this._scheduleFocusReveal({scroll:!0}),t?.popup&&this._openerPopup&&t.popup!==this._openerPopup)return;this._openerPopup=void 0;const e=void 0!==this._listOpenerId;this._restoreListFocus(),e||this._restoreKeyboardOpener()}))}_scheduleFocusReveal(t){requestAnimationFrame(()=>Ms(this._map?.getContainer?.(),t))}_syncFitSuppression(){const t=this._map?.getContainer?.();if(!t)return;const e=this._fitPopup,i=!!e&&!1!==e.isOpen?.()&&(!!e?.getElement?.()?.querySelector?.(".map-handoff")||function(t){if(!Us(t))return!1;const e=t.getContainer?.(),i=e?.querySelector?.(".fit-control");return!(!e||!i)&&e.getBoundingClientRect().right-i.getBoundingClientRect().right-Ds-8-26<140}(this._map));t.classList.toggle("fit-control-suppressed",i&&Us(this._map))}_restoreKeyboardOpener(){const t=this._keyboardOpener;if(this._keyboardOpener=void 0,!t)return;const e=t();e?.isConnected&&e.focus({preventScroll:!0})}_restoreListFocus(){const t=this._listOpenerId;if(this._listOpenerId=void 0,!t)return;const e=this.shadowRoot?.querySelector(`[data-incident-id="${CSS.escape(t)}"]`);e?.focus()}_renderBadge(){if(!(this._config?.show_badge??true)||0===this._badgeState.count)return"";const t=this._config?.show_new_indicator??true,e=(i=this._config?.badge_position,sl.includes(i)?i:"top-right");var i;const n=(o=this._badgeState,s=t,r=this.hass?.locale,{count:r?.language?.toLowerCase().startsWith("fr")?0===o.count?Ss(Ls.map.markerCountZero,r):1===o.count?Ss(Ls.map.markerCountOne,r):Ts(Ls.map.markerCountMany,r,{count:o.count}):String(o.count),newText:s&&o.newCount>0?r?.language?.toLowerCase().startsWith("fr")?`+${o.newCount} nouveau${o.newCount>1?"x":""}`:`+${o.newCount} new`:null});var o,s,r;const a=Ps(this.hass?.locale),l=zs(this._badgeState.count,this.hass?.locale),h=n.newText&&a?`+${zs(this._badgeState.newCount,this.hass?.locale)} nouveau${1===this._badgeState.newCount?"":"x"}`:n.newText;return vo`
      <div
        class="incident-badge badge-${e}"
        role="status"
        aria-label="${a?`${l} incident${1===this._badgeState.count?"":"s"}${h?`, ${h}`:""}`:n.newText?`${l} incident${1===this._badgeState.count?"":"s"}, ${n.newText}`:`${l} incident${1===this._badgeState.count?"":"s"}`}"
      >
        <span class="badge-count" aria-hidden="true">${l}</span>
        ${h?vo`<span class="badge-new" aria-hidden="true">${h}</span>`:""}
      </div>
    `}_renderMapContent(){const t=Nr(),e=this._hiddenCount?"hidden-incidents-text":bo;switch(this._loadingState){case"loading":return vo`
          <div class="loading-container" role="status" aria-label=${Ss(Ls.map.loading,this.hass?.locale)}>
            <ha-circular-progress indeterminate></ha-circular-progress>
            <div class="loading-text">
              ${Ps(this.hass?.locale)?`Chargement de la carte${t?" (mode Cast)":""}…`:`Loading map${t?" (Cast mode)":""}...`}
            </div>
          </div>
        `;case"error":return vo`
          <div class="error-container" role="alert">
            <ha-icon icon="mdi:alert-circle" aria-hidden="true"></ha-icon>
            <div class="error-text">
              ${this._errorMessage||Ss(Ls.errors.loadFailed,this.hass?.locale)}
            </div>
            ${t?vo`
                  <div class="error-hint">
                    ${Ss(Ls.cast.hint,this.hass?.locale)}
                  </div>
                `:""}
            <mwc-button @click=${this._retryLoad}>${Ps(this.hass?.locale)?"Réessayer":"Retry"}</mwc-button>
          </div>
        `;default:return vo`
          <div
            class="map-container"
            id="map"
            role="application"
            aria-describedby=${e}
            aria-label=${Ss(Ls.map.interactiveName,this.hass?.locale)}
            tabindex="0"
            @keydown=${this._handleMapKeydown}
          ></div>
        `}}_handleMapKeydown(t){if(!this._map)return;if("Escape"===t.key&&Qs(t))return void(this._currentPopup()&&t.stopPropagation());if("Escape"===t.key&&!t.defaultPrevented){const e=this._currentPopup();if(!e)return;const i=this._openerPopup===e,n=(i?this._keyboardOpener?.():void 0)??this._incidentManager?.openerFor(e._source)??e._source?.getElement?.();t.preventDefault(),t.stopPropagation();const o=i&&void 0!==this._listOpenerId;if(this._map.closePopup(),!o&&n?.isConnected){const t=e._source?.getLatLng?.(),i=this._map.getContainer?.()?.getBoundingClientRect?.(),o=n.getBoundingClientRect?.();!t||!(i&&o&&o.width>0&&(o.left<i.left+10||o.right>i.right-10||o.top<i.top+10||o.bottom>i.bottom-10))&&this._map.getBounds().contains(t)||this._map.panInside(t,{padding:[32,32],animate:!1}),n.focus({preventScroll:!0})}return}const e=100;switch(Sa()&&/^(Arrow(Up|Down|Left|Right)|[+=_-])$/.test(t.key)&&t.stopPropagation(),t.key){case"ArrowUp":t.preventDefault(),this._map.panBy([0,-100]);break;case"ArrowDown":t.preventDefault(),this._map.panBy([0,e]);break;case"ArrowLeft":t.preventDefault(),this._map.panBy([-100,0]);break;case"ArrowRight":t.preventDefault(),this._map.panBy([e,0]);break;case"+":case"=":t.preventDefault(),this._map.zoomIn(1);break;case"-":case"_":t.preventDefault(),this._map.zoomOut(1);break;case"Home":t.preventDefault(),this._boundsManager&&this._boundsManager.fitCurrent(!1)}}_measureIncidentOverflow(){const t=this.renderRoot?.querySelector("ul.incident-list");let e=!1;if(t){let i=0;t.querySelectorAll("li").forEach(t=>{i=Math.max(i,t.offsetHeight)});const n=i>0?`${Math.max(148.7,i+8)}px`:"";n&&t.style.maxHeight!==n&&(t.style.maxHeight=n);e=t.scrollHeight>t.clientHeight&&t.scrollHeight-t.clientHeight-t.scrollTop>8}e!==this._incidentOverflow&&(this._incidentOverflow=e)}_measureListOverflow(){this._measureIncidentOverflow()}async firstUpdated(t){super.firstUpdated(t),await this._initializeMap()}willUpdate(t){super.willUpdate(t),this._hiddenButtonHadFocus=!!this.shadowRoot?.activeElement?.closest(".hidden-incidents"),(t.has("hass")||t.has("_config"))&&this._refreshSourceStatus()}_refreshSourceStatus(){if(!this.hass||!this._config)return void(this._sourceStatusMessage=void 0);const t=new fr(this.hass.states),e=gr(this.hass,this._config,t).filter(t=>t.entityId.startsWith("geo_location.")).length,i=function(t,e,i){const n=t=>!t.startsWith("person.")&&!t.startsWith("device_tracker."),o=[...e.entity?[e.entity]:[],...e.entities??[],...e.geo_location_sources??[]].filter(n),s=e.native_geo_location_sources??[];if(0===o.length&&0===s.length)return{state:"not-configured",message:"No sources configured",problems:[]};const r=[],a=[...e.entity?[e.entity]:[],...e.entities??[]];for(const e of a){if(!n(e))continue;if(!e.startsWith("geo_location.")){r.push(`Not an incident entity: ${e}`);continue}const i=t.states?.[e];i?Ar(e,i.state)&&r.push(`Source unavailable: ${e}`):r.push(`Source not found: ${e}`)}for(const i of e.geo_location_sources??[]){const e=t.states?.[i];e?Ar(i,e.state)?r.push(`Source unavailable: ${i}`):Array.isArray(e.attributes?.entity_ids)||Array.isArray(e.attributes?.containing_entity_ids)||r.push(`Source has no incident list: ${i}`):r.push(`Source not found: ${i}`)}const l=new Set;for(const i of e.geo_location_sources??[]){const e=t.states?.[i];if(!e)continue;const n=e.attributes??{};for(const t of["entity_ids","containing_entity_ids"]){const e=n[t];if(Array.isArray(e))for(const t of e)l.add(t)}}for(const e of a){const i=t.states?.[e];e.startsWith("geo_location.")&&i&&!Ar(e,i.state)&&l.add(e)}const h=Object.entries(t.states??{}).filter(([t])=>t.startsWith("geo_location."));for(const t of s){const e=h.filter(([,e])=>e.attributes?.source===t);if(0===e.length)r.push(`No incidents reported by ${t}; source may be unavailable`);else if(e.every(([,t])=>"unavailable"===t.state))r.push(`Source unavailable: ${t}`);else for(const[t,i]of e){if("unavailable"!==i.state){l.add(t);continue}const e=`Source unavailable: ${t}`;r.includes(e)||r.push(e)}}const c=l.size;let d=0;for(const e of l){const i=t.states?.[e];i&&ur(e,i)||(d+=1)}if(d>0){const t=[0===i&&0===r.length?1===d?"1 incident unresolved":`${d} incidents unresolved`:`${d} of ${c} listed incidents unresolved`,...r];return 0===i?{state:"unavailable",message:t.join(". "),problems:t}:{state:"partial",message:t.join(". "),problems:t}}return r.length>0&&0===i?{state:"unavailable",message:r.join(". "),problems:r}:r.length>0?{state:"partial",message:r.join(". "),problems:r}:0===i?{state:"empty",message:"No incidents",problems:[]}:{state:"populated",message:"No source problems detected",problems:[]}}(this.hass,this._config,e),n=function(t,e){return Ps(e)?"not-configured"===t.state?"Aucune source configurée":"empty"===t.state?"Aucun incident":"populated"===t.state?"Aucun problème de source détecté":0===t.problems.length?t.message:t.problems.map(t=>{for(const[i,n]of Tr){const o=t.match(i);if(o)return n(o,e)}return t}).join(". "):t.message}(i,this.hass.locale);this._sourceStatusMessage!==n&&(this._sourceStatusMessage=n),this._sourceStatusState!==i.state&&(this._sourceStatusState=i.state)}updated(t){if(super.updated(t),this._measureListOverflow(),this._fitNotices(),t.has("_hiddenCount")&&!this._hiddenCount!=!t.get("_hiddenCount")&&(this._hiddenButtonHadFocus&&!this._hiddenCount&&this.shadowRoot?.getElementById("map")?.focus({preventScroll:!0}),this._grouping?.refreshConnectors()),t.has("hass")&&this.hass){const e=t.get("hass");this._stateEventConnection!==this.hass.connection&&this._configureStateTracker(this.hass),this._ensureNativeSourceSubscription();const i=this._stateTracker?.consume()??!e,n=e&&(e.formatEntityName!==this.hass.formatEntityName||e.locale?.language!==this.hass.locale?.language||e.locale?.number_format!==this.hass.locale?.number_format||e.locale?.date_format!==this.hass.locale?.date_format||e.locale?.time_format!==this.hass.locale?.time_format||e.locale?.time_zone!==this.hass.locale?.time_zone||e.config?.time_zone!==this.hass.config?.time_zone),o=this._isDarkMode()!==this._currentDarkMode;o&&this._checkThemeChange(),(o||"homeassistant"===this._config?.tile_provider&&e?.connection!==this.hass.connection)&&(e?.connection!==this.hass.connection&&this._stopHaBasemap(),this._updateTileLayer()),n&&(this._updateTileLayer(),this._zoneManager?.updateLocale?.(this.hass.locale),Es(this.shadowRoot,this.hass.locale),this._boundsManager?.updateLocale(this.hass.locale)),n&&"error"===this._loadingState&&(this._lastErrorWasCast&&void 0!==this._lastErrorType?this._errorMessage=Rr(this._lastErrorType,this.hass.locale):this._lastErrorWasCast||this._errorMessage!==this._lastErrorMessage||void 0===this._lastErrorMessage||(this._errorMessage=this._lastErrorMessage=Ss(Ls.errors.unknown,this.hass.locale))),(i||n)&&this._visibilityGate.request()&&this._updateMapData()}}_observeVisibility(){this._visibilityObserver||"undefined"==typeof IntersectionObserver||(this._visibilityObserver=new IntersectionObserver(t=>{const e=t.some(t=>t.isIntersecting);this._visibilityGate.setVisible(e),e&&this._map&&this._visibilityGate.takePending()&&this._updateMapData()}),this._visibilityObserver.observe(this))}_unobserveVisibility(){this._visibilityObserver?.disconnect(),this._visibilityObserver=void 0,this._visibilityGate.setVisible(!0),this._visibilityGate.takePending()}_configureStateTracker(t){if(!this._config)return;this._stateEventSubscription.stop(),this._stateEventConnection=t.connection;const e=new Ql([...this._config.entity?[this._config.entity]:[],...this._config.entities??[]],this._config.geo_location_sources??[],!1!==this._config.show_zones);this._stateTracker=e,this._stateEventSubscription.start(e=>t.connection.subscribeEvents(e,"state_changed"),t=>e.handle(t),()=>{if(!1!==this._config?.show_zones)for(const i of Object.keys(t.states))i.startsWith("zone.")&&e.seedZone(i);for(const i of this._config?.geo_location_sources??[])e.seedSource(i,t.states[i]?.attributes)})}_ensureNativeSourceSubscription(){this.hass?.connection&&(this._nativeSourceIndex||(this._nativeSourceIndex=new fr(this.hass.states)),this._nativeSourceSubscription.start(this.hass.connection,t=>{const e=t.data?.entity_id;e&&(this._nativeSourceIndex?.apply({entity_id:e,new_state:t.data?.new_state??null}),e.startsWith("geo_location.")&&this._visibilityGate.request()&&this._map&&(this._visibilityGate.takePending(),this._updateMapData()))}))}_checkThemeChange(){const t=this._isDarkMode();t!==this._currentDarkMode&&(this._currentDarkMode=t,this._currentTileConfig=void 0)}disconnectedCallback(){super.disconnectedCallback(),this._removeThemeListener(),this._unobserveVisibility(),void 0!==this._disconnectTimer&&window.clearTimeout(this._disconnectTimer),this._disconnectTimer=window.setTimeout(()=>{this._disconnectTimer=void 0,this.isConnected||(this._stateEventSubscription.stop(),this._stateEventConnection=void 0,this._stateTracker=void 0,this._cleanup())},0)}connectedCallback(){super.connectedCallback(),void 0!==this._disconnectTimer&&(window.clearTimeout(this._disconnectTimer),this._disconnectTimer=void 0,this._map&&this.hass&&this._config&&(this._stateEventConnection!==this.hass.connection&&this._configureStateTracker(this.hass),this._ensureNativeSourceSubscription(),this._updateMapData())),this._addThemeListener(),this._observeVisibility(),this.hasUpdated&&!this._map&&"error"!==this._loadingState&&this._initializeMap()}_addThemeListener(){this._boundThemeHandler=()=>{this._checkThemeChange(),this._map&&this._updateTileLayer()},window.addEventListener("settheme",this._boundThemeHandler),window.addEventListener("theme-changed",this._boundThemeHandler)}_removeThemeListener(){this._boundThemeHandler&&(window.removeEventListener("settheme",this._boundThemeHandler),window.removeEventListener("theme-changed",this._boundThemeHandler),this._boundThemeHandler=void 0)}async _initializeMap(){const t=++this._initRun,e=()=>!this.isConnected||t!==this._initRun,i=Nr();console.log("ABC Emergency Map: Initializing map (v2.1 - Cast compatibility)"+(i?" [Cast Environment]":"")),this._loadingState="loading",this._errorMessage=void 0,this._currentDarkMode=this._isDarkMode();try{if(await ua(),e())return;if(this.shadowRoot&&(await async function(t){if(console.log("ABC Emergency Map: Injecting Leaflet CSS into shadow root"),t.querySelector("style[data-leaflet-css]"))return void console.log("ABC Emergency Map: Leaflet CSS already injected");const e=await ia();if(console.log("ABC Emergency Map: Fetched Leaflet CSS, length:",e.length),t.querySelector("style[data-leaflet-css]"))return;const i=document.createElement("style");i.setAttribute("data-leaflet-css","true"),i.textContent=e,t.insertBefore(i,t.firstChild),console.log("ABC Emergency Map: Leaflet CSS injected successfully")}(this.shadowRoot),e()))return;this._loadingState="ready";const t=await async function(t,e,i,n=10){for(let o=0;o<n;o++){const n=t()?.querySelector(`[id="${e}"]`)??null;if(n)return n;await i(),await new Promise(t=>setTimeout(t,0))}return null}(()=>this.shadowRoot,"map",()=>this.updateComplete);if(e())return;if(!t)throw new Error("Map container not found in shadow DOM");const n=this._getInitialCenter(),o=this._config?.default_zoom??10;this._map=Tn().map(t,{center:n,zoom:o,zoomControl:!0,attributionControl:!0}),function(t){const e=t,i=window.matchMedia?.("(prefers-reduced-motion: reduce)"),n=t=>{t.matches&&e.stop?.()};i?.addEventListener?.("change",n),e.on?.("unload",()=>i?.removeEventListener?.("change",n));const o=e.panBy;o&&(e.panBy=function(t,e){return o.call(this,t,Sa()?{...e,animate:!1}:e)});const s=e._tryAnimatedZoom;s&&(e._tryAnimatedZoom=function(...t){return!Sa()&&s.apply(this,t)});const r=e.options;if(r)for(const t of["inertia","zoomAnimation"]){let e=r[t];Object.defineProperty(r,t,{configurable:!0,enumerable:!0,get:()=>!Sa()&&e,set:t=>{e=t}})}}(this._map),this._updateTileLayer(),this._ensureNativeSourceSubscription(),this._markerManager=new Sr(this._map),this._markerManager.onKeyboardOpen=(t,e)=>this._openFrom(void 0,t,e),this._zoneManager=new La(this._map,this._config,this.hass?.locale),this._boundsManager=new Oa(this._map,this._config,this.hass?.locale),this._boundsManager.addFitControl(),this._boundsManager.onFitEnd=()=>this._placeOpenPopup(),this._boundsManager.onChromePlacement=t=>{this._externalMapChrome=t},this._historyManager=new Fa(this._map,this._config),this._incidentManager=new nl(this._map,this._config),this._incidentManager.onAreaPlacement=()=>{this._markerLimit()&&this._refreshHidden()},this._incidentManager.onAreaActivate=(t,e,i)=>{this._grouping?i?this._grouping.close():this._grouping.openItem(t,e):i?(this._map?.closePopup(),e()?.focus({preventScroll:!0})):this._openFrom(void 0,e,()=>this._incidentManager?.openPolygonPopup(t)??!1)},this._incidentManager.onKeyboardOpen=(t,e)=>this._openFrom(void 0,t,e),this._incidentChanges=new pl(this._map,t,t=>this._changeTargets(t)),this._bindPopupLifecycle(),Es(this.shadowRoot,this.hass?.locale),void 0!==this._config?.marker_min_zoom&&(this._boundZoomHandler=()=>this._updateMarkerZoomVisibility(),this._map.on("zoomend",this._boundZoomHandler),this._zoomListenerAttached=!0,this._updateMarkerZoomVisibility()),this._setupResizeObserver(t),this._handleResize(),this.hass&&(this._configureStateTracker(this.hass),this._visibilityGate.request()&&(this._visibilityGate.takePending(),this._updateMapData())),i&&console.log("ABC Emergency Map: Successfully initialized in Cast environment")}catch(t){if(e())return;if(console.error("ABC Emergency Map: Failed to initialize map:",t),this._loadingState="error",i){const e=function(t){if(!(t instanceof Error))return Zr.UNKNOWN;const e=t.message.toLowerCase();return e.includes("cors")||e.includes("cross-origin")||e.includes("access-control")?Zr.CORS_BLOCKED:e.includes("failed to fetch")||e.includes("network")||e.includes("load")?Zr.RESOURCE_LOAD_FAILED:e.includes("litelement")||e.includes("lit-element")?Zr.LITELEMENT_UNAVAILABLE:Zr.UNKNOWN}(t);this._lastErrorWasCast=!0,this._lastErrorType=e,this._errorMessage=this._lastErrorMessage=Rr(e,this.hass?.locale),console.error(`ABC Emergency Map: Cast error type: ${e}`,t)}else this._lastErrorWasCast=!1,this._errorMessage=this._lastErrorMessage=Ss(Ls.errors.unknown,this.hass?.locale)}}_getInitialCenter(){return void 0!==this.hass?.config?.latitude&&void 0!==this.hass?.config?.longitude?[this.hass.config.latitude,this.hass.config.longitude]:mh}_isDarkMode(){const t=this._config?.dark_mode??ts;if("boolean"==typeof t)return t;switch(t){case"dark":return!0;case"light":return!1;default:return this._detectHADarkMode()}}_detectHADarkMode(){const t=this.hass?.themes;if(void 0!==t?.darkMode)return t.darkMode;if(window.matchMedia?.("(prefers-color-scheme: dark)").matches)return!0;const e=this.hass?.themes?.theme;return!(!e||!e.toLowerCase().includes("dark"))}_updateTileLayer(){if(!this._map||!this._config)return;if("homeassistant"===this._config.tile_provider)return void this._startHaBasemap(this._map);this._stopHaBasemap();const t=this._isDarkMode(),e=ya(this._config,t);if(e.url!==this._currentTileConfig?.url&&(this._failedTileUrl=void 0,this._tileErrors=0),!e.url||this._failedTileUrl===e.url)return this._tileLayer?.remove(),this._tileLayer=void 0,this._currentTileConfig=e,"unconfigured"!==e.issue||this._failedTileUrl?(this._basemapNeutral=!1,void(this._basemapMessage=this._basemapProblem(e.issue))):(this._basemapMessage=void 0,void(this._basemapNeutral=!0));if(this._currentTileConfig&&this._currentTileConfig.url===e.url&&this._currentTileConfig.attribution===e.attribution&&this._currentTileConfig.referrerPolicy===e.referrerPolicy)return;this._tileLayer&&this._tileLayer.remove();const i=Tn().tileLayer(e.url,{attribution:e.attribution,maxZoom:e.maxZoom,...void 0!==e.referrerPolicy?{referrerPolicy:e.referrerPolicy}:{},...void 0!==e.subdomains?{subdomains:e.subdomains}:{}});i.on("tileload",()=>{this._tileErrors=0}),i.on("tileerror",()=>{this._tileLayer!==i||++this._tileErrors<2||(this._failedTileUrl=e.url,i.remove(),this._tileLayer=void 0,this._basemapNeutral=!1,this._basemapMessage=this._basemapProblem())}),this._tileLayer=i.addTo(this._map),this._basemapMessage=void 0,this._basemapNeutral=!1,this._currentTileConfig=e}_basemapProblem(t){const e=ga[this._config?.tile_provider],i=e?.name??"";let n;return n="missing-key"===t?Ts(Ls.basemap.missingKey,this.hass?.locale,{provider:i}):"missing-url"===t?Ss(Ls.basemap.invalidUrl,this.hass?.locale):"unknown"===t?Ss(Ls.basemap.unknownProvider,this.hass?.locale):e?.apiKeyOption?Ts(Ls.basemap.keyedTilesFailed,this.hass?.locale,{provider:i}):Ss(Ls.basemap.noResponse,this.hass?.locale),`${Ss(Ls.basemap.scope,this.hass?.locale)} ${n}`}_startHaBasemap(t){if(this._haBasemapCleanup)return;this._currentTileConfig=void 0,this._failedTileUrl=void 0,this._tileLayer?.remove(),this._tileLayer=void 0,this._basemapNeutral=!1,this._basemapMessage=void 0;const e=function(t,e){if(t?.connection&&/^https?:$/.test(e.protocol))try{const i=new URL(t.hassUrl?.(ba)??"",e.href);if(i.origin!==e.origin||i.username||i.password||decodeURI(i.pathname)!==ba||i.search||i.hash)return;return`${e.origin}${ba}`}catch{return}}(this.hass,window.location);if(!e)return void(this._haBasemap="unavailable");let i,n=!0,o=!1,s=!1;const r=new xa(this.hass.connection,a=>{if(!n)return;const l=a||s;s=!1,i?l&&i.redraw():(i=_a(t,e,r,t=>{n&&(this._haBasemap=t,"ready"===t&&(o=!1))},()=>{n&&!o&&(o=!0,s=!0,r.refresh().catch(()=>{}))}),this._tileLayer=i.layer)}),a=()=>{n&&(s=!0,r.refresh().catch(()=>{n&&!i&&(this._haBasemap="unavailable")}))};this._haBasemapCleanup=()=>{n=!1,r.dispose(),i?.dispose(),i&&this._tileLayer===i.layer&&(this._tileLayer=void 0)},this._haBasemapRetry=a,this._haBasemap="loading",a()}_stopHaBasemap(){this._haBasemapCleanup?.(),this._haBasemapCleanup=void 0,this._haBasemapRetry=void 0,this._haBasemap=void 0}_setupResizeObserver(t){this._resizeObserver&&this._resizeObserver.disconnect(),this._resizeObserver=new ResizeObserver(()=>{this._resizeDebounce&&window.clearTimeout(this._resizeDebounce),this._resizeDebounce=window.setTimeout(()=>{this._handleResize()},100)}),this._resizeContainer=t,this._resizeObserver.observe(t)}_handleResize(){if(!this._map||!this._resizeContainer)return;const t=this._resizeContainer.clientWidth,e=this._resizeContainer.clientHeight;if(0===t||0===e)return;const i=`${t}x${e}`;if(i===this._lastInvalidatedSize)return;const n=this._resizeContainer.parentElement;this._heldWidth!==this.offsetWidth&&n?.style.removeProperty("--map-held-flex");const o=void 0!==this._lastInvalidatedSize&&!this._lastInvalidatedSize.startsWith(`${t}x`);this._map.invalidateSize({animate:!1}),this._lastInvalidatedSize=i,this._syncFitSuppression(),o&&this._boundsManager?.refitAfterWidthChange(),o&&this._boundsManager?.hasManualCamera||this._placeOpenPopup(),this._scheduleFocusReveal(),this._fitNotices(),this._measureListOverflow()}_placeOpenPopup(){this._map?.eachLayer?.(t=>{const e=t.getPopup?.();e?.isOpen()&&(Vs(this._map,e,{minimal:!0}),Rs(e.getElement?.()))})}_cleanup(){if(bs(this._map?.getContainer?.()),this._stopHaBasemap(),window.clearTimeout(this._hiddenTimer),this._hiddenTimer=void 0,this._resetShowHidden(),this._mapIncidents=[],window.clearTimeout(this._zoomGestureTimer),this._zoomGesture=!1,this._lastZoomMessage="",this._lastNotice="markers",this._hiddenNow=0,this._hiddenSettled=!1,this._hiddenCount=0,this._incidentChanges?.destroy(),this._incidentChanges=void 0,this._grouping?.destroy(),this._grouping=void 0,this._resizeDebounce&&(window.clearTimeout(this._resizeDebounce),this._resizeDebounce=void 0),this._resizeObserver&&(this._resizeObserver.disconnect(),this._resizeObserver=void 0),this._tileLayer&&(this._tileLayer.remove(),this._tileLayer=void 0),this._nativeSourceSubscription.stop(),this._nativeSourceIndex=void 0,this._markerManager&&(this._markerManager.destroy(),this._markerManager=void 0),this._zoneManager&&(this._zoneManager.destroy(),this._zoneManager=void 0),this._boundsManager&&(this._boundsManager.destroy(),this._boundsManager=void 0),this._historyManager&&(this._historyManager.destroy(),this._historyManager=void 0),this._incidentManager&&(this._incidentManager.destroy(),this._incidentManager=void 0),this._currentTileConfig=void 0,this._map&&this._boundZoomHandler&&(this._map.off("zoomend",this._boundZoomHandler),this._boundZoomHandler=void 0,this._zoomListenerAttached=!1),this._map){const t=this._map;t._animatingZoom&&(t._animatingZoom=!1),t.remove(),this._map=void 0}}async _retryLoad(){await this._initializeMap()}_updateMarkerZoomVisibility(){if(!this._map||!this._markerManager||!this._config)return;if(void 0===this._config.marker_min_zoom)return;if(this._markerManager.setZoomVisibility(this._markersShown()),this._growSmallAreas())return void this._updateMapData();const t=this._incidentManager?.replaceOpeners?.(this._markersShown()?this._extraMarkers:new Set);t&&this._markerManager.elementFor(t)?.focus({preventScroll:!0}),this._refreshHidden()}_announceChange(t){this._liveRegion||(this._liveRegion=this.shadowRoot?.getElementById("accessibility-live-region")),this._liveRegion&&t&&(this._liveRegion.textContent="",requestAnimationFrame(()=>{this._liveRegion&&(this._liveRegion.textContent=t)}))}_changeTargets(t){const e=[],i=this._incidentManager?.openerElement(t),n=this._incidentManager?.geometryFor(t);i&&n&&e.push({anchor:i,opener:i,geometry:n});const o=this._grouping?.changeTarget(t)??this._markerManager?.changeTarget(t);return o&&e.push(o),e}_updateMapData(){if(!this._map||!this.hass||!this._config)return;if(this._zoneManager){this._zoneManager.updateConfig(this._config);const t=function(t,e){const i=[];for(const n of e??Object.keys(t.states).filter(ka)){if(!ka(n))continue;const e=Ca(n,t.states[n]);e&&i.push(e)}return i}(this.hass,this._stateTracker?.getZoneIds());this._zoneManager.updateZones(t)}this._syncGrouping(),this._grouping?.captureFocus();const t=this._markerManager?gr(this.hass,this._config,this._nativeSourceIndex):[],e=this._config.hide_markers_for_polygons??true,i=!1!==this._config.show_warning_levels,n=this._config.marker_polygon_threshold,o=this._markerManager?function(t,e,i){const n=[];e.entity&&n.push(e.entity),e.entities&&n.push(...e.entities),e.geo_location_sources&&e.geo_location_sources.length>0&&n.push(...mr(t,e.geo_location_sources));const o=e.native_geo_location_sources??[];o.length>0&&i&&n.push(..._r(i,o));const s=new Set;for(const e of n){if(!e.startsWith("geo_location."))continue;const i=t.states[e];i&&"unavailable"!==i.state&&s.add(e)}return[...s]}(this.hass,this._config,this._nativeSourceIndex):[];if(this._badgeState=this._badgeTracker.update(o),this._incidentRows=ql(this._config)?Vl(this.hass,o):[],this._incidentManager){this._incidentManager.updateConfig(this._config);const e=t.map(t=>t.entityId);this._incidentManager.setPolygonsEnabled(i),this._incidentManager.updatePolygonsForEntities(this.hass,e)}this._mapIncidents=t.filter(t=>"geo_location"===t.domain).map(t=>{const e=this._incidentManager?.geometryFor(t.entityId);return{id:t.entityId,position:[t.latitude,t.longitude],areaSize:e?wl(e):0}}),this._entityData=new Map(t.map(t=>[t.entityId,t])),this._growSmallAreas();const s=new Set,r=t=>(this._smallAreas.has(t)&&s.add(t),s.has(t)),a=e&&i?t.filter(t=>{const e=this._incidentManager?.geometryFor(t.entityId);if(!e)return!0;if(void 0!==n){const i=Pr.getExtent(t.entityId,e);return i>=n?(console.log("ABC Emergency Map: Large polygon, showing marker:",t.entityId,"extent:",Math.round(i),"m"),!0):(console.log("ABC Emergency Map: Small polygon, hiding marker:",t.entityId,"extent:",Math.round(i),"m, threshold:",n,"m"),r(t.entityId))}return console.log("ABC Emergency Map: Skipping marker for polygon entity:",t.entityId,"type:",e.type),r(t.entityId)}):t;if(void 0!==n){const e=new Set(t.map(t=>t.entityId));Pr.cleanup(e)}if(this._extraMarkers=s,this._markerManager){this._grouping?.setMarkersVisible(this._markersShown()),this._grouping?.update(t,{config:this._config,locale:this.hass.locale,timeZone:this.hass.config?.time_zone,markers:new Set(a.map(t=>t.entityId))}),this._markerManager.updateMarkers(this._grouping?[]:a,this._config,this.hass.locale,this.hass.config?.time_zone);const e=this._markerManager.markerCount;if(this._previousMarkerCount=e,void 0===this._markerLimit()){const t=e?this._markerText(e):"";t!==this._lastZoomMessage&&(this._lastZoomMessage=t,this._lastNotice="markers",t&&this._announceChange(t))}this._updateMarkerZoomVisibility(),this._incidentChanges?.update(o.flatMap(t=>{const e=this.hass.states[t];return e?[e]:[]}),this._config,this.hass.locale)}if(this._historyManager){this._historyManager.updateConfig(this._config);const t=a.map(t=>t.entityId).filter(t=>!s.has(t));this._historyManager.updateTrails(this.hass,t)}if(this._boundsManager){const t=this._map?.getContainer?.()?.querySelector?.(".leaflet-overlay-pane > svg");t&&t.setAttribute("role","presentation"),this._boundsManager.updateConfig(this._ignoreMinZoom?{...this._config,marker_min_zoom:void 0}:this._config);const e=[],i=t=>a.filter(e=>t(e.entityId)).map(t=>[t.latitude,t.longitude]);if(this._markerManager){const t=t=>!s.has(t);e.push(...this._grouping?i(t):this._markerManager.getMarkerPositions(t))}const n={pins:[...e],areas:this._incidentManager?.getAreaBounds()??[]};this._zoneManager&&e.push(...this._zoneManager.getZonePositions());const o=this._incidentManager?.getPolygonBounds(),r=t=>!t.startsWith("geo_location.")||function(t,e){const i=t.event_type;return"string"!=typeof i||!e.fit_excluded_event_types?.includes(i)}(this.hass.states[t]?.attributes??{},this._config),l=t=>r(t)&&!s.has(t),h=this._grouping?i(l):this._markerManager?.getMarkerPositions(l)??[];h.push(...this._zoneManager?.getZonePositions()??[]);const c=this._incidentManager?.getPolygonBounds(r);this._boundsManager.updateFitInputs(h,c,e,o,n)}this._scheduleFocusReveal()}getCardSize(){return this._config?6+(this._config.title?1:0)+(this._markerLimit()?1:0)+(Jl(this._config)?1:0)+(ql(this._config)?4:0):6}getGridOptions(){return{columns:12,rows:"auto",min_columns:9,min_rows:(this._config&&ql(this._config)?8:5)+(this._config&&Jl(this._config)?1:0)+(this._markerLimit()?1:0)}}static getConfigElement(){return document.createElement(ih)}static getStubConfig(){return{type:"custom:abc-emergency-map-card",title:"ABC Emergency Map"}}};t([Ho({attribute:!1})],fh.prototype,"hass",void 0),t([Ho({reflect:!0})],fh.prototype,"layout",void 0),t([Fo()],fh.prototype,"_config",void 0),t([Fo()],fh.prototype,"_loadingState",void 0),t([Fo()],fh.prototype,"_errorMessage",void 0),t([Fo()],fh.prototype,"_sourceStatusMessage",void 0),t([Fo()],fh.prototype,"_sourceStatusState",void 0),t([Fo()],fh.prototype,"_currentDarkMode",void 0),t([Fo()],fh.prototype,"_basemapMessage",void 0),t([Fo()],fh.prototype,"_basemapNeutral",void 0),t([Fo()],fh.prototype,"_haBasemap",void 0),t([Fo()],fh.prototype,"_popupOpen",void 0),t([Fo()],fh.prototype,"_badgeState",void 0),t([Fo()],fh.prototype,"_incidentRows",void 0),t([Fo()],fh.prototype,"_incidentOverflow",void 0),t([Fo()],fh.prototype,"_externalMapChrome",void 0),t([Fo()],fh.prototype,"_hiddenCount",void 0),t([Fo()],fh.prototype,"_ignoreMinZoom",void 0),t([Fo()],fh.prototype,"_showBusy",void 0),t([Fo()],fh.prototype,"_viewIsEmpty",void 0),t([Fo()],fh.prototype,"_labelMeetsControl",void 0),fh=t([Zo("abc-emergency-map-card")],fh),window.customCards=window.customCards||[],window.customCards.push({type:"abc-emergency-map-card",name:"ABC Emergency Map Card",description:"Display ABC Emergency incident polygons on a Leaflet map with Australian Warning System colors",preview:!0,getEntitySuggestion:(t,e)=>function(t,e){if(Wo.test(e)){const i=t.states[e];if(!i)return null;const{latitude:n,longitude:o}=i.attributes;return"number"!=typeof n||"number"!=typeof o||!Number.isFinite(n)||!Number.isFinite(o)||n<-90||n>90||o<-180||o>180?null:{config:{type:"custom:abc-emergency-map-card",entities:[e]}}}if(!qo.test(e))return null;const i=t.states[e];if(!i)return null;const n=i.attributes,o=["entity_ids","containing_entity_ids"].filter(t=>Object.prototype.hasOwnProperty.call(n,t));if(0===o.length)return null;for(const t of o){const e=n[t];if(!Array.isArray(e)||!e.every(t=>"string"==typeof t&&Wo.test(t)))return null}return{config:{type:"custom:abc-emergency-map-card",geo_location_sources:[e]}}}(t,e)});export{bo as A,wa as N,t as _,In as a,vo as b,zs as c,fr as d,os as e,Ps as f,ns as g,Fo as h,Oo as i,fh as j,Ho as n,Ko as r,Zo as t,hs as v};
//# sourceMappingURL=abc-emergency-map-card-sOPS2EKn.js.map
