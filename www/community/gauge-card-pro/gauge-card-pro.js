var e=Object.create,t=Object.defineProperty,n=Object.getOwnPropertyDescriptor,r=Object.getOwnPropertyNames,i=Object.getPrototypeOf,a=Object.prototype.hasOwnProperty,o=(e,t,n)=>()=>{if(n)throw n[0];try{return e&&(t=e(e=0)),t}catch(e){throw n=[e],e}},s=(e,t)=>()=>(t||(e((t={exports:{}}).exports,t,t.exports),e=null),t.exports),c=(e,n)=>{let r=Object.setPrototypeOf({},null);for(var i in e)t(r,i,{get:e[i],enumerable:!0});return n&1||t(r,Symbol.toStringTag,{value:`Module`}),n&2?r:Object.preventExtensions(r)},l=(e,i,o,s)=>{if(i&&typeof i==`object`||typeof i==`function`)for(let c of r(i))!a.call(e,c)&&c!==o&&(s=n(i,c),t(e,c,{get:s&&s.get&&!s.configurable?s.get:()=>i[c],enumerable:!s||s.enumerable}));return e},u=(n,r,o)=>(o=n==null?{}:e(i(n)),l(r||!n||!n.__esModule||!a.call(n,`default`)?t(o,`default`,{value:n,enumerable:!0}):o,n)),d=/* @__PURE__ */ (e=>typeof require<`u`?require:typeof Proxy<`u`?new Proxy(e,{get:(e,t)=>(typeof require<`u`?require:e)[t]}):e)(function(e){if(typeof require<`u`)return require.apply(this,arguments);throw Error('Calling `require` for "'+e+"\" in an environment that doesn't expose the `require` function. See https://rolldown.rs/in-depth/bundling-cjs#require-external-modules for more details.")}),f=/* @__PURE__ */ s(((e,t)=>{var n;(function(r){var i;typeof e==`object`?t.exports=r():typeof n==`function`&&n.amd?n(r):(typeof window<`u`?i=window:typeof global<`u`?i=global:typeof self<`u`&&(i=self),i.objectHash=r())})(function(){return function e(t,n,r){function i(o,s){if(!n[o]){if(!t[o]){var c=typeof d==`function`&&d;if(!s&&c)return c(o,!0);if(a)return a(o,!0);throw Error(`Cannot find module '`+o+`'`)}s=n[o]={exports:{}},t[o][0].call(s.exports,function(e){return i(t[o][1][e]||e)},s,s.exports,e,t,n,r)}return n[o].exports}for(var a=typeof d==`function`&&d,o=0;o<r.length;o++)i(r[o]);return i}({1:[function(e,t,n){(function(r,i,a,o,s,c,l,u,d){var f=e(`crypto`);function p(e,t){t=g(e,t);var n;return(n=t.algorithm===`passthrough`?new y:f.createHash(t.algorithm)).write===void 0&&(n.write=n.update,n.end=n.update),v(t,n).dispatch(e),n.update||n.end(``),n.digest?n.digest(t.encoding===`buffer`?void 0:t.encoding):(e=n.read(),t.encoding===`buffer`?e:e.toString(t.encoding))}(n=t.exports=p).sha1=function(e){return p(e)},n.keys=function(e){return p(e,{excludeValues:!0,algorithm:`sha1`,encoding:`hex`})},n.MD5=function(e){return p(e,{algorithm:`md5`,encoding:`hex`})},n.keysMD5=function(e){return p(e,{algorithm:`md5`,encoding:`hex`,excludeValues:!0})};var m=f.getHashes?f.getHashes().slice():[`sha1`,`md5`],h=(m.push(`passthrough`),[`buffer`,`hex`,`binary`,`base64`]);function g(e,t){var n={};if(n.algorithm=(t||={}).algorithm||`sha1`,n.encoding=t.encoding||`hex`,n.excludeValues=!!t.excludeValues,n.algorithm=n.algorithm.toLowerCase(),n.encoding=n.encoding.toLowerCase(),n.ignoreUnknown=!0===t.ignoreUnknown,n.respectType=!1!==t.respectType,n.respectFunctionNames=!1!==t.respectFunctionNames,n.respectFunctionProperties=!1!==t.respectFunctionProperties,n.unorderedArrays=!0===t.unorderedArrays,n.unorderedSets=!1!==t.unorderedSets,n.unorderedObjects=!1!==t.unorderedObjects,n.replacer=t.replacer||void 0,n.excludeKeys=t.excludeKeys||void 0,e===void 0)throw Error(`Object argument required.`);for(var r=0;r<m.length;++r)m[r].toLowerCase()===n.algorithm.toLowerCase()&&(n.algorithm=m[r]);if(m.indexOf(n.algorithm)===-1)throw Error(`Algorithm "`+n.algorithm+`"  not supported. supported values: `+m.join(`, `));if(h.indexOf(n.encoding)===-1&&n.algorithm!==`passthrough`)throw Error(`Encoding "`+n.encoding+`"  not supported. supported values: `+h.join(`, `));return n}function _(e){if(typeof e==`function`)return/^function\s+\w*\s*\(\s*\)\s*{\s+\[native code\]\s+}$/i.exec(Function.prototype.toString.call(e))!=null}function v(e,t,n){n||=[];function r(e){return t.update?t.update(e,`utf8`):t.write(e,`utf8`)}return{dispatch:function(t){return this[`_`+((t=e.replacer?e.replacer(t):t)===null?`null`:typeof t)](t)},_object:function(t){var i,o=Object.prototype.toString.call(t),s=/\[object (.*)\]/i.exec(o);if(s=(s=s?s[1]:`unknown:[`+o+`]`).toLowerCase(),0<=(o=n.indexOf(t)))return this.dispatch(`[CIRCULAR:`+o+`]`);if(n.push(t),a!==void 0&&a.isBuffer&&a.isBuffer(t))return r(`buffer:`),r(t);if(s===`object`||s===`function`||s===`asyncfunction`)return o=Object.keys(t),e.unorderedObjects&&(o=o.sort()),!1===e.respectType||_(t)||o.splice(0,0,`prototype`,`__proto__`,`constructor`),e.excludeKeys&&(o=o.filter(function(t){return!e.excludeKeys(t)})),r(`object:`+o.length+`:`),i=this,o.forEach(function(n){i.dispatch(n),r(`:`),e.excludeValues||i.dispatch(t[n]),r(`,`)});if(!this[`_`+s]){if(e.ignoreUnknown)return r(`[`+s+`]`);throw Error(`Unknown object type "`+s+`"`)}this[`_`+s](t)},_array:function(t,i){i=i===void 0?!1!==e.unorderedArrays:i;var a=this;if(r(`array:`+t.length+`:`),!i||t.length<=1)return t.forEach(function(e){return a.dispatch(e)});var o=[],i=t.map(function(t){var r=new y,i=n.slice();return v(e,r,i).dispatch(t),o=o.concat(i.slice(n.length)),r.read().toString()});return n=n.concat(o),i.sort(),this._array(i,!1)},_date:function(e){return r(`date:`+e.toJSON())},_symbol:function(e){return r(`symbol:`+e.toString())},_error:function(e){return r(`error:`+e.toString())},_boolean:function(e){return r(`bool:`+e.toString())},_string:function(e){r(`string:`+e.length+`:`),r(e.toString())},_function:function(t){r(`fn:`),_(t)?this.dispatch(`[native]`):this.dispatch(t.toString()),!1!==e.respectFunctionNames&&this.dispatch(`function-name:`+String(t.name)),e.respectFunctionProperties&&this._object(t)},_number:function(e){return r(`number:`+e.toString())},_xml:function(e){return r(`xml:`+e.toString())},_null:function(){return r(`Null`)},_undefined:function(){return r(`Undefined`)},_regexp:function(e){return r(`regex:`+e.toString())},_uint8array:function(e){return r(`uint8array:`),this.dispatch(Array.prototype.slice.call(e))},_uint8clampedarray:function(e){return r(`uint8clampedarray:`),this.dispatch(Array.prototype.slice.call(e))},_int8array:function(e){return r(`int8array:`),this.dispatch(Array.prototype.slice.call(e))},_uint16array:function(e){return r(`uint16array:`),this.dispatch(Array.prototype.slice.call(e))},_int16array:function(e){return r(`int16array:`),this.dispatch(Array.prototype.slice.call(e))},_uint32array:function(e){return r(`uint32array:`),this.dispatch(Array.prototype.slice.call(e))},_int32array:function(e){return r(`int32array:`),this.dispatch(Array.prototype.slice.call(e))},_float32array:function(e){return r(`float32array:`),this.dispatch(Array.prototype.slice.call(e))},_float64array:function(e){return r(`float64array:`),this.dispatch(Array.prototype.slice.call(e))},_arraybuffer:function(e){return r(`arraybuffer:`),this.dispatch(new Uint8Array(e))},_url:function(e){return r(`url:`+e.toString())},_map:function(t){return r(`map:`),t=Array.from(t),this._array(t,!1!==e.unorderedSets)},_set:function(t){return r(`set:`),t=Array.from(t),this._array(t,!1!==e.unorderedSets)},_file:function(e){return r(`file:`),this.dispatch([e.name,e.size,e.type,e.lastModfied])},_blob:function(){if(e.ignoreUnknown)return r(`[blob]`);throw Error(`Hashing Blob objects is currently not supported
(see https://github.com/puleos/object-hash/issues/26)
Use "options.replacer" or "options.ignoreUnknown"
`)},_domwindow:function(){return r(`domwindow`)},_bigint:function(e){return r(`bigint:`+e.toString())},_process:function(){return r(`process`)},_timer:function(){return r(`timer`)},_pipe:function(){return r(`pipe`)},_tcp:function(){return r(`tcp`)},_udp:function(){return r(`udp`)},_tty:function(){return r(`tty`)},_statwatcher:function(){return r(`statwatcher`)},_securecontext:function(){return r(`securecontext`)},_connection:function(){return r(`connection`)},_zlib:function(){return r(`zlib`)},_context:function(){return r(`context`)},_nodescript:function(){return r(`nodescript`)},_httpparser:function(){return r(`httpparser`)},_dataview:function(){return r(`dataview`)},_signal:function(){return r(`signal`)},_fsevent:function(){return r(`fsevent`)},_tlswrap:function(){return r(`tlswrap`)}}}function y(){return{buf:``,write:function(e){this.buf+=e},end:function(e){this.buf+=e},read:function(){return this.buf}}}n.writeToStream=function(e,t,n){return n===void 0&&(n=t,t={}),v(t=g(e,t),n).dispatch(e)}}).call(this,e(`lYpoI2`),typeof self<`u`?self:typeof window<`u`?window:{},e(`buffer`).Buffer,arguments[3],arguments[4],arguments[5],arguments[6],`/fake_9a5aa49d.js`,`/`)},{buffer:3,crypto:5,lYpoI2:11}],2:[function(e,t,n){(function(e,t,r,i,a,o,s,c,l){(function(e){var t=typeof Uint8Array<`u`?Uint8Array:Array,n=43,r=47,i=48,a=97,o=65,s=45,c=95;function l(e){return(e=e.charCodeAt(0))===n||e===s?62:e===r||e===c?63:e<i?-1:e<i+10?e-i+26+26:e<o+26?e-o:e<a+26?e-a+26:void 0}e.toByteArray=function(e){var n,r;if(0<e.length%4)throw Error(`Invalid string. Length must be a multiple of 4`);var i=e.length,i=e.charAt(i-2)===`=`?2:+(e.charAt(i-1)===`=`),a=new t(3*e.length/4-i),o=0<i?e.length-4:e.length,s=0;function c(e){a[s++]=e}for(n=0;n<o;n+=4)c((0xff0000&(r=l(e.charAt(n))<<18|l(e.charAt(n+1))<<12|l(e.charAt(n+2))<<6|l(e.charAt(n+3))))>>16),c((65280&r)>>8),c(255&r);return i==2?c(255&(r=l(e.charAt(n))<<2|l(e.charAt(n+1))>>4)):i==1&&(c((r=l(e.charAt(n))<<10|l(e.charAt(n+1))<<4|l(e.charAt(n+2))>>2)>>8&255),c(255&r)),a},e.fromByteArray=function(e){var t,n,r,i,a=e.length%3,o=``;function s(e){return`ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/`.charAt(e)}for(t=0,r=e.length-a;t<r;t+=3)n=(e[t]<<16)+(e[t+1]<<8)+e[t+2],o+=s((i=n)>>18&63)+s(i>>12&63)+s(i>>6&63)+s(63&i);switch(a){case 1:o=(o+=s((n=e[e.length-1])>>2))+s(n<<4&63)+`==`;break;case 2:o=(o=(o+=s((n=(e[e.length-2]<<8)+e[e.length-1])>>10))+s(n>>4&63))+s(n<<2&63)+`=`}return o}})(n===void 0?this.base64js={}:n)}).call(this,e(`lYpoI2`),typeof self<`u`?self:typeof window<`u`?window:{},e(`buffer`).Buffer,arguments[3],arguments[4],arguments[5],arguments[6],`/node_modules/gulp-browserify/node_modules/base64-js/lib/b64.js`,`/node_modules/gulp-browserify/node_modules/base64-js/lib`)},{buffer:3,lYpoI2:11}],3:[function(e,t,n){(function(t,r,i,a,o,s,c,l,u){var d=e(`base64-js`),f=e(`ieee754`);function i(e,t,n){if(!(this instanceof i))return new i(e,t,n);var r,a,o,s,c=typeof e;if(t===`base64`&&c==`string`)for(e=(s=e).trim?s.trim():s.replace(/^\s+|\s+$/g,``);e.length%4!=0;)e+=`=`;if(c==`number`)r=ce(e);else if(c==`string`)r=i.byteLength(e,t);else{if(c!=`object`)throw Error(`First argument needs to be a number, array or string.`);r=ce(e.length)}if(i._useTypedArrays?a=i._augment(new Uint8Array(r)):((a=this).length=r,a._isBuffer=!0),i._useTypedArrays&&typeof e.byteLength==`number`)a._set(e);else if(le(s=e)||i.isBuffer(s)||s&&typeof s==`object`&&typeof s.length==`number`)for(o=0;o<r;o++)i.isBuffer(e)?a[o]=e.readUInt8(o):a[o]=e[o];else if(c==`string`)a.write(e,0,t);else if(c==`number`&&!i._useTypedArrays&&!n)for(o=0;o<r;o++)a[o]=0;return a}function p(e,t,n,r){return i._charsWritten=pe(function(e){for(var t=[],n=0;n<e.length;n++)t.push(255&e.charCodeAt(n));return t}(t),e,n,r)}function m(e,t,n,r){return i._charsWritten=pe(function(e){for(var t,n,r=[],i=0;i<e.length;i++)n=e.charCodeAt(i),t=n>>8,n%=256,r.push(n),r.push(t);return r}(t),e,n,r)}function h(e,t,n){var r=``;n=Math.min(e.length,n);for(var i=t;i<n;i++)r+=String.fromCharCode(e[i]);return r}function g(e,t,n,r){r||(S(typeof n==`boolean`,`missing or invalid endian`),S(t!=null,`missing offset`),S(t+1<e.length,`Trying to read beyond buffer length`));var i,r=e.length;if(!(r<=t))return n?(i=e[t],t+1<r&&(i|=e[t+1]<<8)):(i=e[t]<<8,t+1<r&&(i|=e[t+1])),i}function _(e,t,n,r){r||(S(typeof n==`boolean`,`missing or invalid endian`),S(t!=null,`missing offset`),S(t+3<e.length,`Trying to read beyond buffer length`));var i,r=e.length;if(!(r<=t))return n?(t+2<r&&(i=e[t+2]<<16),t+1<r&&(i|=e[t+1]<<8),i|=e[t],t+3<r&&(i+=e[t+3]<<24>>>0)):(t+1<r&&(i=e[t+1]<<16),t+2<r&&(i|=e[t+2]<<8),t+3<r&&(i|=e[t+3]),i+=e[t]<<24>>>0),i}function v(e,t,n,r){if(r||(S(typeof n==`boolean`,`missing or invalid endian`),S(t!=null,`missing offset`),S(t+1<e.length,`Trying to read beyond buffer length`)),!(e.length<=t))return r=g(e,t,n,!0),32768&r?-1*(65535-r+1):r}function y(e,t,n,r){if(r||(S(typeof n==`boolean`,`missing or invalid endian`),S(t!=null,`missing offset`),S(t+3<e.length,`Trying to read beyond buffer length`)),!(e.length<=t))return r=_(e,t,n,!0),0x80000000&r?-1*(0xffffffff-r+1):r}function b(e,t,n,r){return r||(S(typeof n==`boolean`,`missing or invalid endian`),S(t+3<e.length,`Trying to read beyond buffer length`)),f.read(e,t,n,23,4)}function ee(e,t,n,r){return r||(S(typeof n==`boolean`,`missing or invalid endian`),S(t+7<e.length,`Trying to read beyond buffer length`)),f.read(e,t,n,52,8)}function te(e,t,n,r,i){if(i||(S(t!=null,`missing value`),S(typeof r==`boolean`,`missing or invalid endian`),S(n!=null,`missing offset`),S(n+1<e.length,`trying to write beyond buffer length`),he(t,65535)),!((i=e.length)<=n))for(var a=0,o=Math.min(i-n,2);a<o;a++)e[n+a]=(t&255<<8*(r?a:1-a))>>>8*(r?a:1-a)}function ne(e,t,n,r,i){if(i||(S(t!=null,`missing value`),S(typeof r==`boolean`,`missing or invalid endian`),S(n!=null,`missing offset`),S(n+3<e.length,`trying to write beyond buffer length`),he(t,0xffffffff)),!((i=e.length)<=n))for(var a=0,o=Math.min(i-n,4);a<o;a++)e[n+a]=t>>>8*(r?a:3-a)&255}function re(e,t,n,r,i){i||(S(t!=null,`missing value`),S(typeof r==`boolean`,`missing or invalid endian`),S(n!=null,`missing offset`),S(n+1<e.length,`Trying to write beyond buffer length`),ge(t,32767,-32768)),e.length<=n||te(e,0<=t?t:65535+t+1,n,r,i)}function ie(e,t,n,r,i){i||(S(t!=null,`missing value`),S(typeof r==`boolean`,`missing or invalid endian`),S(n!=null,`missing offset`),S(n+3<e.length,`Trying to write beyond buffer length`),ge(t,0x7fffffff,-0x80000000)),e.length<=n||ne(e,0<=t?t:0xffffffff+t+1,n,r,i)}function ae(e,t,n,r,i){i||(S(t!=null,`missing value`),S(typeof r==`boolean`,`missing or invalid endian`),S(n!=null,`missing offset`),S(n+3<e.length,`Trying to write beyond buffer length`),_e(t,34028234663852886e22,-34028234663852886e22)),e.length<=n||f.write(e,t,n,r,23,4)}function oe(e,t,n,r,i){i||(S(t!=null,`missing value`),S(typeof r==`boolean`,`missing or invalid endian`),S(n!=null,`missing offset`),S(n+7<e.length,`Trying to write beyond buffer length`),_e(t,17976931348623157e292,-17976931348623157e292)),e.length<=n||f.write(e,t,n,r,52,8)}n.Buffer=i,n.SlowBuffer=i,n.INSPECT_MAX_BYTES=50,i.poolSize=8192,i._useTypedArrays=function(){try{var e=new Uint8Array(/* @__PURE__ */ new ArrayBuffer(0));return e.foo=function(){return 42},e.foo()===42&&typeof e.subarray==`function`}catch{return!1}}(),i.isEncoding=function(e){switch(String(e).toLowerCase()){case`hex`:case`utf8`:case`utf-8`:case`ascii`:case`binary`:case`base64`:case`raw`:case`ucs2`:case`ucs-2`:case`utf16le`:case`utf-16le`:return!0;default:return!1}},i.isBuffer=function(e){return!(e==null||!e._isBuffer)},i.byteLength=function(e,t){var n;switch(e+=``,t||`utf8`){case`hex`:n=e.length/2;break;case`utf8`:case`utf-8`:n=de(e).length;break;case`ascii`:case`binary`:case`raw`:n=e.length;break;case`base64`:n=fe(e).length;break;case`ucs2`:case`ucs-2`:case`utf16le`:case`utf-16le`:n=2*e.length;break;default:throw Error(`Unknown encoding`)}return n},i.concat=function(e,t){if(S(le(e),`Usage: Buffer.concat(list, [totalLength])
list should be an Array.`),e.length===0)return new i(0);if(e.length===1)return e[0];if(typeof t!=`number`)for(a=t=0;a<e.length;a++)t+=e[a].length;for(var n=new i(t),r=0,a=0;a<e.length;a++){var o=e[a];o.copy(n,r),r+=o.length}return n},i.prototype.write=function(e,t,n,r){isFinite(t)?isFinite(n)||(r=n,n=void 0):(l=r,r=t,t=n,n=l),t=Number(t)||0;var a,o,s,c,l=this.length-t;switch((!n||l<(n=Number(n)))&&(n=l),r=String(r||`utf8`).toLowerCase()){case`hex`:a=function(e,t,n,r){n=Number(n)||0;var a=e.length-n;(!r||a<(r=Number(r)))&&(r=a),S((a=t.length)%2==0,`Invalid hex string`),a/2<r&&(r=a/2);for(var o=0;o<r;o++){var s=parseInt(t.substr(2*o,2),16);S(!isNaN(s),`Invalid hex string`),e[n+o]=s}return i._charsWritten=2*o,o}(this,e,t,n);break;case`utf8`:case`utf-8`:o=this,s=t,c=n,a=i._charsWritten=pe(de(e),o,s,c);break;case`ascii`:case`binary`:a=p(this,e,t,n);break;case`base64`:o=this,s=t,c=n,a=i._charsWritten=pe(fe(e),o,s,c);break;case`ucs2`:case`ucs-2`:case`utf16le`:case`utf-16le`:a=m(this,e,t,n);break;default:throw Error(`Unknown encoding`)}return a},i.prototype.toString=function(e,t,n){var r,i,a,o,s=this;if(e=String(e||`utf8`).toLowerCase(),t=Number(t)||0,(n=n===void 0?s.length:Number(n))===t)return``;switch(e){case`hex`:r=function(e,t,n){var r=e.length;(!t||t<0)&&(t=0),(!n||n<0||r<n)&&(n=r);for(var i=``,a=t;a<n;a++)i+=ue(e[a]);return i}(s,t,n);break;case`utf8`:case`utf-8`:r=function(e,t,n){var r=``,i=``;n=Math.min(e.length,n);for(var a=t;a<n;a++)e[a]<=127?(r+=me(i)+String.fromCharCode(e[a]),i=``):i+=`%`+e[a].toString(16);return r+me(i)}(s,t,n);break;case`ascii`:case`binary`:r=h(s,t,n);break;case`base64`:i=s,o=n,r=(a=t)===0&&o===i.length?d.fromByteArray(i):d.fromByteArray(i.slice(a,o));break;case`ucs2`:case`ucs-2`:case`utf16le`:case`utf-16le`:r=function(e,t,n){for(var r=e.slice(t,n),i=``,a=0;a<r.length;a+=2)i+=String.fromCharCode(r[a]+256*r[a+1]);return i}(s,t,n);break;default:throw Error(`Unknown encoding`)}return r},i.prototype.toJSON=function(){return{type:`Buffer`,data:Array.prototype.slice.call(this._arr||this,0)}},i.prototype.copy=function(e,t,n,r){if(t||=0,(r=r||r===0?r:this.length)!==(n||=0)&&e.length!==0&&this.length!==0){S(n<=r,`sourceEnd < sourceStart`),S(0<=t&&t<e.length,`targetStart out of bounds`),S(0<=n&&n<this.length,`sourceStart out of bounds`),S(0<=r&&r<=this.length,`sourceEnd out of bounds`),r>this.length&&(r=this.length);var a=(r=e.length-t<r-n?e.length-t+n:r)-n;if(a<100||!i._useTypedArrays)for(var o=0;o<a;o++)e[o+t]=this[o+n];else e._set(this.subarray(n,n+a),t)}},i.prototype.slice=function(e,t){var n=this.length;if(e=se(e,n,0),t=se(t,n,n),i._useTypedArrays)return i._augment(this.subarray(e,t));for(var r=t-e,a=new i(r,void 0,!0),o=0;o<r;o++)a[o]=this[o+e];return a},i.prototype.get=function(e){return console.log(`.get() is deprecated. Access using array indexes instead.`),this.readUInt8(e)},i.prototype.set=function(e,t){return console.log(`.set() is deprecated. Access using array indexes instead.`),this.writeUInt8(e,t)},i.prototype.readUInt8=function(e,t){if(t||(S(e!=null,`missing offset`),S(e<this.length,`Trying to read beyond buffer length`)),!(e>=this.length))return this[e]},i.prototype.readUInt16LE=function(e,t){return g(this,e,!0,t)},i.prototype.readUInt16BE=function(e,t){return g(this,e,!1,t)},i.prototype.readUInt32LE=function(e,t){return _(this,e,!0,t)},i.prototype.readUInt32BE=function(e,t){return _(this,e,!1,t)},i.prototype.readInt8=function(e,t){if(t||(S(e!=null,`missing offset`),S(e<this.length,`Trying to read beyond buffer length`)),!(e>=this.length))return 128&this[e]?-1*(255-this[e]+1):this[e]},i.prototype.readInt16LE=function(e,t){return v(this,e,!0,t)},i.prototype.readInt16BE=function(e,t){return v(this,e,!1,t)},i.prototype.readInt32LE=function(e,t){return y(this,e,!0,t)},i.prototype.readInt32BE=function(e,t){return y(this,e,!1,t)},i.prototype.readFloatLE=function(e,t){return b(this,e,!0,t)},i.prototype.readFloatBE=function(e,t){return b(this,e,!1,t)},i.prototype.readDoubleLE=function(e,t){return ee(this,e,!0,t)},i.prototype.readDoubleBE=function(e,t){return ee(this,e,!1,t)},i.prototype.writeUInt8=function(e,t,n){n||(S(e!=null,`missing value`),S(t!=null,`missing offset`),S(t<this.length,`trying to write beyond buffer length`),he(e,255)),t>=this.length||(this[t]=e)},i.prototype.writeUInt16LE=function(e,t,n){te(this,e,t,!0,n)},i.prototype.writeUInt16BE=function(e,t,n){te(this,e,t,!1,n)},i.prototype.writeUInt32LE=function(e,t,n){ne(this,e,t,!0,n)},i.prototype.writeUInt32BE=function(e,t,n){ne(this,e,t,!1,n)},i.prototype.writeInt8=function(e,t,n){n||(S(e!=null,`missing value`),S(t!=null,`missing offset`),S(t<this.length,`Trying to write beyond buffer length`),ge(e,127,-128)),t>=this.length||(0<=e?this.writeUInt8(e,t,n):this.writeUInt8(255+e+1,t,n))},i.prototype.writeInt16LE=function(e,t,n){re(this,e,t,!0,n)},i.prototype.writeInt16BE=function(e,t,n){re(this,e,t,!1,n)},i.prototype.writeInt32LE=function(e,t,n){ie(this,e,t,!0,n)},i.prototype.writeInt32BE=function(e,t,n){ie(this,e,t,!1,n)},i.prototype.writeFloatLE=function(e,t,n){ae(this,e,t,!0,n)},i.prototype.writeFloatBE=function(e,t,n){ae(this,e,t,!1,n)},i.prototype.writeDoubleLE=function(e,t,n){oe(this,e,t,!0,n)},i.prototype.writeDoubleBE=function(e,t,n){oe(this,e,t,!1,n)},i.prototype.fill=function(e,t,n){if(t||=0,n||=this.length,S(typeof(e=typeof(e||=0)==`string`?e.charCodeAt(0):e)==`number`&&!isNaN(e),`value is not a number`),S(t<=n,`end < start`),n!==t&&this.length!==0){S(0<=t&&t<this.length,`start out of bounds`),S(0<=n&&n<=this.length,`end out of bounds`);for(var r=t;r<n;r++)this[r]=e}},i.prototype.inspect=function(){for(var e=[],t=this.length,r=0;r<t;r++)if(e[r]=ue(this[r]),r===n.INSPECT_MAX_BYTES){e[r+1]=`...`;break}return`<Buffer `+e.join(` `)+`>`},i.prototype.toArrayBuffer=function(){if(typeof Uint8Array>`u`)throw Error(`Buffer.toArrayBuffer not supported in this browser`);if(i._useTypedArrays)return new i(this).buffer;for(var e=new Uint8Array(this.length),t=0,n=e.length;t<n;t+=1)e[t]=this[t];return e.buffer};var x=i.prototype;function se(e,t,n){return typeof e==`number`?t<=(e=~~e)?t:0<=e||0<=(e+=t)?e:0:n}function ce(e){return(e=~~Math.ceil(+e))<0?0:e}function le(e){return(Array.isArray||function(e){return Object.prototype.toString.call(e)===`[object Array]`})(e)}function ue(e){return e<16?`0`+e.toString(16):e.toString(16)}function de(e){for(var t=[],n=0;n<e.length;n++){var r=e.charCodeAt(n);if(r<=127)t.push(e.charCodeAt(n));else for(var i=n,a=(55296<=r&&r<=57343&&n++,encodeURIComponent(e.slice(i,n+1)).substr(1).split(`%`)),o=0;o<a.length;o++)t.push(parseInt(a[o],16))}return t}function fe(e){return d.toByteArray(e)}function pe(e,t,n,r){for(var i=0;i<r&&!(i+n>=t.length||i>=e.length);i++)t[i+n]=e[i];return i}function me(e){try{return decodeURIComponent(e)}catch{return`�`}}function he(e,t){S(typeof e==`number`,`cannot write a non-number as a number`),S(0<=e,`specified a negative value for writing an unsigned value`),S(e<=t,`value is larger than maximum value for type`),S(Math.floor(e)===e,`value has a fractional component`)}function ge(e,t,n){S(typeof e==`number`,`cannot write a non-number as a number`),S(e<=t,`value larger than maximum allowed value`),S(n<=e,`value smaller than minimum allowed value`),S(Math.floor(e)===e,`value has a fractional component`)}function _e(e,t,n){S(typeof e==`number`,`cannot write a non-number as a number`),S(e<=t,`value larger than maximum allowed value`),S(n<=e,`value smaller than minimum allowed value`)}function S(e,t){if(!e)throw Error(t||`Failed assertion`)}i._augment=function(e){return e._isBuffer=!0,e._get=e.get,e._set=e.set,e.get=x.get,e.set=x.set,e.write=x.write,e.toString=x.toString,e.toLocaleString=x.toString,e.toJSON=x.toJSON,e.copy=x.copy,e.slice=x.slice,e.readUInt8=x.readUInt8,e.readUInt16LE=x.readUInt16LE,e.readUInt16BE=x.readUInt16BE,e.readUInt32LE=x.readUInt32LE,e.readUInt32BE=x.readUInt32BE,e.readInt8=x.readInt8,e.readInt16LE=x.readInt16LE,e.readInt16BE=x.readInt16BE,e.readInt32LE=x.readInt32LE,e.readInt32BE=x.readInt32BE,e.readFloatLE=x.readFloatLE,e.readFloatBE=x.readFloatBE,e.readDoubleLE=x.readDoubleLE,e.readDoubleBE=x.readDoubleBE,e.writeUInt8=x.writeUInt8,e.writeUInt16LE=x.writeUInt16LE,e.writeUInt16BE=x.writeUInt16BE,e.writeUInt32LE=x.writeUInt32LE,e.writeUInt32BE=x.writeUInt32BE,e.writeInt8=x.writeInt8,e.writeInt16LE=x.writeInt16LE,e.writeInt16BE=x.writeInt16BE,e.writeInt32LE=x.writeInt32LE,e.writeInt32BE=x.writeInt32BE,e.writeFloatLE=x.writeFloatLE,e.writeFloatBE=x.writeFloatBE,e.writeDoubleLE=x.writeDoubleLE,e.writeDoubleBE=x.writeDoubleBE,e.fill=x.fill,e.inspect=x.inspect,e.toArrayBuffer=x.toArrayBuffer,e}}).call(this,e(`lYpoI2`),typeof self<`u`?self:typeof window<`u`?window:{},e(`buffer`).Buffer,arguments[3],arguments[4],arguments[5],arguments[6],`/node_modules/gulp-browserify/node_modules/buffer/index.js`,`/node_modules/gulp-browserify/node_modules/buffer`)},{"base64-js":2,buffer:3,ieee754:10,lYpoI2:11}],4:[function(e,t,n){(function(n,r,i,a,o,s,c,l,u){var i=e(`buffer`).Buffer,d=4,f=new i(d);f.fill(0),t.exports={hash:function(e,t,n,r){for(var a=t(function(e,t){e.length%d!=0&&(n=e.length+(d-e.length%d),e=i.concat([e,f],n));for(var n,r=[],a=t?e.readInt32BE:e.readInt32LE,o=0;o<e.length;o+=d)r.push(a.call(e,o));return r}(e=i.isBuffer(e)?e:new i(e),r),8*e.length),t=r,o=new i(n),s=t?o.writeInt32BE:o.writeInt32LE,c=0;c<a.length;c++)s.call(o,a[c],4*c,!0);return o}}}).call(this,e(`lYpoI2`),typeof self<`u`?self:typeof window<`u`?window:{},e(`buffer`).Buffer,arguments[3],arguments[4],arguments[5],arguments[6],`/node_modules/gulp-browserify/node_modules/crypto-browserify/helpers.js`,`/node_modules/gulp-browserify/node_modules/crypto-browserify`)},{buffer:3,lYpoI2:11}],5:[function(e,t,n){(function(t,r,i,a,o,s,c,l,u){var i=e(`buffer`).Buffer,d=e(`./sha`),f=e(`./sha256`),p=e(`./rng`),m={sha1:d,sha256:f,md5:e(`./md5`)},h=64,g=new i(h);function _(e,t){var n=m[e||=`sha1`],r=[];return n||v(`algorithm:`,e,`is not yet supported`),{update:function(e){return i.isBuffer(e)||(e=new i(e)),r.push(e),e.length,this},digest:function(e){var a=i.concat(r),a=t?function(e,t,n){i.isBuffer(t)||(t=new i(t)),i.isBuffer(n)||(n=new i(n)),t.length>h?t=e(t):t.length<h&&(t=i.concat([t,g],h));for(var r=new i(h),a=new i(h),o=0;o<h;o++)r[o]=54^t[o],a[o]=92^t[o];return n=e(i.concat([r,n])),e(i.concat([a,n]))}(n,t,a):n(a);return r=null,e?a.toString(e):a}}}function v(){var e=[].slice.call(arguments).join(` `);throw Error([e,`we accept pull requests`,`http://github.com/dominictarr/crypto-browserify`].join(`
`))}g.fill(0),n.createHash=function(e){return _(e)},n.createHmac=_,n.randomBytes=function(e,t){if(!t||!t.call)return new i(p(e));try{t.call(this,void 0,new i(p(e)))}catch(e){t(e)}};var y,b=[`createCredentials`,`createCipher`,`createCipheriv`,`createDecipher`,`createDecipheriv`,`createSign`,`createVerify`,`createDiffieHellman`,`pbkdf2`],ee=function(e){n[e]=function(){v(`sorry,`,e,`is not implemented yet`)}};for(y in b)ee(b[y],y)}).call(this,e(`lYpoI2`),typeof self<`u`?self:typeof window<`u`?window:{},e(`buffer`).Buffer,arguments[3],arguments[4],arguments[5],arguments[6],`/node_modules/gulp-browserify/node_modules/crypto-browserify/index.js`,`/node_modules/gulp-browserify/node_modules/crypto-browserify`)},{"./md5":6,"./rng":7,"./sha":8,"./sha256":9,buffer:3,lYpoI2:11}],6:[function(e,t,n){(function(n,r,i,a,o,s,c,l,u){var d=e(`./helpers`);function f(e,t){e[t>>5]|=128<<t%32,e[14+(t+64>>>9<<4)]=t;for(var n=0x67452301,r=-271733879,i=-0x67452302,a=271733878,o=0;o<e.length;o+=16){var s=n,c=r,l=i,u=a,n=m(n,r,i,a,e[o+0],7,-680876936),a=m(a,n,r,i,e[o+1],12,-389564586),i=m(i,a,n,r,e[o+2],17,606105819),r=m(r,i,a,n,e[o+3],22,-0x3e423112);n=m(n,r,i,a,e[o+4],7,-0xa83f051),a=m(a,n,r,i,e[o+5],12,0x4787c62a),i=m(i,a,n,r,e[o+6],17,-0x57cfb9ed),r=m(r,i,a,n,e[o+7],22,-45705983),n=m(n,r,i,a,e[o+8],7,0x698098d8),a=m(a,n,r,i,e[o+9],12,-0x74bb0851),i=m(i,a,n,r,e[o+10],17,-42063),r=m(r,i,a,n,e[o+11],22,-0x76a32842),n=m(n,r,i,a,e[o+12],7,0x6b901122),a=m(a,n,r,i,e[o+13],12,-40341101),i=m(i,a,n,r,e[o+14],17,-0x5986bc72),n=h(n,r=m(r,i,a,n,e[o+15],22,0x49b40821),i,a,e[o+1],5,-0x9e1da9e),a=h(a,n,r,i,e[o+6],9,-0x3fbf4cc0),i=h(i,a,n,r,e[o+11],14,643717713),r=h(r,i,a,n,e[o+0],20,-373897302),n=h(n,r,i,a,e[o+5],5,-701558691),a=h(a,n,r,i,e[o+10],9,38016083),i=h(i,a,n,r,e[o+15],14,-660478335),r=h(r,i,a,n,e[o+4],20,-405537848),n=h(n,r,i,a,e[o+9],5,568446438),a=h(a,n,r,i,e[o+14],9,-0x3cc8f82a),i=h(i,a,n,r,e[o+3],14,-0xb2af279),r=h(r,i,a,n,e[o+8],20,0x455a14ed),n=h(n,r,i,a,e[o+13],5,-0x561c16fb),a=h(a,n,r,i,e[o+2],9,-51403784),i=h(i,a,n,r,e[o+7],14,0x676f02d9),n=g(n,r=h(r,i,a,n,e[o+12],20,-0x72d5b376),i,a,e[o+5],4,-378558),a=g(a,n,r,i,e[o+8],11,-0x788e097f),i=g(i,a,n,r,e[o+11],16,0x6d9d6122),r=g(r,i,a,n,e[o+14],23,-35309556),n=g(n,r,i,a,e[o+1],4,-0x5b4115bc),a=g(a,n,r,i,e[o+4],11,0x4bdecfa9),i=g(i,a,n,r,e[o+7],16,-0x944b4a0),r=g(r,i,a,n,e[o+10],23,-0x41404390),n=g(n,r,i,a,e[o+13],4,681279174),a=g(a,n,r,i,e[o+0],11,-358537222),i=g(i,a,n,r,e[o+3],16,-722521979),r=g(r,i,a,n,e[o+6],23,76029189),n=g(n,r,i,a,e[o+9],4,-640364487),a=g(a,n,r,i,e[o+12],11,-421815835),i=g(i,a,n,r,e[o+15],16,530742520),n=_(n,r=g(r,i,a,n,e[o+2],23,-995338651),i,a,e[o+0],6,-0xbd6ddbc),a=_(a,n,r,i,e[o+7],10,0x432aff97),i=_(i,a,n,r,e[o+14],15,-0x546bdc59),r=_(r,i,a,n,e[o+5],21,-57434055),n=_(n,r,i,a,e[o+12],6,0x655b59c3),a=_(a,n,r,i,e[o+3],10,-0x70f3336e),i=_(i,a,n,r,e[o+10],15,-1051523),r=_(r,i,a,n,e[o+1],21,-0x7a7ba22f),n=_(n,r,i,a,e[o+8],6,0x6fa87e4f),a=_(a,n,r,i,e[o+15],10,-30611744),i=_(i,a,n,r,e[o+6],15,-0x5cfebcec),r=_(r,i,a,n,e[o+13],21,0x4e0811a1),n=_(n,r,i,a,e[o+4],6,-0x8ac817e),a=_(a,n,r,i,e[o+11],10,-0x42c50dcb),i=_(i,a,n,r,e[o+2],15,718787259),r=_(r,i,a,n,e[o+9],21,-343485551),n=v(n,s),r=v(r,c),i=v(i,l),a=v(a,u)}return[n,r,i,a]}function p(e,t,n,r,i,a){return v((t=v(v(t,e),v(r,a)))<<i|t>>>32-i,n)}function m(e,t,n,r,i,a,o){return p(t&n|~t&r,e,t,i,a,o)}function h(e,t,n,r,i,a,o){return p(t&r|n&~r,e,t,i,a,o)}function g(e,t,n,r,i,a,o){return p(t^n^r,e,t,i,a,o)}function _(e,t,n,r,i,a,o){return p(n^(t|~r),e,t,i,a,o)}function v(e,t){var n=(65535&e)+(65535&t);return(e>>16)+(t>>16)+(n>>16)<<16|65535&n}t.exports=function(e){return d.hash(e,f,16)}}).call(this,e(`lYpoI2`),typeof self<`u`?self:typeof window<`u`?window:{},e(`buffer`).Buffer,arguments[3],arguments[4],arguments[5],arguments[6],`/node_modules/gulp-browserify/node_modules/crypto-browserify/md5.js`,`/node_modules/gulp-browserify/node_modules/crypto-browserify`)},{"./helpers":4,buffer:3,lYpoI2:11}],7:[function(e,t,n){(function(e,n,r,i,a,o,s,c,l){var u;t.exports=u||function(e){for(var t,n=Array(e),r=0;r<e;r++)!(3&r)&&(t=4294967296*Math.random()),n[r]=t>>>((3&r)<<3)&255;return n}}).call(this,e(`lYpoI2`),typeof self<`u`?self:typeof window<`u`?window:{},e(`buffer`).Buffer,arguments[3],arguments[4],arguments[5],arguments[6],`/node_modules/gulp-browserify/node_modules/crypto-browserify/rng.js`,`/node_modules/gulp-browserify/node_modules/crypto-browserify`)},{buffer:3,lYpoI2:11}],8:[function(e,t,n){(function(n,r,i,a,o,s,c,l,u){var d=e(`./helpers`);function f(e,t){e[t>>5]|=128<<24-t%32,e[15+(t+64>>9<<4)]=t;for(var n,r,i,a=Array(80),o=0x67452301,s=-271733879,c=-0x67452302,l=271733878,u=-0x3c2d1e10,d=0;d<e.length;d+=16){for(var f=o,h=s,g=c,_=l,v=u,y=0;y<80;y++){a[y]=y<16?e[d+y]:m(a[y-3]^a[y-8]^a[y-14]^a[y-16],1);var b=p(p(m(o,5),(b=s,r=c,i=l,(n=y)<20?b&r|~b&i:!(n<40)&&n<60?b&r|b&i|r&i:b^r^i)),p(p(u,a[y]),(n=y)<20?0x5a827999:n<40?0x6ed9eba1:n<60?-0x70e44324:-899497514)),u=l,l=c,c=m(s,30),s=o,o=b}o=p(o,f),s=p(s,h),c=p(c,g),l=p(l,_),u=p(u,v)}return[o,s,c,l,u]}function p(e,t){var n=(65535&e)+(65535&t);return(e>>16)+(t>>16)+(n>>16)<<16|65535&n}function m(e,t){return e<<t|e>>>32-t}t.exports=function(e){return d.hash(e,f,20,!0)}}).call(this,e(`lYpoI2`),typeof self<`u`?self:typeof window<`u`?window:{},e(`buffer`).Buffer,arguments[3],arguments[4],arguments[5],arguments[6],`/node_modules/gulp-browserify/node_modules/crypto-browserify/sha.js`,`/node_modules/gulp-browserify/node_modules/crypto-browserify`)},{"./helpers":4,buffer:3,lYpoI2:11}],9:[function(e,t,n){(function(n,r,i,a,o,s,c,l,u){function d(e,t){var n=(65535&e)+(65535&t);return(e>>16)+(t>>16)+(n>>16)<<16|65535&n}function f(e,t){var n,r=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,961987163,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,310598401,607225278,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0xfc19dc6,604807628,770255983,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x6ca6351,338241895,666307205,773529912,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,275423344,430227734,506948616,659060556,883997877,958139571,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2],i=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,528734635,0x5be0cd19],a=Array(64);e[t>>5]|=128<<24-t%32,e[15+(t+64>>9<<4)]=t;for(var o,s,c=0;c<e.length;c+=16){for(var l=i[0],u=i[1],f=i[2],p=i[3],g=i[4],_=i[5],v=i[6],y=i[7],b=0;b<64;b++)a[b]=b<16?e[b+c]:d(d(d((s=a[b-2],m(s,17)^m(s,19)^h(s,10)),a[b-7]),(s=a[b-15],m(s,7)^m(s,18)^h(s,3))),a[b-16]),n=d(d(d(d(y,m(s=g,6)^m(s,11)^m(s,25)),g&_^~g&v),r[b]),a[b]),o=d(m(o=l,2)^m(o,13)^m(o,22),l&u^l&f^u&f),y=v,v=_,_=g,g=d(p,n),p=f,f=u,u=l,l=d(n,o);i[0]=d(l,i[0]),i[1]=d(u,i[1]),i[2]=d(f,i[2]),i[3]=d(p,i[3]),i[4]=d(g,i[4]),i[5]=d(_,i[5]),i[6]=d(v,i[6]),i[7]=d(y,i[7])}return i}var p=e(`./helpers`),m=function(e,t){return e>>>t|e<<32-t},h=function(e,t){return e>>>t};t.exports=function(e){return p.hash(e,f,32,!0)}}).call(this,e(`lYpoI2`),typeof self<`u`?self:typeof window<`u`?window:{},e(`buffer`).Buffer,arguments[3],arguments[4],arguments[5],arguments[6],`/node_modules/gulp-browserify/node_modules/crypto-browserify/sha256.js`,`/node_modules/gulp-browserify/node_modules/crypto-browserify`)},{"./helpers":4,buffer:3,lYpoI2:11}],10:[function(e,t,n){(function(e,t,r,i,a,o,s,c,l){n.read=function(e,t,n,r,i){var a,o,s=8*i-r-1,c=(1<<s)-1,l=c>>1,u=-7,d=n?i-1:0,f=n?-1:1,i=e[t+d];for(d+=f,a=i&(1<<-u)-1,i>>=-u,u+=s;0<u;a=256*a+e[t+d],d+=f,u-=8);for(o=a&(1<<-u)-1,a>>=-u,u+=r;0<u;o=256*o+e[t+d],d+=f,u-=8);if(a===0)a=1-l;else{if(a===c)return o?NaN:1/0*(i?-1:1);o+=2**r,a-=l}return(i?-1:1)*o*2**(a-r)},n.write=function(e,t,n,r,i,a){var o,s,c=8*a-i-1,l=(1<<c)-1,u=l>>1,d=i===23?2**-24-2**-77:0,f=r?0:a-1,p=r?1:-1,a=+(t<0||t===0&&1/t<0);for(t=Math.abs(t),isNaN(t)||t===1/0?(s=+!!isNaN(t),o=l):(o=Math.floor(Math.log(t)/Math.LN2),t*(r=2**-o)<1&&(o--,r*=2),2<=(t+=1<=o+u?d/r:d*2**(1-u))*r&&(o++,r/=2),l<=o+u?(s=0,o=l):1<=o+u?(s=(t*r-1)*2**i,o+=u):(s=t*2**(u-1)*2**i,o=0));8<=i;e[n+f]=255&s,f+=p,s/=256,i-=8);for(o=o<<i|s,c+=i;0<c;e[n+f]=255&o,f+=p,o/=256,c-=8);e[n+f-p]|=128*a}}).call(this,e(`lYpoI2`),typeof self<`u`?self:typeof window<`u`?window:{},e(`buffer`).Buffer,arguments[3],arguments[4],arguments[5],arguments[6],`/node_modules/gulp-browserify/node_modules/ieee754/index.js`,`/node_modules/gulp-browserify/node_modules/ieee754`)},{buffer:3,lYpoI2:11}],11:[function(e,t,n){(function(e,n,r,i,a,o,s,c,l){var u,d,f;function p(){}(e=t.exports={}).nextTick=(d=typeof window<`u`&&window.setImmediate,f=typeof window<`u`&&window.postMessage&&window.addEventListener,d?function(e){return window.setImmediate(e)}:f?(u=[],window.addEventListener(`message`,function(e){var t=e.source;t!==window&&t!==null||e.data!==`process-tick`||(e.stopPropagation(),0<u.length&&u.shift()())},!0),function(e){u.push(e),window.postMessage(`process-tick`,`*`)}):function(e){setTimeout(e,0)}),e.title=`browser`,e.browser=!0,e.env={},e.argv=[],e.on=p,e.addListener=p,e.once=p,e.off=p,e.removeListener=p,e.removeAllListeners=p,e.emit=p,e.binding=function(e){throw Error(`process.binding is not supported`)},e.cwd=function(){return`/`},e.chdir=function(e){throw Error(`process.chdir is not supported`)}}).call(this,e(`lYpoI2`),typeof self<`u`?self:typeof window<`u`?window:{},e(`buffer`).Buffer,arguments[3],arguments[4],arguments[5],arguments[6],`/node_modules/gulp-browserify/node_modules/process/browser.js`,`/node_modules/gulp-browserify/node_modules/process`)},{buffer:3,lYpoI2:11}]},{},[1])(1)})})),p,m,h,g,_,v,y,b,ee,te=o((()=>{
/**
* @license
* Copyright 2019 Google LLC
* SPDX-License-Identifier: BSD-3-Clause
*/
p=globalThis,m=p.ShadowRoot&&(p.ShadyCSS===void 0||p.ShadyCSS.nativeShadow)&&`adoptedStyleSheets`in Document.prototype&&`replace`in CSSStyleSheet.prototype,h=Symbol(),g=/* @__PURE__ */ new WeakMap,_=class{constructor(e,t,n){if(this._$cssResult$=!0,n!==h)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=e,this.t=t}get styleSheet(){let e=this.o,t=this.t;if(m&&e===void 0){let n=t!==void 0&&t.length===1;n&&(e=g.get(t)),e===void 0&&((this.o=e=new CSSStyleSheet).replaceSync(this.cssText),n&&g.set(t,e))}return e}toString(){return this.cssText}},v=e=>new _(typeof e==`string`?e:e+``,void 0,h),y=(e,...t)=>{let n=e.length===1?e[0]:t.reduce(((t,n,r)=>t+(e=>{if(!0===e._$cssResult$)return e.cssText;if(typeof e==`number`)return e;throw Error(`Value passed to 'css' function must be a 'css' function result: `+e+`. Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.`)})(n)+e[r+1]),e[0]);return new _(n,e,h)},b=(e,t)=>{if(m)e.adoptedStyleSheets=t.map((e=>e instanceof CSSStyleSheet?e:e.styleSheet));else for(let n of t){let t=document.createElement(`style`),r=p.litNonce;r!==void 0&&t.setAttribute(`nonce`,r),t.textContent=n.cssText,e.appendChild(t)}},ee=m?e=>e:e=>e instanceof CSSStyleSheet?(e=>{let t=``;for(let n of e.cssRules)t+=n.cssText;return v(t)})(e):e})),ne,re,ie,ae,oe,x,se,ce,le,ue,de,fe,pe,me,he,ge=o((()=>{
/**
* @license
* Copyright 2017 Google LLC
* SPDX-License-Identifier: BSD-3-Clause
*/
te(),{is:ne,defineProperty:re,getOwnPropertyDescriptor:ie,getOwnPropertyNames:ae,getOwnPropertySymbols:oe,getPrototypeOf:x}=Object,se=globalThis,ce=se.trustedTypes,le=ce?ce.emptyScript:``,ue=se.reactiveElementPolyfillSupport,de=(e,t)=>e,fe={toAttribute(e,t){switch(t){case Boolean:e=e?le:null;break;case Object:case Array:e=e==null?e:JSON.stringify(e)}return e},fromAttribute(e,t){let n=e;switch(t){case Boolean:n=e!==null;break;case Number:n=e===null?null:Number(e);break;case Object:case Array:try{n=JSON.parse(e)}catch{n=null}}return n}},pe=(e,t)=>!ne(e,t),me={attribute:!0,type:String,converter:fe,reflect:!1,useDefault:!1,hasChanged:pe},Symbol.metadata??=Symbol(`metadata`),se.litPropertyMetadata??=/* @__PURE__ */ new WeakMap,he=class extends HTMLElement{static addInitializer(e){this._$Ei(),(this.l??=[]).push(e)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(e,t=me){if(t.state&&(t.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(e)&&((t=Object.create(t)).wrapped=!0),this.elementProperties.set(e,t),!t.noAccessor){let n=Symbol(),r=this.getPropertyDescriptor(e,n,t);r!==void 0&&re(this.prototype,e,r)}}static getPropertyDescriptor(e,t,n){let{get:r,set:i}=ie(this.prototype,e)??{get(){return this[t]},set(e){this[t]=e}};return{get:r,set(t){let a=r?.call(this);i?.call(this,t),this.requestUpdate(e,a,n)},configurable:!0,enumerable:!0}}static getPropertyOptions(e){return this.elementProperties.get(e)??me}static _$Ei(){if(this.hasOwnProperty(de(`elementProperties`)))return;let e=x(this);e.finalize(),e.l!==void 0&&(this.l=[...e.l]),this.elementProperties=new Map(e.elementProperties)}static finalize(){if(this.hasOwnProperty(de(`finalized`)))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(de(`properties`))){let e=this.properties,t=[...ae(e),...oe(e)];for(let n of t)this.createProperty(n,e[n])}let e=this[Symbol.metadata];if(e!==null){let t=litPropertyMetadata.get(e);if(t!==void 0)for(let[e,n]of t)this.elementProperties.set(e,n)}this._$Eh=/* @__PURE__ */ new Map;for(let[e,t]of this.elementProperties){let n=this._$Eu(e,t);n!==void 0&&this._$Eh.set(n,e)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(e){let t=[];if(Array.isArray(e)){let n=new Set(e.flat(1/0).reverse());for(let e of n)t.unshift(ee(e))}else e!==void 0&&t.push(ee(e));return t}static _$Eu(e,t){let n=t.attribute;return!1===n?void 0:typeof n==`string`?n:typeof e==`string`?e.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise((e=>this.enableUpdating=e)),this._$AL=/* @__PURE__ */ new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach((e=>e(this)))}addController(e){(this._$EO??=/* @__PURE__ */ new Set).add(e),this.renderRoot!==void 0&&this.isConnected&&e.hostConnected?.()}removeController(e){this._$EO?.delete(e)}_$E_(){let e=/* @__PURE__ */ new Map,t=this.constructor.elementProperties;for(let n of t.keys())this.hasOwnProperty(n)&&(e.set(n,this[n]),delete this[n]);e.size>0&&(this._$Ep=e)}createRenderRoot(){let e=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return b(e,this.constructor.elementStyles),e}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach((e=>e.hostConnected?.()))}enableUpdating(e){}disconnectedCallback(){this._$EO?.forEach((e=>e.hostDisconnected?.()))}attributeChangedCallback(e,t,n){this._$AK(e,n)}_$ET(e,t){let n=this.constructor.elementProperties.get(e),r=this.constructor._$Eu(e,n);if(r!==void 0&&!0===n.reflect){let i=(n.converter?.toAttribute===void 0?fe:n.converter).toAttribute(t,n.type);this._$Em=e,i==null?this.removeAttribute(r):this.setAttribute(r,i),this._$Em=null}}_$AK(e,t){let n=this.constructor,r=n._$Eh.get(e);if(r!==void 0&&this._$Em!==r){let e=n.getPropertyOptions(r),i=typeof e.converter==`function`?{fromAttribute:e.converter}:e.converter?.fromAttribute===void 0?fe:e.converter;this._$Em=r,this[r]=i.fromAttribute(t,e.type)??this._$Ej?.get(r)??null,this._$Em=null}}requestUpdate(e,t,n){if(e!==void 0){let r=this.constructor,i=this[e];if(n??=r.getPropertyOptions(e),!((n.hasChanged??pe)(i,t)||n.useDefault&&n.reflect&&i===this._$Ej?.get(e)&&!this.hasAttribute(r._$Eu(e,n))))return;this.C(e,t,n)}!1===this.isUpdatePending&&(this._$ES=this._$EP())}C(e,t,{useDefault:n,reflect:r,wrapped:i},a){n&&!(this._$Ej??=/* @__PURE__ */ new Map).has(e)&&(this._$Ej.set(e,a??t??this[e]),!0!==i||a!==void 0)||(this._$AL.has(e)||(this.hasUpdated||n||(t=void 0),this._$AL.set(e,t)),!0===r&&this._$Em!==e&&(this._$Eq??=/* @__PURE__ */ new Set).add(e))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(e){Promise.reject(e)}let e=this.scheduleUpdate();return e!=null&&await e,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(let[e,t]of this._$Ep)this[e]=t;this._$Ep=void 0}let e=this.constructor.elementProperties;if(e.size>0)for(let[t,n]of e){let{wrapped:e}=n,r=this[t];!0!==e||this._$AL.has(t)||r===void 0||this.C(t,void 0,n,r)}}let e=!1,t=this._$AL;try{(e=this.shouldUpdate(t))?(this.willUpdate(t),this._$EO?.forEach((e=>e.hostUpdate?.())),this.update(t)):this._$EM()}catch(t){throw e=!1,this._$EM(),t}e&&this._$AE(t)}willUpdate(e){}_$AE(e){this._$EO?.forEach((e=>e.hostUpdated?.())),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(e)),this.updated(e)}_$EM(){this._$AL=/* @__PURE__ */ new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(e){return!0}update(e){this._$Eq&&=this._$Eq.forEach((e=>this._$ET(e,this[e]))),this._$EM()}updated(e){}firstUpdated(e){}},he.elementStyles=[],he.shadowRootOptions={mode:`open`},he[de(`elementProperties`)]=/* @__PURE__ */ new Map,he[de(`finalized`)]=/* @__PURE__ */ new Map,ue?.({ReactiveElement:he}),(se.reactiveElementVersions??=[]).push(`2.1.0`)}));
/**
* @license
* Copyright 2017 Google LLC
* SPDX-License-Identifier: BSD-3-Clause
*/
function _e(e,t){if(!tt(e)||!e.hasOwnProperty(`raw`))throw Error(`invalid template strings array`);return be===void 0?t:be.createHTML(t)}function S(e,t,n=e,r){if(t===ft)return t;let i=r===void 0?n._$Cl:n._$Co?.[r],a=et(t)?void 0:t._$litDirective$;return i?.constructor!==a&&(i?._$AO?.(!1),a===void 0?i=void 0:(i=new a(e))._$AT(e,n,r),r===void 0?n._$Cl=i:(n._$Co??=[])[r]=i),i!==void 0&&(t=S(e,i._$AS(e,t.values),i,r)),t}var ve,ye,be,xe,Se,Ce,we,Te,Ee,et,tt,nt,rt,it,at,ot,st,ct,lt,ut,dt,C,w,ft,T,pt,mt,ht,gt,_t,vt,yt,bt,xt,St,Ct,wt,Tt=o((()=>{ve=globalThis,ye=ve.trustedTypes,be=ye?ye.createPolicy(`lit-html`,{createHTML:e=>e}):void 0,xe=`$lit$`,Se=`lit$${Math.random().toFixed(9).slice(2)}$`,Ce=`?`+Se,we=`<${Ce}>`,Te=document,Ee=()=>Te.createComment(``),et=e=>e===null||typeof e!=`object`&&typeof e!=`function`,tt=Array.isArray,nt=e=>tt(e)||typeof e?.[Symbol.iterator]==`function`,rt=`[ 	
\f\r]`,it=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,at=/-->/g,ot=/>/g,st=RegExp(`>|${rt}(?:([^\\s"'>=/]+)(${rt}*=${rt}*(?:[^ 	
\r"'\`<>=]|("|')|))|$)`,`g`),ct=/'/g,lt=/"/g,ut=/^(?:script|style|textarea|title)$/i,dt=e=>(t,...n)=>({_$litType$:e,strings:t,values:n}),C=dt(1),w=dt(2),dt(3),ft=Symbol.for(`lit-noChange`),T=Symbol.for(`lit-nothing`),pt=/* @__PURE__ */ new WeakMap,mt=Te.createTreeWalker(Te,129),ht=(e,t)=>{let n=e.length-1,r=[],i,a=t===2?`<svg>`:t===3?`<math>`:``,o=it;for(let t=0;t<n;t++){let n=e[t],s,c,l=-1,u=0;for(;u<n.length&&(o.lastIndex=u,(c=o.exec(n))!==null);)u=o.lastIndex,o===it?c[1]===`!--`?o=at:c[1]===void 0?c[2]===void 0?c[3]!==void 0&&(o=st):(ut.test(c[2])&&(i=RegExp(`</`+c[2],`g`)),o=st):o=ot:o===st?c[0]===`>`?(o=i??it,l=-1):c[1]===void 0?l=-2:(l=o.lastIndex-c[2].length,s=c[1],o=c[3]===void 0?st:c[3]===`"`?lt:ct):o===lt||o===ct?o=st:o===at||o===ot?o=it:(o=st,i=void 0);let d=o===st&&e[t+1].startsWith(`/>`)?` `:``;a+=o===it?n+we:l>=0?(r.push(s),n.slice(0,l)+xe+n.slice(l)+Se+d):n+Se+(l===-2?t:d)}return[_e(e,a+(e[n]||`<?>`)+(t===2?`</svg>`:t===3?`</math>`:``)),r]},gt=class e{constructor({strings:t,_$litType$:n},r){let i;this.parts=[];let a=0,o=0,s=t.length-1,c=this.parts,[l,u]=ht(t,n);if(this.el=e.createElement(l,r),mt.currentNode=this.el.content,n===2||n===3){let e=this.el.content.firstChild;e.replaceWith(...e.childNodes)}for(;(i=mt.nextNode())!==null&&c.length<s;){if(i.nodeType===1){if(i.hasAttributes())for(let e of i.getAttributeNames())if(e.endsWith(xe)){let t=u[o++],n=i.getAttribute(e).split(Se),r=/([.?@])?(.*)/.exec(t);c.push({type:1,index:a,name:r[2],strings:n,ctor:r[1]===`.`?bt:r[1]===`?`?xt:r[1]===`@`?St:yt}),i.removeAttribute(e)}else e.startsWith(Se)&&(c.push({type:6,index:a}),i.removeAttribute(e));if(ut.test(i.tagName)){let e=i.textContent.split(Se),t=e.length-1;if(t>0){i.textContent=ye?ye.emptyScript:``;for(let n=0;n<t;n++)i.append(e[n],Ee()),mt.nextNode(),c.push({type:2,index:++a});i.append(e[t],Ee())}}}else if(i.nodeType===8){if(i.data===Ce)c.push({type:2,index:a});else{let e=-1;for(;(e=i.data.indexOf(Se,e+1))!==-1;)c.push({type:7,index:a}),e+=Se.length-1}}a++}}static createElement(e,t){let n=Te.createElement(`template`);return n.innerHTML=e,n}},_t=class{constructor(e,t){this._$AV=[],this._$AN=void 0,this._$AD=e,this._$AM=t}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(e){let{el:{content:t},parts:n}=this._$AD,r=(e?.creationScope??Te).importNode(t,!0);mt.currentNode=r;let i=mt.nextNode(),a=0,o=0,s=n[0];for(;s!==void 0;){if(a===s.index){let t;s.type===2?t=new vt(i,i.nextSibling,this,e):s.type===1?t=new s.ctor(i,s.name,s.strings,this,e):s.type===6&&(t=new Ct(i,this,e)),this._$AV.push(t),s=n[++o]}a!==s?.index&&(i=mt.nextNode(),a++)}return mt.currentNode=Te,r}p(e){let t=0;for(let n of this._$AV)n!==void 0&&(n.strings===void 0?n._$AI(e[t]):(n._$AI(e,n,t),t+=n.strings.length-2)),t++}},vt=class e{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(e,t,n,r){this.type=2,this._$AH=T,this._$AN=void 0,this._$AA=e,this._$AB=t,this._$AM=n,this.options=r,this._$Cv=r?.isConnected??!0}get parentNode(){let e=this._$AA.parentNode,t=this._$AM;return t!==void 0&&e?.nodeType===11&&(e=t.parentNode),e}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(e,t=this){e=S(this,e,t),et(e)?e===T||e==null||e===``?(this._$AH!==T&&this._$AR(),this._$AH=T):e!==this._$AH&&e!==ft&&this._(e):e._$litType$===void 0?e.nodeType===void 0?nt(e)?this.k(e):this._(e):this.T(e):this.$(e)}O(e){return this._$AA.parentNode.insertBefore(e,this._$AB)}T(e){this._$AH!==e&&(this._$AR(),this._$AH=this.O(e))}_(e){this._$AH!==T&&et(this._$AH)?this._$AA.nextSibling.data=e:this.T(Te.createTextNode(e)),this._$AH=e}$(e){let{values:t,_$litType$:n}=e,r=typeof n==`number`?this._$AC(e):(n.el===void 0&&(n.el=gt.createElement(_e(n.h,n.h[0]),this.options)),n);if(this._$AH?._$AD===r)this._$AH.p(t);else{let e=new _t(r,this),n=e.u(this.options);e.p(t),this.T(n),this._$AH=e}}_$AC(e){let t=pt.get(e.strings);return t===void 0&&pt.set(e.strings,t=new gt(e)),t}k(t){tt(this._$AH)||(this._$AH=[],this._$AR());let n=this._$AH,r,i=0;for(let a of t)i===n.length?n.push(r=new e(this.O(Ee()),this.O(Ee()),this,this.options)):r=n[i],r._$AI(a),i++;i<n.length&&(this._$AR(r&&r._$AB.nextSibling,i),n.length=i)}_$AR(e=this._$AA.nextSibling,t){for(this._$AP?.(!1,!0,t);e&&e!==this._$AB;){let t=e.nextSibling;e.remove(),e=t}}setConnected(e){this._$AM===void 0&&(this._$Cv=e,this._$AP?.(e))}},yt=class{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(e,t,n,r,i){this.type=1,this._$AH=T,this._$AN=void 0,this.element=e,this.name=t,this._$AM=r,this.options=i,n.length>2||n[0]!==``||n[1]!==``?(this._$AH=Array(n.length-1).fill(/* @__PURE__ */ new String),this.strings=n):this._$AH=T}_$AI(e,t=this,n,r){let i=this.strings,a=!1;if(i===void 0)e=S(this,e,t,0),(a=!et(e)||e!==this._$AH&&e!==ft)&&(this._$AH=e);else{let r=e,o,s;for(e=i[0],o=0;o<i.length-1;o++)(s=S(this,r[n+o],t,o))===ft&&(s=this._$AH[o]),a||=!et(s)||s!==this._$AH[o],s===T?e=T:e!==T&&(e+=(s??``)+i[o+1]),this._$AH[o]=s}a&&!r&&this.j(e)}j(e){e===T?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,e??``)}},bt=class extends yt{constructor(){super(...arguments),this.type=3}j(e){this.element[this.name]=e===T?void 0:e}},xt=class extends yt{constructor(){super(...arguments),this.type=4}j(e){this.element.toggleAttribute(this.name,!!e&&e!==T)}},St=class extends yt{constructor(e,t,n,r,i){super(e,t,n,r,i),this.type=5}_$AI(e,t=this){if((e=S(this,e,t,0)??T)===ft)return;let n=this._$AH,r=e===T&&n!==T||e.capture!==n.capture||e.once!==n.once||e.passive!==n.passive,i=e!==T&&(n===T||r);r&&this.element.removeEventListener(this.name,this,n),i&&this.element.addEventListener(this.name,this,e),this._$AH=e}handleEvent(e){typeof this._$AH==`function`?this._$AH.call(this.options?.host??this.element,e):this._$AH.handleEvent(e)}},Ct=class{constructor(e,t,n){this.element=e,this.type=6,this._$AN=void 0,this._$AM=t,this.options=n}get _$AU(){return this._$AM._$AU}_$AI(e){S(this,e)}},(0,ve.litHtmlPolyfillSupport)?.(gt,vt),(ve.litHtmlVersions??=[]).push(`3.3.0`),wt=(e,t,n)=>{let r=n?.renderBefore??t,i=r._$litPart$;if(i===void 0){let e=n?.renderBefore??null;r._$litPart$=i=new vt(t.insertBefore(Ee(),e),e,void 0,n??{})}return i._$AI(e),i}})),Et,en,tn=o((()=>{
/**
* @license
* Copyright 2017 Google LLC
* SPDX-License-Identifier: BSD-3-Clause
*/
ge(),ge(),Tt(),Tt(),Et=globalThis,en=class extends he{constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){let e=super.createRenderRoot();return this.renderOptions.renderBefore??=e.firstChild,e}update(e){let t=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(e),this._$Do=wt(t,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return ft}},en._$litElement$=!0,en.finalized=!0,Et.litElementHydrateSupport?.({LitElement:en}),(0,Et.litElementPolyfillSupport)?.({LitElement:en}),(Et.litElementVersions??=[]).push(`4.2.0`)})),nn=o((()=>{})),E=o((()=>{
/**
* @license
* Copyright 2022 Google LLC
* SPDX-License-Identifier: BSD-3-Clause
*/
ge(),Tt(),tn(),nn()})),rn,an=o((()=>{rn=e=>(t,n)=>{
/**
* @license
* Copyright 2017 Google LLC
* SPDX-License-Identifier: BSD-3-Clause
*/
n===void 0?customElements.define(e,t):n.addInitializer((()=>{customElements.define(e,t)}))}}));
/**
* @license
* Copyright 2017 Google LLC
* SPDX-License-Identifier: BSD-3-Clause
*/
function D(e){return(t,n)=>typeof n==`object`?sn(e,t,n):((e,t,n)=>{let r=t.hasOwnProperty(n);return t.constructor.createProperty(n,e),r?Object.getOwnPropertyDescriptor(t,n):void 0})(e,t,n)}var on,sn,cn=o((()=>{ge(),on={attribute:!0,type:String,converter:fe,reflect:!1,hasChanged:pe},sn=(e=on,t,n)=>{let{kind:r,metadata:i}=n,a=globalThis.litPropertyMetadata.get(i);if(a===void 0&&globalThis.litPropertyMetadata.set(i,a=/* @__PURE__ */ new Map),r===`setter`&&((e=Object.create(e)).wrapped=!0),a.set(n.name,e),r===`accessor`){let{name:r}=n;return{set(n){let i=t.get.call(this);t.set.call(this,n),this.requestUpdate(r,i,e)},init(t){return t!==void 0&&this.C(r,void 0,e,t),t}}}if(r===`setter`){let{name:r}=n;return function(n){let i=this[r];t.call(this,n),this.requestUpdate(r,i,e)}}throw Error(`Unsupported decorator location: `+r)}}));
/**
* @license
* Copyright 2017 Google LLC
* SPDX-License-Identifier: BSD-3-Clause
*/function O(e){return D({...e,state:!0,attribute:!1})}var ln=o((()=>{cn()})),un=o((()=>{
/**
* @license
* Copyright 2017 Google LLC
* SPDX-License-Identifier: BSD-3-Clause
*/
})),dn=o((()=>{
/**
* @license
* Copyright 2017 Google LLC
* SPDX-License-Identifier: BSD-3-Clause
*/
})),fn=o((()=>{
/**
* @license
* Copyright 2017 Google LLC
* SPDX-License-Identifier: BSD-3-Clause
*/
})),pn=o((()=>{
/**
* @license
* Copyright 2017 Google LLC
* SPDX-License-Identifier: BSD-3-Clause
*/
})),mn=o((()=>{
/**
* @license
* Copyright 2021 Google LLC
* SPDX-License-Identifier: BSD-3-Clause
*/
})),hn=o((()=>{
/**
* @license
* Copyright 2017 Google LLC
* SPDX-License-Identifier: BSD-3-Clause
*/
an(),cn(),ln(),un(),dn(),fn(),pn(),mn()})),gn,_n,vn,yn=o((()=>{gn={ATTRIBUTE:1,CHILD:2,PROPERTY:3,BOOLEAN_ATTRIBUTE:4,EVENT:5,ELEMENT:6},_n=e=>(...t)=>({_$litDirective$:e,values:t}),vn=class{constructor(e){
/**
* @license
* Copyright 2017 Google LLC
* SPDX-License-Identifier: BSD-3-Clause
*/
}get _$AU(){return this._$AM._$AU}_$AT(e,t,n){this._$Ct=e,this._$AM=t,this._$Ci=n}_$AS(e,t){return this.update(e,t)}update(e,t){return this.render(...t)}}})),bn,xn,k,Sn=o((()=>{Tt(),yn(),bn=`important`,xn=` !`+bn,k=_n(class extends vn{constructor(e){
/**
* @license
* Copyright 2018 Google LLC
* SPDX-License-Identifier: BSD-3-Clause
*/
if(super(e),e.type!==gn.ATTRIBUTE||e.name!==`style`||e.strings?.length>2)throw Error("The `styleMap` directive must be used in the `style` attribute and must be the only part in the attribute.")}render(e){return Object.keys(e).reduce(((t,n)=>{let r=e[n];return r==null?t:t+`${n=n.includes(`-`)?n:n.replace(/(?:^(webkit|moz|ms|o)|)(?=[A-Z])/g,`-$&`).toLowerCase()}:${r};`}),``)}update(e,[t]){let{style:n}=e.element;if(this.ft===void 0)return this.ft=new Set(Object.keys(t)),this.render(t);for(let e of this.ft)t[e]??(this.ft.delete(e),e.includes(`-`)?n.removeProperty(e):n[e]=null);for(let e in t){let r=t[e];if(r!=null){this.ft.add(e);let t=typeof r==`string`&&r.endsWith(xn);e.includes(`-`)||t?n.setProperty(e,t?r.slice(0,-11):r,t?bn:``):n[e]=r}}return ft}})})),Cn=o((()=>{Sn()})),wn=o((()=>{})),Tn,En=o((()=>{Tn=(e,t,n,r)=>{r||={},n??={};let i=new Event(t,{bubbles:r.bubbles===void 0||r.bubbles,cancelable:!!r.cancelable,composed:r.composed===void 0||r.composed});return i.detail=n,e.dispatchEvent(i),i}})),er,tr=o((()=>{er=e=>{let t=Number(e);if(!Number.isNaN(t))return t>=70?`--state-sensor-battery-high-color`:t>=30?`--state-sensor-battery-medium-color`:`--state-sensor-battery-low-color`}})),nr,rr,ir,ar=o((()=>{nr={10:`mdi:battery-10`,20:`mdi:battery-20`,30:`mdi:battery-30`,40:`mdi:battery-40`,50:`mdi:battery-50`,60:`mdi:battery-60`,70:`mdi:battery-70`,80:`mdi:battery-80`,90:`mdi:battery-90`,100:`mdi:battery`},rr={10:`mdi:battery-charging-10`,20:`mdi:battery-charging-20`,30:`mdi:battery-charging-30`,40:`mdi:battery-charging-40`,50:`mdi:battery-charging-50`,60:`mdi:battery-charging-60`,70:`mdi:battery-charging-70`,80:`mdi:battery-charging-80`,90:`mdi:battery-charging-90`,100:`mdi:battery-charging`},ir=(e,t)=>{let n=Number(e);if(Number.isNaN(n))return e===`off`?`mdi:battery`:e===`on`?`mdi:battery-alert`:`mdi:battery-unknown`;let r=Math.round(n/10)*10;return t&&n>=10?rr[r]:t?`mdi:battery-charging-outline`:n<=5?`mdi:battery-alert-variant-outline`:nr[r]}})),or,sr=o((()=>{or=e=>e.substring(0,e.indexOf(`.`))})),cr=o((()=>{})),lr=o((()=>{})),ur,dr=o((()=>{ur=(e,t,n)=>{let r;return r=t?Math.max(e,t):e,r=n?Math.min(r,n):r}})),fr=o((()=>{})),pr,mr=o((()=>{pr=(e,t=2)=>Math.round(e*10**t)/10**t})),hr,gr,_r,vr,yr=o((()=>{mr(),hr=e=>{switch(e.number_format){case`comma_decimal`:return[`en-US`,`en`];case`decimal_comma`:return[`de`,`es`,`it`];case`space_comma`:return[`fr`,`sv`,`cs`];case`system`:return;default:return e.language}},gr=(e,t,n)=>{let r=t?hr(t):void 0;if(Number.isNaN=Number.isNaN||function e(t){return typeof t==`number`&&e(t)},t?.number_format!==`none`&&!Number.isNaN(Number(e))&&Intl)try{return new Intl.NumberFormat(r,vr(e,n)).format(Number(e))}catch(t){return console.error(t),new Intl.NumberFormat(void 0,vr(e,n)).format(Number(e))}return typeof e==`string`?e:`${pr(e,n?.maximumFractionDigits).toString()}${n?.style===`currency`?` ${n.currency}`:``}`},_r=(e,t)=>{let n=t?.display_precision;if(n!=null)return{maximumFractionDigits:n,minimumFractionDigits:n};if(Number.isInteger(Number(e.attributes?.step))&&Number.isInteger(Number(e.state)))return{maximumFractionDigits:0};if(e.attributes.step!=null)return{maximumFractionDigits:Math.ceil(Math.log10(1/e.attributes.step))}},vr=(e,t)=>{let n={maximumFractionDigits:2,...t};if(typeof e!=`string`)return n;if(!t||t.minimumFractionDigits===void 0&&t.maximumFractionDigits===void 0){let t=e.indexOf(`.`)>-1?e.split(`.`)[1].length:0;n.minimumFractionDigits=t,n.maximumFractionDigits=t}return n}}));function br(e){return typeof e==`object`&&!!e}function xr(e){return br(e)&&!Array.isArray(e)}function Sr(e){return typeof e==`symbol`?e.toString():typeof e==`string`?JSON.stringify(e):`${e}`}function Cr(e,t,n,r){if(e===!0)return;e===!1?e={}:typeof e==`string`&&(e={message:e});let{path:i,branch:a}=t,{type:o}=n,{refinement:s,message:c=`Expected a value of type \`${o}\`${s?` with refinement \`${s}\``:``}, but received: \`${Sr(r)}\``}=e;return{value:r,type:o,refinement:s,key:i[i.length-1],path:i,branch:a,...e,message:c}}function*wr(e,t,n,r){var i=e;br(i)&&typeof i[Symbol.iterator]==`function`||(e=[e]);for(let i of e){let e=Cr(i,t,n,r);e&&(yield e)}}function*Tr(e,t,n={}){let{path:r=[],branch:i=[e],coerce:a=!1,mask:o=!1}=n,s={path:r,branch:i,mask:o};a&&(e=t.coercer(e,s));let c=`valid`;for(let r of t.validator(e,s))r.explanation=n.message,c=`not_valid`,yield[r,void 0];for(let[l,u,d]of t.entries(e,s)){let t=Tr(u,d,{path:l===void 0?r:[...r,l],branch:l===void 0?i:[...i,u],coerce:a,mask:o,message:n.message});for(let n of t)n[0]?(c=n[0].refinement==null?`not_valid`:`not_refined`,yield[n[0],void 0]):a&&(u=n[1],l===void 0?e=u:e instanceof Map?e.set(l,u):e instanceof Set?e.add(u):br(e)&&(u!==void 0||l in e)&&(e[l]=u))}if(c!==`not_valid`)for(let r of t.refiner(e,s))r.explanation=n.message,c=`not_refined`,yield[r,void 0];c===`valid`&&(yield[void 0,e])}function Er(e,t,n){let r=ri(e,t,{message:n});if(r[0])throw r[0]}function ei(e,t,n){let r=ri(e,t,{coerce:!0,message:n});if(r[0])throw r[0];return r[1]}function ti(e,t,n){let r=ri(e,t,{coerce:!0,mask:!0,message:n});if(r[0])throw r[0];return r[1]}function ni(e,t){return!ri(e,t)[0]}function ri(e,t,n={}){let r=Tr(e,t,n),i=function(e){let{done:t,value:n}=e.next();return t?void 0:n}(r);return i[0]?[new pi(i[0],function*(){for(let e of r)e[0]&&(yield e[0])}),void 0]:[void 0,i[1]]}function ii(...e){let t=e[0].type===`type`,n=e.map(e=>e.schema),r=Object.assign({},...n);return t?fi(r):j(r)}function ai(e,t){return new mi({type:e,schema:null,validator:t})}function oi(e){return new mi({type:`dynamic`,schema:null,*entries(t,n){yield*e(t,n).entries(t,n)},validator(t,n){return e(t,n).validator(t,n)},coercer(t,n){return e(t,n).coercer(t,n)},refiner(t,n){return e(t,n).refiner(t,n)}})}function si(){return ai(`any`,()=>!0)}function ci(e){return new mi({type:`array`,schema:e,*entries(t){if(e&&Array.isArray(t))for(let[n,r]of t.entries())yield[n,r,e]},coercer(e){return Array.isArray(e)?e.slice():e},validator(e){return Array.isArray(e)||`Expected an array value, but received: ${Sr(e)}`}})}function li(){return ai(`boolean`,e=>typeof e==`boolean`)}function ui(e){let t={},n=e.map(e=>Sr(e)).join();for(let n of e)t[n]=n;return new mi({type:`enums`,schema:t,validator(t){return e.includes(t)||`Expected one of \`${n}\`, but received: ${Sr(t)}`}})}function di(e){let t=Sr(e),n=typeof e;return new mi({type:`literal`,schema:n===`string`||n===`number`||n===`boolean`?e:null,validator(n){return n===e||`Expected the literal \`${t}\`, but received: ${Sr(n)}`}})}function A(){return ai(`number`,e=>typeof e==`number`&&!isNaN(e)||`Expected a number, but received: ${Sr(e)}`)}function j(e){let t=e?Object.keys(e):[],n=ai(`never`,()=>!1);return new mi({type:`object`,schema:e||null,*entries(r){if(e&&br(r)){let i=new Set(Object.keys(r));for(let n of t)i.delete(n),yield[n,r[n],e[n]];for(let e of i)yield[e,r[e],n]}},validator(e){return xr(e)||`Expected an object, but received: ${Sr(e)}`},coercer(t,n){if(!xr(t))return t;let r={...t};if(n.mask&&e)for(let t in r)e[t]===void 0&&delete r[t];return r}})}function M(e){return new mi({...e,validator:(t,n)=>t===void 0||e.validator(t,n),refiner:(t,n)=>t===void 0||e.refiner(t,n)})}function N(){return ai(`string`,e=>typeof e==`string`||`Expected a string, but received: ${Sr(e)}`)}function fi(e){let t=Object.keys(e);return new mi({type:`type`,schema:e,*entries(n){if(br(n))for(let r of t)yield[r,n[r],e[r]]},validator(e){return xr(e)||`Expected an object, but received: ${Sr(e)}`},coercer(e){return xr(e)?{...e}:e}})}function P(e){let t=e.map(e=>e.type).join(` | `);return new mi({type:`union`,schema:null,coercer(t,n){for(let r of e){let[e,i]=r.validate(t,{coerce:!0,mask:n.mask});if(!e)return i}return t},validator(n,r){let i=[];for(let t of e){let[...e]=Tr(n,t,r),[a]=e;if(a[0])for(let[t]of e)t&&i.push(t);else return[]}return[`Expected the value to satisfy a union of \`${t}\`, but received: ${Sr(n)}`,...i]}})}var pi,mi,hi=o((()=>{pi=class extends TypeError{constructor(e,t){let n,{message:r,explanation:i,...a}=e,{path:o}=e,s=o.length===0?r:`At path: ${o.join(`.`)} -- ${r}`;super(i??s),i!=null&&(this.cause=s),Object.assign(this,a),this.name=this.constructor.name,this.failures=()=>n??=[e,...t()]}},mi=class{constructor(e){let{type:t,schema:n,validator:r,refiner:i,coercer:a=e=>e,entries:o=function*(){}}=e;this.type=t,this.schema=n,this.entries=o,this.coercer=a,this.validator=r?(e,t)=>wr(r(e,t),t,this,e):()=>[],this.refiner=i?(e,t)=>wr(i(e,t),t,this,e):()=>[]}assert(e,t){return Er(e,this,t)}create(e,t){return ei(e,this,t)}is(e){return ni(e,this)}mask(e,t){return ti(e,this,t)}validate(e,t={}){return ri(e,this,t)}}})),gi=o((()=>{})),_i,vi=o((()=>{_i=e=>{switch(e.language){case`cs`:case`de`:case`fi`:case`fr`:case`sk`:case`sv`:return` `;default:return``}}})),yi=o((()=>{})),bi=o((()=>{})),xi,Si=o((()=>{xi=e=>{requestAnimationFrame(()=>setTimeout(e,0))}})),Ci,wi,Ti=o((()=>{Ci={auto:1,heat_cool:2,heat:3,cool:4,dry:5,fan_only:6,off:7},wi=(e,t)=>Ci[e]-Ci[t]}));function Ei(e){return e.state!==ea}var ea,ta=o((()=>{ea=`unavailable`})),na=o((()=>{})),ra=o((()=>{})),ia,aa=o((()=>{ia=(e,t,n)=>e.subscribeMessage(e=>t(e),{type:`render_template`,...n})})),oa=o((()=>{yn()})),sa,ca,la,ua=o((()=>{E(),oa(),`ontouchstart`in window||navigator.maxTouchPoints>0||navigator.msMaxTouchPoints,sa=()=>{let e=document.body;if(e.querySelector(`action-handler`))return e.querySelector(`action-handler`);let t=document.createElement(`action-handler`);return e.appendChild(t),t},ca=(e,t)=>{let n=sa();n&&n.bind(e,t)},la=_n(class extends vn{update(e,[t]){return ca(e.element,t),ft}render(e){}})})),da=o((()=>{})),fa=o((()=>{})),pa,ma=o((()=>{En(),pa=async(e,t,n,r)=>{Tn(e,`hass-action`,{config:n,action:r})}}));function ha(e){return e!==void 0&&e.action!==`none`}var ga=o((()=>{})),_a,va,ya,ba,xa,Sa,Ca,wa,Ta,Ea=o((()=>{hi(),_a=j({user:N()}),va=P([li(),j({text:M(N()),excemptions:M(ci(_a))})]),ya=j({action:di(`url`),url_path:N(),confirmation:M(va)}),ba=j({action:ui([`call-service`,`perform-action`]),service:M(N()),perform_action:M(N()),service_data:M(j()),data:M(j()),target:M(j({entity_id:M(P([N(),ci(N())])),device_id:M(P([N(),ci(N())])),area_id:M(P([N(),ci(N())])),floor_id:M(P([N(),ci(N())])),label_id:M(P([N(),ci(N())]))})),confirmation:M(va)}),xa=j({action:di(`navigate`),navigation_path:N(),navigation_replace:M(li()),confirmation:M(va)}),Sa=fi({action:di(`assist`),pipeline_id:M(N()),start_listening:M(li())}),Ca=fi({action:di(`more-info`),entity:M(N())}),wa=j({action:ui([`none`,`toggle`,`more-info`,`call-service`,`perform-action`,`url`,`navigate`,`assist`]),confirmation:M(va)}),Ta=oi(e=>{if(e&&typeof e==`object`&&`action`in e)switch(e.action){case`call-service`:case`perform-action`:return ba;case`navigate`:return xa;case`url`:return ya;case`assist`:return Sa;case`more-info`:return Ca}return wa})})),eo,to=o((()=>{hi(),eo=j({type:N(),view_layout:si(),layout_options:si(),grid_options:si(),visibility:si()})})),no=o((()=>{E(),y`
  #sortable a:nth-of-type(2n) paper-icon-item {
    animation-name: keyframes1;
    animation-iteration-count: infinite;
    transform-origin: 50% 10%;
    animation-delay: -0.75s;
    animation-duration: 0.25s;
  }

  #sortable a:nth-of-type(2n-1) paper-icon-item {
    animation-name: keyframes2;
    animation-iteration-count: infinite;
    animation-direction: alternate;
    transform-origin: 30% 5%;
    animation-delay: -0.5s;
    animation-duration: 0.33s;
  }

  #sortable a {
    height: 48px;
    display: flex;
  }

  #sortable {
    outline: none;
    display: block !important;
  }

  .hidden-panel {
    display: flex !important;
  }

  .sortable-fallback {
    display: none;
  }

  .sortable-ghost {
    opacity: 0.4;
  }

  .sortable-fallback {
    opacity: 0;
  }

  @keyframes keyframes1 {
    0% {
      transform: rotate(-1deg);
      animation-timing-function: ease-in;
    }

    50% {
      transform: rotate(1.5deg);
      animation-timing-function: ease-out;
    }
  }

  @keyframes keyframes2 {
    0% {
      transform: rotate(1deg);
      animation-timing-function: ease-in;
    }

    50% {
      transform: rotate(-1.5deg);
      animation-timing-function: ease-out;
    }
  }

  .show-panel,
  .hide-panel {
    display: none;
    position: absolute;
    top: 0;
    right: 4px;
    --mdc-icon-button-size: 40px;
  }

  :host([rtl]) .show-panel {
    right: initial;
    left: 4px;
  }

  .hide-panel {
    top: 4px;
    right: 8px;
  }

  :host([rtl]) .hide-panel {
    right: initial;
    left: 8px;
  }

  :host([expanded]) .hide-panel {
    display: block;
  }

  :host([expanded]) .show-panel {
    display: inline-flex;
  }

  paper-icon-item.hidden-panel,
  paper-icon-item.hidden-panel span,
  paper-icon-item.hidden-panel ha-icon[slot="item-icon"] {
    color: var(--secondary-text-color);
    cursor: pointer;
  }
`})),ro,io,ao=o((()=>{ro=(e,t,n)=>isNaN(e)||isNaN(t)||isNaN(n)?0:e>n?n:e<t?t:e,io=(e,t,n)=>{let r=n-t;return 100*(e-t)/r}})),oo=o((()=>{wn(),En(),tr(),ar(),sr(),cr(),lr(),dr(),yr(),mr(),gi(),vi(),yi(),bi(),Si(),Ti(),ta(),na(),ra(),fr(),aa(),ua(),da(),fa(),ma(),ga(),Ea(),to(),no(),ao()})),so,co,lo,uo=o((()=>{so=/{%|{{/,co=e=>so.test(e),lo=e=>e?typeof e==`string`?co(e):typeof e==`object`&&(Array.isArray(e)?e:Object.values(e)).some(e=>e&&lo(e)):!1})),fo=/* @__PURE__ */ u(f());hn(),Cn(),oo(),uo();function po(e){return typeof e==`string`&&(e=e.trim(),!!(/^[mzlhvcsqta]\s*[-+.0-9][^mlhvzcsqta]+/i.test(e)&&/[\dz]$/i.test(e)&&e.length>4))}var mo=o((()=>{hi(),j({tap_action:M(Ta),hold_action:M(Ta),double_tap_action:M(Ta)})}));function ho(e){return e?e.themes.darkMode:!1}var go,_o=o((()=>{go=class{constructor(e){this._expiration=e}_expiration;_cache=/* @__PURE__ */ new Map;get(e){return this._cache.get(e)}set(e,t){this._cache.set(e,t),this._expiration&&window.setTimeout(()=>this._cache.delete(e),this._expiration)}has(e){return this._cache.has(e)}}})),vo,yo=o((()=>{vo=()=>{customElements.get(`ha-form`)&&customElements.get(`hui-card-features-editor`)||customElements.get(`hui-tile-card`)?.getConfigElement(),customElements.get(`ha-entity-picker`)||customElements.get(`hui-entities-card`)?.getConfigElement(),customElements.get(`ha-card-conditions-editor`)||customElements.get(`hui-conditional-card`)?.getConfigElement()}})),bo=o((()=>{mo(),_o(),yo()})),xo=`3.1.1`,So={type:`git`,url:`https://github.com/benjamin-dcs/gauge-card-pro`},Co,wo=o((()=>{Co={DEFAULT_LOG_LEVEL:1,PREFIX:`🌈 Gauge Card Pro`}}));bo(),wo();let To=!1,Eo=/* @__PURE__ */ function(e){return e[e.ERROR=0]=`ERROR`,e[e.WARN=1]=`WARN`,e[e.INFO=2]=`INFO`,e[e.DEBUG=3]=`DEBUG`,e}({});const es={title:`background: #424242;color: white;display: inline-block;line-height: 20px;text-align: center;border-radius: 5px 0 0 5px;font-size: 12px;font-weight: bold;padding: 4px 8px 4px 12px;margin: 5px 0`,version:`background: #4fc3f7;color: white;display: inline-block;line-height: 20px;text-align: center;border-radius: 0 5px 5px 0;font-size: 12px;font-weight: bold;padding: 4px 12px 4px 8px;margin: 5px 0`,prefix:`color: #4fc3f7;font-weight: bold`,error:`color: #f44336;font-weight: bold`,warn:`color: #ff9800;font-weight: bold`};function ts(e){{let t=e;To||=(console.groupCollapsed(`%c${Co.PREFIX}%cv${t}`,es.title,es.version),console.log(`%c Description: %c Build beautiful Gauge cards using 🌈 gradients and 🛠️ templates.  `,`font-weight: bold`,`font-weight: normal`),console.log(`%c GitHub: %c https://github.com/benjamin-dcs/gauge-card-pro `,`font-weight: bold`,`font-weight: normal`),console.groupEnd(),!0)}}function ns(e){let t=e??Co.DEFAULT_LOG_LEVEL;function n(e,n,i,a,...o){if(t<e)return;let[s,c]=r(n,i);o.length>0?a(s,c,...o):a(s,c)}function r(e,t){return[`%c[${Co.PREFIX}] ${e}`,t]}function i(e){if(e!=null){if(typeof e==`string`)return e;if(typeof e==`object`)try{return{...e}}catch{try{return{value:JSON.stringify(e)}}catch{return{value:String(e)}}}return String(e)}}return{setLogLevel:e=>{t=e},getLogLevelName:()=>Eo[t].toLowerCase(),info:(e,...t)=>{n(2,`[info] ${e}`,es.prefix,console.info,...t)},debug:(e,...t)=>{n(3,`[debug] ${e}`,es.prefix,console.debug,...t)},warn:(e,...t)=>{n(1,`[warn] ${e}`,es.warn,console.warn,...t)},error:(e,n,...a)=>{if(t<0)return;let o=i(n);if(e instanceof Error){let t=e.message||`Unknown error`,[n,i]=r(`Error${typeof o==`string`?` during ${o}`:``}: ${t}`,es.error);console.error(n,i),e.stack&&console.error(e.stack),o&&typeof o==`object`&&console.error(`Context:`,{...o,timestamp:(/* @__PURE__ */ new Date()).toISOString()}),a.length>0&&console.error(`Additional data:`,...a)}else if(typeof e==`string`){let[t,n]=r(`${e}${typeof o==`string`?` during ${o}`:``}`,es.error);o&&typeof o==`object`?console.error(t,n,{context:{...o,timestamp:(/* @__PURE__ */ new Date()).toISOString()},...a.length>0?{additionalData:a}:{}}):a.length>0?console.error(t,n,...a):console.error(t,n)}else{let[t,n]=r(`Unknown error${typeof o==`string`?` during ${o}`:``}:`,es.error);console.error(t,n,e),o&&typeof o==`object`&&console.error(`Context:`,{...o,timestamp:(/* @__PURE__ */ new Date()).toISOString()}),a.length>0&&console.error(`Additional data:`,...a)}}}}function F(e,t){let n=JSON.parse(JSON.stringify(e)),r=t.split(`.`),i=r.pop();if(!i)return{result:e,success:!1};let a=n;for(let e of r){if(typeof a[e]!=`object`||a[e]===null)return{result:n,success:!1};a=a[e]}return a&&i in a?(delete a[i],{result:n,success:!0}):{result:n,success:!1}}function I(e,t,n,r=!1,i=!1){let a=JSON.parse(JSON.stringify(e)),o=t.split(`.`),s=a;for(let e=0;e<o.length-1;e++){if(typeof s[o[e]]!=`object`||s[o[e]]===null||s[o[e]]===void 0){if(r)s[o[e]]={};else return{result:a,success:!1}}s=s[o[e]]}let c=o[o.length-1];return i||s[c]===void 0?(s[c]=n,{result:a,success:!0}):{result:a,success:!1}}function L(e,t,n,r=!1){let i=JSON.parse(JSON.stringify(e)),a=t.split(`.`),o=i;for(let e=0;e<a.length-1;e++)if(typeof(o=o?.[a[e]])!=`object`||!o)return i;let s=a[a.length-1],c=o?.[s];if(c===void 0)return i;let{result:l,success:u}=I(i,n,c,!0,r),d=l;return u&&!n.startsWith(t+`.`)&&(d=F(d,t).result),d}var rs=o((()=>{}));function is(e){if(!e)return;let t=e;if(t.setpoint!==null&&t.setpoint?.type===void 0&&(typeof t.setpoint?.value==`number`?t=I(t,`setpoint.type`,`number`,!0,!1).result:typeof t.setpoint?.value==`string`&&(t=I(t,`setpoint.type`,`template`,!0,!1).result)),t.icon?.battery!==void 0&&(t=L(t,`icon.battery`,`icon.value`),t=I(t,`icon.type`,`battery`,!0,!1).result),t.icon?.template!==void 0&&(t=L(t,`icon.template`,`icon.value`),t=I(t,`icon.type`,`template`,!0,!1).result),t.shapes?.main_needle_with_inner!==void 0&&(t=L(t,`shapes.main_needle_with_inner`,`shapes.main_needle`)),t.shapes?.main_min_indicator_with_inner!==void 0&&(t=L(t,`shapes.main_min_indicator_with_inner`,`shapes.main_min_indicator`)),t.shapes?.main_max_indicator_with_inner!==void 0&&(t=L(t,`shapes.main_max_indicator_with_inner`,`shapes.main_max_indicator`)),t.shapes?.inner_needle_on_main!==void 0&&(t=L(t,`shapes.inner_needle_on_main`,`shapes.inner_needle`)),t.shapes?.inner_setpoint_needle_on_main&&(t=L(t,`shapes.inner_setpoint_needle_on_main`,`shapes.inner_setpoint_needle`)),(t=F(t,`use_new_from_segments_style`).result).gradient_resolution===`high`&&(t=I(t,`gradient_resolution`,`auto`,!1,!0).result),t.inner?.gradient_resolution===`high`&&(t=I(t,`inner.gradient_resolution`,`auto`,!1,!0).result),t.icon_tap_action!==void 0){let e=t.icon?.left===!0?`left`:`right`;t=L(t,`icon_tap_action`,`icon_${e}_tap_action`),t=F(t,`icon_tap_action`).result}if(t.icon_hold_action!==void 0){let e=t.icon?.left===!0?`left`:`right`;t=L(t,`icon_hold_action`,`icon_${e}_hold_action`),t=F(t,`icon_hold_action`).result}if(t.icon_double_tap_action!==void 0){let e=t.icon?.left===!0?`left`:`right`;t=L(t,`icon_double_tap_action`,`icon_${e}_double_tap_action`),t=F(t,`icon_double_tap_action`).result}if(t.icon?.type!==void 0){let e=t.icon.left===!0?`left`:`right`;t=F(t,`icon.left`).result,t=L(t,`icon`,`icons.${e}`),t=F(t,`icon`).result}return(t=F(t,`inner.marker`).result).gradient_resolution===`very_low`&&(t=I(t,`gradient_resolution`,25,!1,!0).result),t.gradient_resolution===`low`&&(t=I(t,`gradient_resolution`,50,!1,!0).result),t.gradient_resolution===`medium`&&(t=I(t,`gradient_resolution`,100,!1,!0).result),t.inner?.gradient_resolution===`very_low`&&(t=I(t,`inner.gradient_resolution`,25,!1,!0).result),t.inner?.gradient_resolution===`low`&&(t=I(t,`inner.gradient_resolution`,50,!1,!0).result),t.inner?.gradient_resolution===`medium`&&(t=I(t,`inner.gradient_resolution`,100,!1,!0).result),t.titles?.primary!==void 0&&typeof t.titles.primary==`string`&&(t=L(t,`titles.primary`,`titles.primary.value`,!0)),t.titles?.primary_color!==void 0&&(t=L(t,`titles.primary_color`,`titles.primary.color`)),t.titles?.primary_font_size!==void 0&&(t=L(t,`titles.primary_font_size`,`titles.primary.font_size`)),t.titles?.secondary!==void 0&&typeof t.titles.secondary==`string`&&(t=L(t,`titles.secondary`,`titles.secondary.value`,!0)),t.titles?.secondary_color!==void 0&&(t=L(t,`titles.secondary_color`,`titles.secondary.color`)),t.titles?.secondary_font_size!==void 0&&(t=L(t,`titles.secondary_font_size`,`titles.secondary.font_size`)),t.value_texts?.primary!==void 0&&typeof t.value_texts.primary==`string`&&(t=L(t,`value_texts.primary`,`value_texts.primary.value`,!0)),t.value_texts?.primary_color!==void 0&&(t=L(t,`value_texts.primary_color`,`value_texts.primary.color`)),t.value_texts?.primary_unit!==void 0&&(t=L(t,`value_texts.primary_unit`,`value_texts.primary.unit_of_measurement`)),t.value_texts?.primary_unit_before_value!==void 0&&(t=L(t,`value_texts.primary_unit_before_value`,`value_texts.primary.unit_before_value`)),t.value_texts?.primary_font_size_reduction!==void 0&&(t=L(t,`value_texts.primary_font_size_reduction`,`value_texts.primary.font_size_reduction`)),t.value_texts?.secondary!==void 0&&typeof t.value_texts.secondary==`string`&&(t=L(t,`value_texts.secondary`,`value_texts.secondary.value`,!0)),t.value_texts?.secondary_color!==void 0&&(t=L(t,`value_texts.secondary_color`,`value_texts.secondary.color`)),t.value_texts?.secondary_unit!==void 0&&(t=L(t,`value_texts.secondary_unit`,`value_texts.secondary.unit_of_measurement`)),t.value_texts?.secondary_unit_before_value!==void 0&&(t=L(t,`value_texts.secondary_unit_before_value`,`value_texts.secondary.unit_before_value`)),t.primary_value_text_tap_action!==void 0&&(t=L(t,`primary_value_text_tap_action`,`value_texts.primary.tap_action`)),t.primary_value_text_hold_action!==void 0&&(t=L(t,`primary_value_text_hold_action`,`value_texts.primary.hold_action`)),t.primary_value_text_double_tap_action!==void 0&&(t=L(t,`primary_value_text_double_tap_action`,`value_texts.primary.double_tap_action`)),t.secondary_value_text_tap_action!==void 0&&(t=L(t,`secondary_value_text_tap_action`,`value_texts.secondary.tap_action`)),t.secondary_value_text_hold_action!==void 0&&(t=L(t,`secondary_value_text_hold_action`,`value_texts.secondary.hold_action`)),t.secondary_value_text_double_tap_action!==void 0&&(t=L(t,`secondary_value_text_double_tap_action`,`value_texts.secondary.double_tap_action`)),t.icon_left_tap_action!==void 0&&(t=L(t,`icon_left_tap_action`,`icons.left.tap_action`)),t.icon_left_hold_action!==void 0&&(t=L(t,`icon_left_hold_action`,`icons.left.hold_action`)),t.icon_left_double_tap_action!==void 0&&(t=L(t,`icon_left_double_tap_action`,`icons.left.double_tap_action`)),t.icon_right_tap_action!==void 0&&(t=L(t,`icon_right_tap_action`,`icons.right.tap_action`)),t.icon_right_hold_action!==void 0&&(t=L(t,`icon_right_hold_action`,`icons.right.hold_action`)),t.icon_right_double_tap_action!==void 0&&(t=L(t,`icon_right_double_tap_action`,`icons.right.double_tap_action`)),t=F(t,`marker`).result,Array.isArray(t.features)&&(t={...t,features:t.features.map(e=>e?.type===`climate-overview`?{...e,type:`overview`}:e)}),t}var as=o((()=>{rs()}));as();function os(e,t){if(!e||!t)return;let n=t.split(`.`),r=e;for(let e of n)r=r?.[e];return r}function ss(e){if(typeof e!=`string`)return String(e);if(!(e.startsWith(`var(`)&&e.endsWith(`)`)))return e;let t=Date.now(),n=ls.get(e);if(n&&t-n.ts<ds)return n.value;cs||=window.getComputedStyle(document.body);let r=e.slice(4,-1).trim(),i=cs.getPropertyValue(r).trim();if(ls.set(e,{value:i,ts:t}),ls.size>us){let e=ls.keys().next().value;e&&ls.delete(e)}return i}var cs,ls,us,ds,fs=o((()=>{cs=null,ls=/* @__PURE__ */ new Map,us=64,ds=6e4}));function ps(){return{error:ms(ss(`var(--error-color)`),`#db4437`),success:ms(ss(`var(--success-color)`),`#43a047`),warning:ms(ss(`var(--warning-color)`),`#ffa600`),info:ms(ss(`var(--info-color)`),`#039be5`)}}var ms,hs=o((()=>{fs(),ms=(e,t)=>e||t})),R,gs=o((()=>{hs(),R={gradient:{backgroundOpacity:.25,resolution:`auto`,numericalResolution:25,numericalResolutionMin:1,numericalResolutionMax:45},values:{min:0,max:100},ui:{animationSpeed:`normal`,iconColor:`var(--primary-text-color)`,layout:`default`,needleStyle:`default`,minMaxIndicators:{opacity:.8,fill:`rgb(255, 255, 255)`,labelColor:`#111111`},needleColor:`var(--primary-text-color)`,setpointNeedleColor:`var(--error-color)`,titleColor:`var(--primary-text-color)`,titleFontSizePrimary:`15px`,titleFontSizeSecondary:`14px`,valueTextColor:`var(--primary-text-color)`},inner:{mode:`severity`},severity:{colorMode:`basic`,defaultColor:()=>ps().info}}}));gs();const _s=/* @__PURE__ */ `icons.left.label_color,icons.left.value,icons.right.label_color,icons.right.value,inner.max,inner.max_indicator.value,inner.max_indicator.label_color,inner.min,inner.min_indicator.value,inner.min_indicator.label_color,inner.needle_color,inner.segments,inner.setpoint.color,inner.setpoint.value,inner.value,max,max_indicator.value,max_indicator.label_color,min,min_indicator.value,min_indicator.label_color,needle_color,segments,setpoint.color,setpoint.value,shapes.main_needle,shapes.main_min_indicator,shapes.main_max_indicator,shapes.main_setpoint_needle,shapes.inner_needle,shapes.inner_min_indicator,shapes.inner_max_indicator,shapes.inner_setpoint_needle,titles.primary.value,titles.primary.color,titles.primary.font_size,titles.secondary.value,titles.secondary.color,titles.secondary.font_size,value,value_texts.primary.value,value_texts.primary.color,value_texts.primary.unit_of_measurement,value_texts.primary.font_size_reduction,value_texts.secondary.value,value_texts.secondary.color,value_texts.secondary.unit_of_measurement`.split(`,`),vs=new go(1e3);E();const ys=y`
  ha-card {
    height: 100%;
    overflow: hidden;
    padding: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-direction: column;
    box-sizing: border-box;
    --icon-size: 36px;
    --spacing: 10px;
    --control-border-radius: 12px;
    --control-height: 32px;
    --control-button-ratio: 1;
    --control-icon-size: 0.5em;
    --control-spacing: 12px;
  }

  ha-card.action {
    cursor: pointer;
  }

  ha-card:focus {
    outline: none;
  }

  .card-header,
  :host ::slotted(.card-header) {
    color: var(--ha-card-header-color, var(--primary-text-color));
    font-family: var(--ha-card-header-font-family, inherit);
    font-size: var(--ha-card-header-font-size, var(--ha-font-size-2xl));
    letter-spacing: -0.012em;
    line-height: var(--ha-line-height-expanded);
    display: block;
    margin-block-start: 0;
    margin-block-end: 0;
    font-weight: var(--ha-font-weight-normal);
    margin: 0;
    padding: 0;
    width: 100%;
  }

  .gauge {
    position: relative;
    width: 100%;
    aspect-ratio: 2 / 1;
    max-width: 250px;
  }

  gauge-card-pro-main-gauge,
  gauge-card-pro-inner-gauge,
  gauge-card-pro-gauge-value-elements,
  gauge-card-pro-gauge-icons {
    position: absolute;
    inset: 0;
  }

  .title {
    text-align: center;
    line-height: initial;
    width: 100%;
  }

  .primary-title {
    margin-top: 8px;
  }

  .controls-row {
    display: grid;
    align-items: center;
    margin-top: 8px;
    width: 100%;
    min-width: 0;
  }
`;function bs(e){"@babel/helpers - typeof";return bs=typeof Symbol==`function`&&typeof Symbol.iterator==`symbol`?function(e){return typeof e}:function(e){return e&&typeof Symbol==`function`&&e.constructor===Symbol&&e!==Symbol.prototype?`symbol`:typeof e},bs(e)}var xs=/^\s+/,Ss=/\s+$/;function z(e,t){if(e||=``,t||={},e instanceof z)return e;if(!(this instanceof z))return new z(e,t);var n=Cs(e);this._originalInput=e,this._r=n.r,this._g=n.g,this._b=n.b,this._a=n.a,this._roundA=Math.round(100*this._a)/100,this._format=t.format||n.format,this._gradientType=t.gradientType,this._r<1&&(this._r=Math.round(this._r)),this._g<1&&(this._g=Math.round(this._g)),this._b<1&&(this._b=Math.round(this._b)),this._ok=n.ok}z.prototype={isDark:function(){return this.getBrightness()<128},isLight:function(){return!this.isDark()},isValid:function(){return this._ok},getOriginalInput:function(){return this._originalInput},getFormat:function(){return this._format},getAlpha:function(){return this._a},getBrightness:function(){var e=this.toRgb();return(e.r*299+e.g*587+e.b*114)/1e3},getLuminance:function(){var e=this.toRgb(),t=e.r/255,n=e.g/255,r=e.b/255,i=t<=.03928?t/12.92:((t+.055)/1.055)**2.4,a=n<=.03928?n/12.92:((n+.055)/1.055)**2.4,o=r<=.03928?r/12.92:((r+.055)/1.055)**2.4;return .2126*i+.7152*a+.0722*o},setAlpha:function(e){return this._a=vc(e),this._roundA=Math.round(100*this._a)/100,this},toHsv:function(){var e=Es(this._r,this._g,this._b);return{h:e.h*360,s:e.s,v:e.v,a:this._a}},toHsvString:function(){var e=Es(this._r,this._g,this._b),t=Math.round(e.h*360),n=Math.round(e.s*100),r=Math.round(e.v*100);return this._a==1?`hsv(`+t+`, `+n+`%, `+r+`%)`:`hsva(`+t+`, `+n+`%, `+r+`%, `+this._roundA+`)`},toHsl:function(){var e=ws(this._r,this._g,this._b);return{h:e.h*360,s:e.s,l:e.l,a:this._a}},toHslString:function(){var e=ws(this._r,this._g,this._b),t=Math.round(e.h*360),n=Math.round(e.s*100),r=Math.round(e.l*100);return this._a==1?`hsl(`+t+`, `+n+`%, `+r+`%)`:`hsla(`+t+`, `+n+`%, `+r+`%, `+this._roundA+`)`},toHex:function(e){return tc(this._r,this._g,this._b,e)},toHexString:function(e){return`#`+this.toHex(e)},toHex8:function(e){return nc(this._r,this._g,this._b,this._a,e)},toHex8String:function(e){return`#`+this.toHex8(e)},toRgb:function(){return{r:Math.round(this._r),g:Math.round(this._g),b:Math.round(this._b),a:this._a}},toRgbString:function(){return this._a==1?`rgb(`+Math.round(this._r)+`, `+Math.round(this._g)+`, `+Math.round(this._b)+`)`:`rgba(`+Math.round(this._r)+`, `+Math.round(this._g)+`, `+Math.round(this._b)+`, `+this._roundA+`)`},toPercentageRgb:function(){return{r:Math.round(B(this._r,255)*100)+`%`,g:Math.round(B(this._g,255)*100)+`%`,b:Math.round(B(this._b,255)*100)+`%`,a:this._a}},toPercentageRgbString:function(){return this._a==1?`rgb(`+Math.round(B(this._r,255)*100)+`%, `+Math.round(B(this._g,255)*100)+`%, `+Math.round(B(this._b,255)*100)+`%)`:`rgba(`+Math.round(B(this._r,255)*100)+`%, `+Math.round(B(this._g,255)*100)+`%, `+Math.round(B(this._b,255)*100)+`%, `+this._roundA+`)`},toName:function(){return this._a===0?`transparent`:this._a<1?!1:_c[tc(this._r,this._g,this._b,!0)]||!1},toFilter:function(e){var t=`#`+rc(this._r,this._g,this._b,this._a),n=t,r=this._gradientType?`GradientType = 1, `:``;if(e){var i=z(e);n=`#`+rc(i._r,i._g,i._b,i._a)}return`progid:DXImageTransform.Microsoft.gradient(`+r+`startColorstr=`+t+`,endColorstr=`+n+`)`},toString:function(e){var t=!!e;e||=this._format;var n=!1,r=this._a<1&&this._a>=0;return!t&&r&&(e===`hex`||e===`hex6`||e===`hex3`||e===`hex4`||e===`hex8`||e===`name`)?e===`name`&&this._a===0?this.toName():this.toRgbString():(e===`rgb`&&(n=this.toRgbString()),e===`prgb`&&(n=this.toPercentageRgbString()),(e===`hex`||e===`hex6`)&&(n=this.toHexString()),e===`hex3`&&(n=this.toHexString(!0)),e===`hex4`&&(n=this.toHex8String(!0)),e===`hex8`&&(n=this.toHex8String()),e===`name`&&(n=this.toName()),e===`hsl`&&(n=this.toHslString()),e===`hsv`&&(n=this.toHsvString()),n||this.toHexString())},clone:function(){return z(this.toString())},_applyModification:function(e,t){var n=e.apply(null,[this].concat([].slice.call(t)));return this._r=n._r,this._g=n._g,this._b=n._b,this.setAlpha(n._a),this},lighten:function(){return this._applyModification(sc,arguments)},brighten:function(){return this._applyModification(cc,arguments)},darken:function(){return this._applyModification(lc,arguments)},desaturate:function(){return this._applyModification(ic,arguments)},saturate:function(){return this._applyModification(ac,arguments)},greyscale:function(){return this._applyModification(oc,arguments)},spin:function(){return this._applyModification(uc,arguments)},_applyCombination:function(e,t){return e.apply(null,[this].concat([].slice.call(t)))},analogous:function(){return this._applyCombination(mc,arguments)},complement:function(){return this._applyCombination(dc,arguments)},monochromatic:function(){return this._applyCombination(hc,arguments)},splitcomplement:function(){return this._applyCombination(pc,arguments)},triad:function(){return this._applyCombination(fc,[3])},tetrad:function(){return this._applyCombination(fc,[4])}},z.fromRatio=function(e,t){if(bs(e)==`object`){var n={};for(var r in e)e.hasOwnProperty(r)&&(n[r]=r===`a`?e[r]:Sc(e[r]));e=n}return z(e,t)};function Cs(e){var t={r:0,g:0,b:0},n=1,r=null,i=null,a=null,o=!1,s=!1;return typeof e==`string`&&(e=el(e)),bs(e)==`object`&&(Ec(e.r)&&Ec(e.g)&&Ec(e.b)?(t=function(e,t,n){return{r:B(e,255)*255,g:B(t,255)*255,b:B(n,255)*255}}(e.r,e.g,e.b),o=!0,s=String(e.r).substr(-1)===`%`?`prgb`:`rgb`):Ec(e.h)&&Ec(e.s)&&Ec(e.v)?(r=Sc(e.s),i=Sc(e.v),t=ec(e.h,r,i),o=!0,s=`hsv`):Ec(e.h)&&Ec(e.s)&&Ec(e.l)&&(r=Sc(e.s),a=Sc(e.l),t=Ts(e.h,r,a),o=!0,s=`hsl`),e.hasOwnProperty(`a`)&&(n=e.a)),n=vc(n),{ok:o,format:e.format||s,r:Math.min(255,Math.max(t.r,0)),g:Math.min(255,Math.max(t.g,0)),b:Math.min(255,Math.max(t.b,0)),a:n}}function ws(e,t,n){e=B(e,255),t=B(t,255),n=B(n,255);var r=Math.max(e,t,n),i=Math.min(e,t,n),a,o,s=(r+i)/2;if(r==i)a=o=0;else{var c=r-i;switch(o=s>.5?c/(2-r-i):c/(r+i),r){case e:a=(t-n)/c+(t<n?6:0);break;case t:a=(n-e)/c+2;break;case n:a=(e-t)/c+4}a/=6}return{h:a,s:o,l:s}}function Ts(e,t,n){var r,i,a;e=B(e,360),t=B(t,100),n=B(n,100);function o(e,t,n){return n<0&&(n+=1),n>1&&--n,n<1/6?e+(t-e)*6*n:n<.5?t:n<2/3?e+(t-e)*(2/3-n)*6:e}if(t===0)r=i=a=n;else{var s=n<.5?n*(1+t):n+t-n*t,c=2*n-s;r=o(c,s,e+1/3),i=o(c,s,e),a=o(c,s,e-1/3)}return{r:r*255,g:i*255,b:a*255}}function Es(e,t,n){e=B(e,255),t=B(t,255),n=B(n,255);var r=Math.max(e,t,n),i=Math.min(e,t,n),a,o,s=r,c=r-i;if(o=r===0?0:c/r,r==i)a=0;else{switch(r){case e:a=(t-n)/c+(t<n?6:0);break;case t:a=(n-e)/c+2;break;case n:a=(e-t)/c+4}a/=6}return{h:a,s:o,v:s}}function ec(e,t,n){e=B(e,360)*6,t=B(t,100),n=B(n,100);var r=Math.floor(e),i=e-r,a=n*(1-t),o=n*(1-i*t),s=n*(1-(1-i)*t),c=r%6,l=[n,o,a,a,s,n][c],u=[s,n,n,o,a,a][c],d=[a,a,s,n,n,o][c];return{r:l*255,g:u*255,b:d*255}}function tc(e,t,n,r){var i=[xc(Math.round(e).toString(16)),xc(Math.round(t).toString(16)),xc(Math.round(n).toString(16))];return r&&i[0].charAt(0)==i[0].charAt(1)&&i[1].charAt(0)==i[1].charAt(1)&&i[2].charAt(0)==i[2].charAt(1)?i[0].charAt(0)+i[1].charAt(0)+i[2].charAt(0):i.join(``)}function nc(e,t,n,r,i){var a=[xc(Math.round(e).toString(16)),xc(Math.round(t).toString(16)),xc(Math.round(n).toString(16)),xc(Cc(r))];return i&&a[0].charAt(0)==a[0].charAt(1)&&a[1].charAt(0)==a[1].charAt(1)&&a[2].charAt(0)==a[2].charAt(1)&&a[3].charAt(0)==a[3].charAt(1)?a[0].charAt(0)+a[1].charAt(0)+a[2].charAt(0)+a[3].charAt(0):a.join(``)}function rc(e,t,n,r){return[xc(Cc(r)),xc(Math.round(e).toString(16)),xc(Math.round(t).toString(16)),xc(Math.round(n).toString(16))].join(``)}z.equals=function(e,t){return!e||!t?!1:z(e).toRgbString()==z(t).toRgbString()},z.random=function(){return z.fromRatio({r:Math.random(),g:Math.random(),b:Math.random()})};function ic(e,t){t=t===0?0:t||10;var n=z(e).toHsl();return n.s-=t/100,n.s=yc(n.s),z(n)}function ac(e,t){t=t===0?0:t||10;var n=z(e).toHsl();return n.s+=t/100,n.s=yc(n.s),z(n)}function oc(e){return z(e).desaturate(100)}function sc(e,t){t=t===0?0:t||10;var n=z(e).toHsl();return n.l+=t/100,n.l=yc(n.l),z(n)}function cc(e,t){t=t===0?0:t||10;var n=z(e).toRgb();return n.r=Math.max(0,Math.min(255,n.r-Math.round(255*-(t/100)))),n.g=Math.max(0,Math.min(255,n.g-Math.round(255*-(t/100)))),n.b=Math.max(0,Math.min(255,n.b-Math.round(255*-(t/100)))),z(n)}function lc(e,t){t=t===0?0:t||10;var n=z(e).toHsl();return n.l-=t/100,n.l=yc(n.l),z(n)}function uc(e,t){var n=z(e).toHsl(),r=(n.h+t)%360;return n.h=r<0?360+r:r,z(n)}function dc(e){var t=z(e).toHsl();return t.h=(t.h+180)%360,z(t)}function fc(e,t){if(isNaN(t)||t<=0)throw Error(`Argument to polyad must be a positive number`);for(var n=z(e).toHsl(),r=[z(e)],i=360/t,a=1;a<t;a++)r.push(z({h:(n.h+a*i)%360,s:n.s,l:n.l}));return r}function pc(e){var t=z(e).toHsl(),n=t.h;return[z(e),z({h:(n+72)%360,s:t.s,l:t.l}),z({h:(n+216)%360,s:t.s,l:t.l})]}function mc(e,t,n){t||=6,n||=30;var r=z(e).toHsl(),i=360/n,a=[z(e)];for(r.h=(r.h-(i*t>>1)+720)%360;--t;)r.h=(r.h+i)%360,a.push(z(r));return a}function hc(e,t){t||=6;for(var n=z(e).toHsv(),r=n.h,i=n.s,a=n.v,o=[],s=1/t;t--;)o.push(z({h:r,s:i,v:a})),a=(a+s)%1;return o}z.mix=function(e,t,n){n=n===0?0:n||50;var r=z(e).toRgb(),i=z(t).toRgb(),a=n/100;return z({r:(i.r-r.r)*a+r.r,g:(i.g-r.g)*a+r.g,b:(i.b-r.b)*a+r.b,a:(i.a-r.a)*a+r.a})},z.readability=function(e,t){var n=z(e),r=z(t);return(Math.max(n.getLuminance(),r.getLuminance())+.05)/(Math.min(n.getLuminance(),r.getLuminance())+.05)},z.isReadable=function(e,t,n){var r=z.readability(e,t),i,a=!1;switch((i=tl(n)).level+i.size){case`AAsmall`:case`AAAlarge`:a=r>=4.5;break;case`AAlarge`:a=r>=3;break;case`AAAsmall`:a=r>=7}return a},z.mostReadable=function(e,t,n){var r=null,i=0,a,o,s,c;n||={},o=n.includeFallbackColors,s=n.level,c=n.size;for(var l=0;l<t.length;l++)(a=z.readability(e,t[l]))>i&&(i=a,r=z(t[l]));return z.isReadable(e,r,{level:s,size:c})||!o?r:(n.includeFallbackColors=!1,z.mostReadable(e,[`#fff`,`#000`],n))};var gc=z.names={aliceblue:`f0f8ff`,antiquewhite:`faebd7`,aqua:`0ff`,aquamarine:`7fffd4`,azure:`f0ffff`,beige:`f5f5dc`,bisque:`ffe4c4`,black:`000`,blanchedalmond:`ffebcd`,blue:`00f`,blueviolet:`8a2be2`,brown:`a52a2a`,burlywood:`deb887`,burntsienna:`ea7e5d`,cadetblue:`5f9ea0`,chartreuse:`7fff00`,chocolate:`d2691e`,coral:`ff7f50`,cornflowerblue:`6495ed`,cornsilk:`fff8dc`,crimson:`dc143c`,cyan:`0ff`,darkblue:`00008b`,darkcyan:`008b8b`,darkgoldenrod:`b8860b`,darkgray:`a9a9a9`,darkgreen:`006400`,darkgrey:`a9a9a9`,darkkhaki:`bdb76b`,darkmagenta:`8b008b`,darkolivegreen:`556b2f`,darkorange:`ff8c00`,darkorchid:`9932cc`,darkred:`8b0000`,darksalmon:`e9967a`,darkseagreen:`8fbc8f`,darkslateblue:`483d8b`,darkslategray:`2f4f4f`,darkslategrey:`2f4f4f`,darkturquoise:`00ced1`,darkviolet:`9400d3`,deeppink:`ff1493`,deepskyblue:`00bfff`,dimgray:`696969`,dimgrey:`696969`,dodgerblue:`1e90ff`,firebrick:`b22222`,floralwhite:`fffaf0`,forestgreen:`228b22`,fuchsia:`f0f`,gainsboro:`dcdcdc`,ghostwhite:`f8f8ff`,gold:`ffd700`,goldenrod:`daa520`,gray:`808080`,green:`008000`,greenyellow:`adff2f`,grey:`808080`,honeydew:`f0fff0`,hotpink:`ff69b4`,indianred:`cd5c5c`,indigo:`4b0082`,ivory:`fffff0`,khaki:`f0e68c`,lavender:`e6e6fa`,lavenderblush:`fff0f5`,lawngreen:`7cfc00`,lemonchiffon:`fffacd`,lightblue:`add8e6`,lightcoral:`f08080`,lightcyan:`e0ffff`,lightgoldenrodyellow:`fafad2`,lightgray:`d3d3d3`,lightgreen:`90ee90`,lightgrey:`d3d3d3`,lightpink:`ffb6c1`,lightsalmon:`ffa07a`,lightseagreen:`20b2aa`,lightskyblue:`87cefa`,lightslategray:`789`,lightslategrey:`789`,lightsteelblue:`b0c4de`,lightyellow:`ffffe0`,lime:`0f0`,limegreen:`32cd32`,linen:`faf0e6`,magenta:`f0f`,maroon:`800000`,mediumaquamarine:`66cdaa`,mediumblue:`0000cd`,mediumorchid:`ba55d3`,mediumpurple:`9370db`,mediumseagreen:`3cb371`,mediumslateblue:`7b68ee`,mediumspringgreen:`00fa9a`,mediumturquoise:`48d1cc`,mediumvioletred:`c71585`,midnightblue:`191970`,mintcream:`f5fffa`,mistyrose:`ffe4e1`,moccasin:`ffe4b5`,navajowhite:`ffdead`,navy:`000080`,oldlace:`fdf5e6`,olive:`808000`,olivedrab:`6b8e23`,orange:`ffa500`,orangered:`ff4500`,orchid:`da70d6`,palegoldenrod:`eee8aa`,palegreen:`98fb98`,paleturquoise:`afeeee`,palevioletred:`db7093`,papayawhip:`ffefd5`,peachpuff:`ffdab9`,peru:`cd853f`,pink:`ffc0cb`,plum:`dda0dd`,powderblue:`b0e0e6`,purple:`800080`,rebeccapurple:`663399`,red:`f00`,rosybrown:`bc8f8f`,royalblue:`4169e1`,saddlebrown:`8b4513`,salmon:`fa8072`,sandybrown:`f4a460`,seagreen:`2e8b57`,seashell:`fff5ee`,sienna:`a0522d`,silver:`c0c0c0`,skyblue:`87ceeb`,slateblue:`6a5acd`,slategray:`708090`,slategrey:`708090`,snow:`fffafa`,springgreen:`00ff7f`,steelblue:`4682b4`,tan:`d2b48c`,teal:`008080`,thistle:`d8bfd8`,tomato:`ff6347`,turquoise:`40e0d0`,violet:`ee82ee`,wheat:`f5deb3`,white:`fff`,whitesmoke:`f5f5f5`,yellow:`ff0`,yellowgreen:`9acd32`},_c=z.hexNames=function(e){var t={};for(var n in e)e.hasOwnProperty(n)&&(t[e[n]]=n);return t}(gc);function vc(e){return e=parseFloat(e),(isNaN(e)||e<0||e>1)&&(e=1),e}function B(e,t){var n,r;typeof(n=e)==`string`&&n.indexOf(`.`)!=-1&&parseFloat(n)===1&&(e=`100%`);var i=typeof(r=e)==`string`&&r.indexOf(`%`)!=-1;return e=Math.min(t,Math.max(0,parseFloat(e))),i&&(e=parseInt(e*t,10)/100),Math.abs(e-t)<1e-6?1:e%t/parseFloat(t)}function yc(e){return Math.min(1,Math.max(0,e))}function bc(e){return parseInt(e,16)}function xc(e){return e.length==1?`0`+e:``+e}function Sc(e){return e<=1&&(e=e*100+`%`),e}function Cc(e){return Math.round(parseFloat(e)*255).toString(16)}function wc(e){return bc(e)/255}var Tc=function(){var e=`(?:[-\\+]?\\d*\\.\\d+%?)|(?:[-\\+]?\\d+%?)`,t=`[\\s|\\(]+(`+e+`)[,|\\s]+(`+e+`)[,|\\s]+(`+e+`)\\s*\\)?`,n=`[\\s|\\(]+(`+e+`)[,|\\s]+(`+e+`)[,|\\s]+(`+e+`)[,|\\s]+(`+e+`)\\s*\\)?`;return{CSS_UNIT:new RegExp(e),rgb:RegExp(`rgb`+t),rgba:RegExp(`rgba`+n),hsl:RegExp(`hsl`+t),hsla:RegExp(`hsla`+n),hsv:RegExp(`hsv`+t),hsva:RegExp(`hsva`+n),hex3:/^#?([0-9a-fA-F]{1})([0-9a-fA-F]{1})([0-9a-fA-F]{1})$/,hex6:/^#?([0-9a-fA-F]{2})([0-9a-fA-F]{2})([0-9a-fA-F]{2})$/,hex4:/^#?([0-9a-fA-F]{1})([0-9a-fA-F]{1})([0-9a-fA-F]{1})([0-9a-fA-F]{1})$/,hex8:/^#?([0-9a-fA-F]{2})([0-9a-fA-F]{2})([0-9a-fA-F]{2})([0-9a-fA-F]{2})$/}}();function Ec(e){return!!Tc.CSS_UNIT.exec(e)}function el(e){e=e.replace(xs,``).replace(Ss,``).toLowerCase();var t=!1;if(gc[e])e=gc[e],t=!0;else if(e==`transparent`)return{r:0,g:0,b:0,a:0,format:`name`};var n;return(n=Tc.rgb.exec(e))?{r:n[1],g:n[2],b:n[3]}:(n=Tc.rgba.exec(e))?{r:n[1],g:n[2],b:n[3],a:n[4]}:(n=Tc.hsl.exec(e))?{h:n[1],s:n[2],l:n[3]}:(n=Tc.hsla.exec(e))?{h:n[1],s:n[2],l:n[3],a:n[4]}:(n=Tc.hsv.exec(e))?{h:n[1],s:n[2],v:n[3]}:(n=Tc.hsva.exec(e))?{h:n[1],s:n[2],v:n[3],a:n[4]}:(n=Tc.hex8.exec(e))?{r:bc(n[1]),g:bc(n[2]),b:bc(n[3]),a:wc(n[4]),format:t?`name`:`hex8`}:(n=Tc.hex6.exec(e))?{r:bc(n[1]),g:bc(n[2]),b:bc(n[3]),format:t?`name`:`hex`}:(n=Tc.hex4.exec(e))?{r:bc(n[1]+``+n[1]),g:bc(n[2]+``+n[2]),b:bc(n[3]+``+n[3]),a:wc(n[4]+``+n[4]),format:t?`name`:`hex8`}:(n=Tc.hex3.exec(e))?{r:bc(n[1]+``+n[1]),g:bc(n[2]+``+n[2]),b:bc(n[3]+``+n[3]),format:t?`name`:`hex`}:!1}function tl(e){var t,n;return e||={level:`AA`,size:`small`},t=(e.level||`AA`).toUpperCase(),n=(e.size||`small`).toLowerCase(),t!==`AA`&&t!==`AAA`&&(t=`AA`),n!==`small`&&n!==`large`&&(n=`small`),{level:t,size:n}}const nl={r:256,g:256,b:256,a:1},rl={h:360,s:1,v:1,a:1};function il(e,t,n){let r={};for(let i in e)e.hasOwnProperty(i)&&(r[i]=n===0?0:(t[i]-e[i])/n);return r}function al(e,t,n,r){let i={};for(let a in t)t.hasOwnProperty(a)&&(i[a]=e[a]*n+t[a],i[a]=i[a]<0?i[a]+r[a]:r[a]===1?i[a]:i[a]%r[a]);return i}function ol(e,t,n){let r=e.color.toRgb(),i=il(r,t.color.toRgb(),n),a=[e.color];for(let e=1;e<n;e++){let t=al(i,r,e,nl);a.push(z(t))}return a}function sl(e,t,n,r){let i=e.color.toHsv(),a=t.color.toHsv(),o;if(i.s===0||a.s===0)return ol(e,t,n);if(typeof r==`boolean`)o=r;else{let e=i.h<a.h&&a.h-i.h<180||i.h>a.h&&i.h-a.h>180;o=r===`long`&&e||r===`short`&&!e}let s=il(i,a,n),c=[e.color],l;l=i.h<=a.h&&!o||i.h>=a.h&&o?a.h-i.h:o?360-a.h+i.h:360-i.h+a.h,s.h=(-1)**!!o*Math.abs(l)/n;for(let e=1;e<n;e++){let t=al(s,i,e,rl);c.push(z(t))}return c}function cl(e,t){let n=e.length;if(t=parseInt(t,10),isNaN(t)||t<2)throw Error(`Invalid number of steps (< 2)`);if(t<n)throw Error(`Number of steps cannot be inferior to number of stops`);let r=[];for(let i=1;i<n;i++){let n=(t-1)*(e[i].pos-e[i-1].pos);r.push(Math.max(1,Math.round(n)))}let i=1;for(let e=n-1;e--;)i+=r[e];for(;i!==t;)if(i<t){let e=Math.min.apply(null,r);r[r.indexOf(e)]++,i++}else{let e=Math.max.apply(null,r);r[r.indexOf(e)]--,i--}return r}function ll(e,t,n,r){if(t<0||t>1)throw Error(`Position must be between 0 and 1`);let i,a;for(let n=0,r=e.length;n<r-1;n++)if(t>=e[n].pos&&t<e[n+1].pos){i=e[n],a=e[n+1];break}return i||=a=e[e.length-1],z(al(il(i.color[n](),a.color[n](),(a.pos-i.pos)*100),i.color[n](),(t-i.pos)*100,r))}var ul=class e{constructor(e){if(e.length<2)throw Error(`Invalid number of stops (< 2)`);let t=e[0].pos!==void 0,n=e.length,r=-1,i=!1;this.stops=e.map((e,a)=>{let o=e.pos!==void 0;if(t^o)throw Error(`Cannot mix positionned and not posionned color stops`);if(o){let t=e.color!==void 0;if(!t&&(i||a===0||a===n-1))throw Error(`Cannot define two consecutive position-only stops`);if(i=!t,(e={color:t?z(e.color):null,colorLess:!t,pos:e.pos}).pos<0||e.pos>1)throw Error(`Color stops positions must be between 0 and 1`);if(e.pos<r)throw Error(`Color stops positions are not ordered`);r=e.pos}else e={color:z(e.color===void 0?e:e.color),pos:a/(n-1)};return e}),this.stops[0].pos!==0&&(this.stops.unshift({color:this.stops[0].color,pos:0}),n++),this.stops[n-1].pos!==1&&this.stops.push({color:this.stops[n-1].color,pos:1})}reverse(){let t=[];return this.stops.forEach(e=>{t.push({color:e.color,pos:1-e.pos})}),new e(t.reverse())}loop(){let t=[],n=[];return this.stops.forEach(e=>{t.push({color:e.color,pos:e.pos/2})}),this.stops.slice(0,-1).forEach(e=>{n.push({color:e.color,pos:1-e.pos/2})}),new e(t.concat(n.reverse()))}rgb(e){let t=cl(this.stops,e),n=[];this.stops.forEach((e,t)=>{e.colorLess&&(e.color=ol(this.stops[t-1],this.stops[t+1],2)[1])});for(let e=0,r=this.stops.length;e<r-1;e++){let r=ol(this.stops[e],this.stops[e+1],t[e]);n.splice(n.length,0,...r)}return n.push(this.stops[this.stops.length-1].color),n}hsv(e,t){let n=cl(this.stops,e),r=[];this.stops.forEach((e,n)=>{e.colorLess&&(e.color=sl(this.stops[n-1],this.stops[n+1],2,t)[1])});for(let e=0,i=this.stops.length;e<i-1;e++){let i=sl(this.stops[e],this.stops[e+1],n[e],t);r.splice(r.length,0,...i)}return r.push(this.stops[this.stops.length-1].color),r}css(e,t){e||=`linear`,t||=e===`linear`?`to right`:`ellipse at center`;let n=e+`-gradient(`+t;return this.stops.forEach(e=>{n+=`, `+(e.colorLess?``:e.color.toRgbString()+` `)+e.pos*100+`%`}),n+=`)`}rgbAt(e){return ll(this.stops,e,`toRgb`,nl)}hsvAt(e){return ll(this.stops,e,`toHsv`,rl)}};function dl(e){if(arguments.length===1){if(!Array.isArray(arguments[0]))throw Error(`"stops" is not an array`);e=arguments[0]}else e=Array.prototype.slice.call(arguments);return new ul(e)}function fl(e){let t=`gradientSegments`in e?e.gradientSegments:[{pos:0,color:e.colorMin},{pos:1,color:e.colorMax}],n=e.min,r=e.max,i=e.value;if(i<n||i>r)return;let a=dl(t),o;return o=(i-n)/(r-n),o=Math.round(o*100)/100,a.rgbAt(o).toHexString()}function pl(e){let t=Object.values(e).filter(e=>typeof e==`number`);return Object.entries(e).filter(([e,n])=>t.indexOf(+e)===-1).map(([e,t])=>t)}function ml(e,t=`|`){return e.map(e=>au(e)).join(t)}function hl(e,t){return typeof t==`bigint`?t.toString():t}function gl(e){return new id(e)}function _l(e){let t=+!!e.startsWith(`^`),n=e.endsWith(`$`)?e.length-1:e.length;return e.slice(t,n)}function vl(e,t,n){Object.defineProperty(e,t,{value:n,writable:!0,enumerable:!0,configurable:!0})}function yl(e){let t=Object.getOwnPropertyDescriptor(e,`shape`);return t?.get?t.get.raw:t?.value}function bl(e){return yl(e._zod.def)??e._zod.def.shape}function xl(e,t,n){Object.defineProperty(e,t,{get(){let e=n();return vl(this,t,e),e},enumerable:!0,configurable:!0})}function Sl(e,t,n){t in e?vl(e,t,n):e[t]=n}function Cl(e,t,n,r){let i=bl(t);for(let a of n){let n=Object.getOwnPropertyDescriptor(i,a);n.enumerable&&(n.get?xl(e,a,()=>{let e=t._zod.def.shape[a];return r?r(e,a):e}):Sl(e,a,r?r(n.value,a):n.value))}}function wl(e,t){for(let n of Reflect.ownKeys(t)){let r=Object.getOwnPropertyDescriptor(t,n);r.enumerable&&(r.get?xl(e,n,()=>t[n]):Sl(e,n,r.value))}}function Tl(...e){let t={};for(let n of e){let e=Object.getOwnPropertyDescriptors(n);Object.assign(t,e)}return Object.defineProperties({},t)}function El(e){return JSON.stringify(e)}function eu(e){return typeof e==`object`&&!!e&&!Array.isArray(e)}function tu(e){if(eu(e)===!1)return!1;let t=e.constructor;if(t===void 0||typeof t!=`function`)return!0;let n=t.prototype;return eu(n)!==!1&&Object.prototype.hasOwnProperty.call(n,`isPrototypeOf`)!==!1}function nu(e){return tu(e)?{...e}:Array.isArray(e)?[...e]:e instanceof Map?new Map(e):e instanceof Set?new Set(e):e}function ru(e){return e.replace(/[.*+?^${}()|[\]\\]/g,`\\$&`)}function iu(e,t,n){let r=new e._zod.constr(t??e._zod.def);return(!t||n?.parent)&&(r._zod.parent=e),r}function V(e){let t=e;if(!t)return{};if(typeof t==`string`)return{error:()=>t};if(t?.message!==void 0){if(t?.error!==void 0)throw Error("Cannot specify both `message` and `error` params");t.error=t.message}return delete t.message,typeof t.error==`string`?{...t,error:()=>t.error}:t}function au(e){return typeof e==`bigint`?e.toString()+`n`:typeof e==`string`?`"${e}"`:`${e}`}function ou(e,t){let n=e._zod.def,r=n.checks;if(r&&r.length>0)throw Error(`.pick() cannot be used on object schemas containing refinements`);let i={};return Cl(i,e,su(e,t)),iu(e,Tl(n,{shape:i,checks:[]}))}function su(e,t){let n=bl(e),r=[];for(let e of Reflect.ownKeys(t)){if(!Object.getOwnPropertyDescriptor(n,e)?.enumerable)throw Error(`Unrecognized key: "${String(e)}"`);t[e]&&r.push(e)}return r}function cu(e,t){let n=e._zod.def,r=n.checks;if(r&&r.length>0)throw Error(`.omit() cannot be used on object schemas containing refinements`);let i=new Set(su(e,t)),a={};return Cl(a,e,Reflect.ownKeys(bl(e)).filter(e=>!i.has(e))),iu(e,Tl(n,{shape:a,checks:[]}))}function lu(e,t){if(!tu(t))throw Error(`Invalid input to extend: expected a plain object`);let n=e._zod.def.checks;if(n&&n.length>0){let n=bl(e);for(let e of Reflect.ownKeys(t))if(Object.getOwnPropertyDescriptor(n,e)!==void 0)throw Error("Cannot overwrite keys on object schemas containing refinements. Use `.safeExtend()` instead.")}return iu(e,Tl(e._zod.def,{shape:uu(e,t)}))}function uu(e,t){let n={};return Cl(n,e,Reflect.ownKeys(bl(e))),wl(n,t),n}function du(e,t){if(!t?._zod?.def)throw Error("Invalid input to merge: expected an object schema. To merge a plain shape, use `.extend()`.");if(e._zod.def.checks?.length)throw Error(`.merge() cannot be used on object schemas containing refinements. Use .safeExtend() instead.`);let n={};return Cl(n,e,Reflect.ownKeys(bl(e))),Cl(n,t,Reflect.ownKeys(bl(t))),iu(e,Tl(e._zod.def,{shape:n,get catchall(){return t._zod.def.catchall},checks:t._zod.def.checks??[]}))}function fu(e,t,n,r=`partial`){let i=t._zod.def.checks;if(i&&i.length>0)throw Error(`.${r}() cannot be used on object schemas containing refinements`);let a=n?new Set(su(t,n)):void 0,o={};return Cl(o,t,Reflect.ownKeys(bl(t)),e&&((t,n)=>a&&!a.has(n)?t:new e({type:`optional`,innerType:t}))),iu(t,Tl(t._zod.def,{shape:o,checks:[]}))}function pu(e,t,n){let r=n?new Set(su(t,n)):void 0,i={};return Cl(i,t,Reflect.ownKeys(bl(t)),(t,n)=>r&&!r.has(n)?t:new e({type:`nonoptional`,innerType:t})),iu(t,Tl(t._zod.def,{shape:i}))}function mu(e,t=0){if(e.aborted===!0)return!0;for(let n=t;n<e.issues.length;n++)if(e.issues[n]?.continue!==!0)return!0;return!1}function hu(e,t=0){if(e.aborted===!0)return!0;for(let n=t;n<e.issues.length;n++)if(e.issues[n]?.continue===!1)return!0;return!1}function gu(e,t){return t.map(t=>{var n;return(n=t).path??(n.path=[]),t.path.unshift(e),t})}function _u(e){return typeof e==`string`?e:e?.message}function vu(e){let t=[];for(let n of e??[]){let e=n._zod.def;if(!/_(length|size)$|_equals$/.test(e.check))break;let r=e.maximum??e.length??e.size;r>=0&&t.push([r,n])}return t}function yu(e,t,n){var r;for(let i=t;i<e.length;i++)(r=e[i]).schema??(r.schema=n)}function bu(e,t,n){var r;let i=e.inst?._zod?.traits;i?.has(`$ZodType`)&&(i.has(`$ZodCheck`)?(r=e).schema??(r.schema=e.inst):e.schema=e.inst);let a=e.schema===e.inst?void 0:e.schema?._zod.def?.error,o=e.message?e.message:_u(e.inst?._zod.def?.error?.(e))??_u(a?.(e))??_u(t?.error?.(e))??_u(n.customError?.(e))??_u(n.localeError?.(e))??`Invalid input`,s={};for(let t of Object.keys(e))t!==`inst`&&t!==`schema`&&t!==`continue`&&t!==`input`&&t!==`__proto__`&&(s[t]=e[t]);return s.path??=[],s.message=o,t?.reportInput&&(s.input=e.input),s}function xu(e){let t=e.length;if(!ud.test(e))return t;let n=t;for(let r=0;r<t-1;r++)(e.charCodeAt(r)&64512)==55296&&(e.charCodeAt(r+1)&64512)==56320&&(n--,r++);return n}function Su(e){return Array.isArray(e)?`array`:typeof e==`string`?`string`:`unknown`}function Cu(e){let t=typeof e;switch(t){case`number`:return Number.isNaN(e)?`nan`:`number`;case`object`:{if(e===null)return`null`;if(Array.isArray(e))return`array`;let t=e;if(t&&Object.getPrototypeOf(t)!==Object.prototype&&`constructor`in t&&t.constructor)return t.constructor.name}}return t}function wu(...e){let[t,n,r]=e;return typeof t==`string`?{message:t,code:`custom`,input:n,inst:r}:{...t}}function Tu(e,t){for(let n in t){let r=Object.getOwnPropertyDescriptor(t,n);r.get?Object.defineProperty(e,n,{...r,enumerable:!1}):nd(e,n,r.value)}}function Eu(e,t,n,r=!0){return Object.defineProperty(e,t,{configurable:!0,writable:!0,enumerable:r,value:n}),n}function ed(e,t,n){return Eu(e,t,n,!1)}/* @__NO_SIDE_EFFECTS__ */
function td(e,t){for(let n in e){let r=e[n];Object.defineProperty(t,n,{configurable:!0,enumerable:!0,get(){return Eu(this,n,r(this))},set(e){Eu(this,n,e)}})}return t}function nd(e,t,n){Object.defineProperty(e,t,{configurable:!0,get(){return this==null?n:Eu(this,t,n.bind(this))},set(e){Eu(this,t,e)}})}function H(e,t,n){let r=Object.getPrototypeOf(e._zod);t in r&&dd!==e._zod?dd=void 0:(dd=e._zod,Object.defineProperty(r,t,{configurable:!0,get(){Object.defineProperty(this,t,pd);let e=fd;fd=!1;try{let r=n(this);return fd?delete this[t]:Object.defineProperty(this,t,{configurable:!0,writable:!0,value:r}),fd||=e,r}catch(n){throw delete this[t],fd||=e,n}},set(e){Object.defineProperty(this,t,{configurable:!0,writable:!0,value:e})}}))}function rd(e,t,n,r){let i=function(e,t){let n=Object.getPrototypeOf(e);return t in n?void 0:n}(e,t);i&&Object.defineProperty(i,t,{configurable:!0,get(){let e={configurable:!0,writable:!0,enumerable:r,value:void 0};return Object.defineProperty(this,t,e),e.value=n(this),Object.defineProperty(this,t,e),e.value},set(e){Object.defineProperty(this,t,{configurable:!0,writable:!0,enumerable:r,value:e})}})}var id,ad,od,sd,cd,ld,ud,dd,fd,pd,md,hd=o((()=>{wd(),id=class{constructor(e){this._getter=e,this._value=void 0}get value(){let e=this._getter;return e!==void 0&&(this._value=e(),this._getter=void 0),this._value}},ad=`captureStackTrace`in Error?Error.captureStackTrace:(...e)=>{},od=/* @__PURE__*/ gl(()=>{if(Cd.jitless||typeof navigator<`u`&&navigator?.userAgent?.includes(`Cloudflare`))return!1;try{return Function(``),!0}catch{return!1}}),sd=/* @__PURE__*/ new Set([`string`,`number`,`symbol`]),cd={safeint:[-(2**53-1),2**53-1],int32:[-0x80000000,0x7fffffff],uint32:[0,0xffffffff],float32:[-34028234663852886e22,34028234663852886e22],float64:[-Number.MAX_VALUE,Number.MAX_VALUE]},ld={int64:[/* @__PURE__*/ BigInt(`-9223372036854775808`),/* @__PURE__*/ BigInt(`9223372036854775807`)],uint64:[/* @__PURE__*/ BigInt(0),/* @__PURE__*/ BigInt(`18446744073709551615`)]},ud=/[\uD800-\uDBFF]/,fd=!1,pd={configurable:!0,get(){fd=!0}},md=`~constantCatch`}));function gd(e){let t=bd;if(t){let n=t.stackTraceLimit;if(typeof n==`number`){try{t.stackTraceLimit=0}catch{return bd=null,new e}try{return new e}finally{t.stackTraceLimit=n}}}return new e}/* @__NO_SIDE_EFFECTS__ */
function U(e,t,n,r){function i(e){this.def=e,this.constr=u,this.traits=/* @__PURE__ */ new Set}i.prototype={};let a=n,o=a&&/* @__PURE__ */ new WeakSet;function s(n,r){if(!n._zod){yd.value=new i(r);try{Object.defineProperty(n,"_zod",yd)}finally{yd.value=void 0}}else if(n._zod.traits.has(e))return;if(n._zod.traits.add(e),t(n,r),o){let e=Object.getPrototypeOf(n),t=n._zod.constr.prototype,r=e;for(;r&&r!==t;)r=Object.getPrototypeOf(r);let i=r??e;o.has(i)||(o.add(i),Tu(i,a))}let s=u.prototype;for(let e in s)Object.prototype.hasOwnProperty.call(s,e)&&(e in n||(n[e]=s[e].bind(n)))}let c=r?.Parent??Object;class l extends c{}Object.defineProperty(l,"name",{value:e});function u(e){let t=r?.Parent?gd(l):this;s(t,e);let n=t._zod.deferred;if(n){for(let e of n)e();t._zod.deferred=void 0}let i=globalThis.__zod_globalConfig?.postProcessor;return i&&i(t),t}return Object.defineProperty(u,"init",{value:s}),Object.defineProperty(u,Symbol.hasInstance,{value:t=>r?.Parent&&t instanceof r.Parent?!0:t?._zod?.traits?.has(e)}),Object.defineProperty(u,"name",{value:e}),u}function _d(e){return e&&Object.assign(Cd,e),Cd}var vd,yd,bd,xd,Sd,Cd,wd=o((()=>{hd(),yd={value:void 0,enumerable:!1},bd=`captureStackTrace`in Error?Error:null,xd=class extends Error{constructor(){super(`Encountered Promise during synchronous parse. Use .parseAsync() instead.`)}},Sd=class extends Error{constructor(e){super(`Encountered unidirectional transform during encode: ${e}`),this.name=`ZodEncodeError`}},(vd=globalThis).__zod_globalConfig??(vd.__zod_globalConfig={}),Cd=globalThis.__zod_globalConfig}));function Td(){let e=this._zod;return e.message??=JSON.stringify(e.def,hl,2),e.message}function Ed(e){this._zod.message=e}function ef(e,t,n){return Object.prototype.hasOwnProperty.call(e,t)||(t===`__proto__`?Object.defineProperty(e,t,{value:n(),writable:!0,enumerable:!0,configurable:!0}):e[t]=n()),e[t]}function tf(e,t=e=>e.message){let n={},r=[];for(let i of e.issues)i.path.length>0?ef(n,i.path[0],()=>[]).push(t(i)):r.push(t(i));return{formErrors:r,fieldErrors:n}}function nf(e,t=e=>e.message){let n={_errors:[]},r=(e,i=[])=>{for(let a of e.issues)if(a.code===`invalid_union`&&a.errors.length)a.errors.map(e=>r({issues:e},[...i,...a.path]));else if(a.code===`invalid_key`)r({issues:a.issues},[...i,...a.path]);else if(a.code===`invalid_element`)r({issues:a.issues},[...i,...a.path]);else{let e=[...i,...a.path];if(e.length===0)n._errors.push(t(a));else{let r=n,i=0;for(;i<e.length;){let n=e[i],o=i===e.length-1;if(n===`_errors`){o&&r._errors.push(t(a)),i++;continue}Object.prototype.hasOwnProperty.call(r,n)||Object.defineProperty(r,n,{value:{_errors:[]},enumerable:!0,writable:!0,configurable:!0});let s=r[n];o&&s._errors.push(t(a)),r=s,i++}}}};return r(e),n}var rf,af,of,sf,cf,lf=o((()=>{wd(),hd(),rf={get:Td,set:Ed,enumerable:!0,configurable:!0},af={value:void 0,enumerable:!1},of=/* @__PURE__ */ new WeakSet([Object.prototype,Error.prototype]),sf=(e,t)=>{e.name=`$ZodError`,af.value=t,Object.defineProperty(e,"issues",af),af.value=void 0,Object.defineProperty(e,"message",rf);let n=Object.getPrototypeOf(e);of.has(n)||(of.add(n),Object.defineProperty(n,"toString",{configurable:!0,enumerable:!1,get(){let e=()=>this.message;return Object.defineProperty(this,"toString",{value:e,configurable:!0,writable:!0}),e},set(e){Object.defineProperty(this,"toString",{value:e,configurable:!0,writable:!0})}}))},cf=/* @__PURE__ */ U(`$ZodError`,sf)}));function uf(e,t){return{callee:t?.callee??e,Err:t?.Err}}function df(e,t,n){let r;return{success:!1,get error(){return r||(r=new e(t.map(e=>bu(e,n,_d()))),n=t=void 0),r},set error(e){r=e,n=t=void 0}}}function ff(e,t,n){let r=n?{...n,async:!1,abortEarly:!0}:{async:!1,abortEarly:!0},i=e._zod.bag.fallbackRun,a;if(i?(r[vf]=!0,a=i({value:t,issues:[]},r)):a=e._zod.run({value:t,issues:[]},r),a instanceof Promise)throw new xd;return a.issues.length===0}var pf,mf,hf,gf,_f,vf,yf,bf,xf,Sf,Cf,wf,Tf,Ef,ep,tp,np=o((()=>{wd(),hd(),pf=e=>{let t=(n,r,i,a)=>{let o=i?{...i,async:!1}:{async:!1},s=n._zod.run({value:r,issues:[]},o);if(s instanceof Promise)throw new xd;if(s.issues.length){let n=new((a?.Err)??e)(s.issues.map(e=>bu(e,o,_d())));throw ad(n,a?.callee??t),n}return s.value};return t},mf=e=>{let t=async(n,r,i,a)=>{let o=i?{...i,async:!0}:{async:!0},s=n._zod.run({value:r,issues:[]},o);if(s instanceof Promise&&(s=await s),s.issues.length){let n=new((a?.Err)??e)(s.issues.map(e=>bu(e,o,_d())));throw ad(n,a?.callee??t),n}return s.value};return t},hf=e=>(t,n,r)=>{let i=r?{...r,async:!1}:{async:!1},a=t._zod.run({value:n,issues:[]},i);if(a instanceof Promise)throw new xd;return a.issues.length?df(e,a.issues,i):{success:!0,data:a.value}},gf=e=>async(t,n,r)=>{let i=r?{...r,async:!0}:{async:!0},a=t._zod.run({value:n,issues:[]},i);return a instanceof Promise&&(a=await a),a.issues.length?df(e,a.issues,i):{success:!0,data:a.value}},_f=/* @__PURE__ */ Symbol.for(`zod.compile.invalid`),vf=/* @__PURE__ */ Symbol.for(`zod.compile.fallback`),yf=((e,t,n)=>{let r=e._zod.bag.validator;if(r!==void 0){if(r(t)!==_f)return!0;if(r.definite===!0&&n===void 0)return!1}return ff(e,t,n)}),bf=async(e,t,n)=>{let r=n?{...n,async:!0,abortEarly:!0}:{async:!0,abortEarly:!0},i=e._zod.run({value:t,issues:[]},r);return i instanceof Promise&&(i=await i),i.issues.length===0},xf=e=>{let t=pf(e),n=(e,r,i,a)=>{let o=i?{...i,direction:`backward`}:{direction:`backward`};return t(e,r,o,uf(n,a))};return n},Sf=e=>{let t=pf(e),n=(e,r,i,a)=>t(e,r,i,uf(n,a));return n},Cf=e=>{let t=mf(e),n=async(e,r,i,a)=>{let o=i?{...i,direction:`backward`}:{direction:`backward`};return await t(e,r,o,uf(n,a))};return n},wf=e=>{let t=mf(e),n=async(e,r,i,a)=>await t(e,r,i,uf(n,a));return n},Tf=e=>(t,n,r)=>{let i=r?{...r,direction:`backward`}:{direction:`backward`};return hf(e)(t,n,i)},Ef=e=>(t,n,r)=>hf(e)(t,n,r),ep=e=>async(t,n,r)=>{let i=r?{...r,direction:`backward`}:{direction:`backward`};return gf(e)(t,n,i)},tp=e=>async(t,n,r)=>gf(e)(t,n,r)}));function rp(e){let t=`(?:[01]\\d|2[0-3]):[0-5]\\d`;return typeof e.precision==`number`?e.precision===-1?`${t}`:e.precision===0?`${t}:[0-5]\\d`:`${t}:[0-5]\\d\\.\\d{${e.precision}}`:e.seconds?`${t}:[0-5]\\d(?:\\.\\d+)?`:`${t}(?::[0-5]\\d(?:\\.\\d+)?)?`}function ip(e){let t=[`Z`];e.offset&&t.push(`([+-](?:[01]\\d|2[0-3]):[0-5]\\d)`);let n=`${rp({precision:e.precision,seconds:!0})}(?:${t.join(`|`)})`,r=e.local?`${n}|${rp({precision:e.precision})}`:n;return RegExp(`^${wp}T(?:${r})$`)}var ap,op,sp,cp,lp,up,dp,fp,pp,mp,hp,gp,_p,vp,yp,bp,xp,Sp,Cp,wp,Tp,Ep,em,tm,nm,rm=o((()=>{ap=/^[cC][0-9a-z]{6,}$/,op=/^[0-9a-z]+$/,sp=/^[0-7][0-9A-HJKMNP-TV-Za-hjkmnp-tv-z]{25}$/,cp=/^[0-9a-vA-V]{20}$/,lp=/^[A-Za-z0-9]{27}$/,up=/^[a-zA-Z0-9_-]{21}$/,dp=/^P(?:(\d+W)|(?!.*W)(?=\d|T\d)(\d+Y)?(\d+M)?(\d+D)?(T(?=\d)(\d+H)?(\d+M)?(\d+([.,]\d+)?S)?)?)$/,fp=/^([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12})$/,pp=e=>e?RegExp(`^([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-${e}[0-9a-fA-F]{3}-[89abAB][0-9a-fA-F]{3}-[0-9a-fA-F]{12})$`):/^([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[1-8][0-9a-fA-F]{3}-[89abAB][0-9a-fA-F]{3}-[0-9a-fA-F]{12}|00000000-0000-0000-0000-000000000000|ffffffff-ffff-ffff-ffff-ffffffffffff)$/,mp=/^(?:[A-Za-z0-9_'+\-]+\.)*[A-Za-z0-9_'+\-]*[A-Za-z0-9_+-]@(?:[A-Za-z0-9][A-Za-z0-9\-]*\.)+[A-Za-z]{2,}$/,hp=`^(?=[\\s\\S]*[\\p{Extended_Pictographic}\\p{Regional_Indicator}\\u20E3])[\\p{Extended_Pictographic}\\p{Emoji_Component}]+$`,gp=/^(?:(?:25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[1-9][0-9]|[0-9])\.){3}(?:25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[1-9][0-9]|[0-9])$/,_p=/^(([0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}|([0-9a-fA-F]{1,4}:){1,7}:|([0-9a-fA-F]{1,4}:){1,6}:[0-9a-fA-F]{1,4}|([0-9a-fA-F]{1,4}:){1,5}(:[0-9a-fA-F]{1,4}){1,2}|([0-9a-fA-F]{1,4}:){1,4}(:[0-9a-fA-F]{1,4}){1,3}|([0-9a-fA-F]{1,4}:){1,3}(:[0-9a-fA-F]{1,4}){1,4}|([0-9a-fA-F]{1,4}:){1,2}(:[0-9a-fA-F]{1,4}){1,5}|[0-9a-fA-F]{1,4}:((:[0-9a-fA-F]{1,4}){1,6})|:((:[0-9a-fA-F]{1,4}){1,7}|:))$/,vp=/^((25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[1-9][0-9]|[0-9])\.){3}(25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[1-9][0-9]|[0-9])\/([0-9]|[1-2][0-9]|3[0-2])$/,yp=/^(([0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}|([0-9a-fA-F]{1,4}:){1,7}:|([0-9a-fA-F]{1,4}:){1,6}:[0-9a-fA-F]{1,4}|([0-9a-fA-F]{1,4}:){1,5}(:[0-9a-fA-F]{1,4}){1,2}|([0-9a-fA-F]{1,4}:){1,4}(:[0-9a-fA-F]{1,4}){1,3}|([0-9a-fA-F]{1,4}:){1,3}(:[0-9a-fA-F]{1,4}){1,4}|([0-9a-fA-F]{1,4}:){1,2}(:[0-9a-fA-F]{1,4}){1,5}|[0-9a-fA-F]{1,4}:((:[0-9a-fA-F]{1,4}){1,6})|:((:[0-9a-fA-F]{1,4}){1,7}|:))\/(12[0-8]|1[01][0-9]|[1-9]?[0-9])$/,bp=/^$|^(?:[0-9a-zA-Z+/]{4})*(?:(?:[0-9a-zA-Z+/]{2}==)|(?:[0-9a-zA-Z+/]{3}=))?$/,xp=/^(?:[A-Za-z0-9_-]{4})*(?:[A-Za-z0-9_-]{2,3})?$/,Sp=/^https?$/,Cp=/^\+[1-9]\d{6,14}$/,wp=`(?:(?:\\d\\d[2468][048]|\\d\\d[13579][26]|\\d\\d0[48]|[02468][048]00|[13579][26]00)-02-29|\\d{4}-(?:(?:0[13578]|1[02])-(?:0[1-9]|[12]\\d|3[01])|(?:0[469]|11)-(?:0[1-9]|[12]\\d|30)|(?:02)-(?:0[1-9]|1\\d|2[0-8])))`,Tp=/*@__PURE__*/ function(e){return RegExp(`^${e}$`)}(wp),Ep=/^[\s\S]{0,}$/,em=/^-?\d+(?:\.\d+)?$/,tm=/^[^A-Z]*$/,nm=/^[^a-z]*$/})),im,am,om,sm,cm,lm,um,dm,fm,pm,mm,hm,gm,_m,vm,ym,bm,xm,Sm=o((()=>{wd(),rm(),hd(),im=/*@__PURE__*/ U(`$ZodCheck`,(e,t)=>{var n;e._zod??={},e._zod.def=t,(n=e._zod).onattach??(n.onattach=[])}),am=e=>{let t=e.value;return t!=null&&t.length!==void 0},om={number:`number`,bigint:`bigint`,object:`date`},sm=/*@__PURE__*/ U(`$ZodCheckLessThan`,(e,t)=>{im.init(e,t);let n=om[typeof t.value];e._zod.check=r=>{(t.inclusive?r.value<=t.value:r.value<t.value)||r.issues.push({origin:om[typeof r.value]??n,code:`too_big`,maximum:typeof t.value==`object`?t.value.getTime():t.value,input:r.value,inclusive:t.inclusive,inst:e,continue:!t.abort})}}),cm=/*@__PURE__*/ U(`$ZodCheckGreaterThan`,(e,t)=>{im.init(e,t);let n=om[typeof t.value];e._zod.check=r=>{(t.inclusive?r.value>=t.value:r.value>t.value)||r.issues.push({origin:om[typeof r.value]??n,code:`too_small`,minimum:typeof t.value==`object`?t.value.getTime():t.value,input:r.value,inclusive:t.inclusive,inst:e,continue:!t.abort})}}),lm=/*@__PURE__*/ U(`$ZodCheckMultipleOf`,(e,t)=>{im.init(e,t),e._zod.check=n=>{if(typeof n.value!=typeof t.value)throw Error(`Cannot mix number and bigint in multiple_of check.`);(typeof n.value==`bigint`?t.value!==BigInt(0)&&n.value%t.value===BigInt(0):function(e,t){let n=e/t,r=Math.round(n),i=4*2**-52*Math.max(Math.abs(n),1);return Math.abs(n-r)<i?0:n-r}(n.value,t.value)===0)||n.issues.push({origin:typeof n.value,code:`not_multiple_of`,divisor:t.value,input:n.value,inst:e,continue:!t.abort})}}),um=/*@__PURE__*/ U(`$ZodCheckNumberFormat`,(e,t)=>{im.init(e,t),t.format=t.format||`float64`;let n=t.format?.includes(`int`),r=n?`int`:`number`,[i,a]=cd[t.format];e._zod.check=o=>{let s=o.value;if(n){if(!Number.isInteger(s)){o.issues.push({expected:r,format:t.format,code:`invalid_type`,continue:!1,input:s,inst:e});return}if(!Number.isSafeInteger(s)){s>0?o.issues.push({input:s,code:`too_big`,maximum:2**53-1,note:`Integers must be within the safe integer range.`,inst:e,origin:r,inclusive:!0,continue:!t.abort}):o.issues.push({input:s,code:`too_small`,minimum:-(2**53-1),note:`Integers must be within the safe integer range.`,inst:e,origin:r,inclusive:!0,continue:!t.abort});return}}s<i&&o.issues.push({origin:`number`,input:s,code:`too_small`,minimum:i,inclusive:!0,inst:e,continue:!t.abort}),s>a&&o.issues.push({origin:`number`,input:s,code:`too_big`,maximum:a,inclusive:!0,inst:e,continue:!t.abort})}}),dm=/*@__PURE__*/ U(`$ZodCheckMaxLength`,(e,t)=>{var n;im.init(e,t),(n=e._zod.def).when??(n.when=am),e._zod.check=n=>{let r=n.value,i=r.length;if((typeof r==`string`&&i>t.maximum?xu(r):i)<=t.maximum)return;let a=Su(r);n.issues.push({origin:a,code:`too_big`,maximum:t.maximum,inclusive:!0,input:r,inst:e,continue:!t.abort})}}),fm=/*@__PURE__*/ U(`$ZodCheckMinLength`,(e,t)=>{var n;im.init(e,t),(n=e._zod.def).when??(n.when=am),e._zod.check=n=>{let r=n.value,i=r.length;if((typeof r==`string`&&i>=t.minimum&&i<t.minimum*2?xu(r):i)>=t.minimum)return;let a=Su(r);n.issues.push({origin:a,code:`too_small`,minimum:t.minimum,inclusive:!0,input:r,inst:e,continue:!t.abort})}}),pm=/*@__PURE__*/ U(`$ZodCheckLengthEquals`,(e,t)=>{var n;im.init(e,t),(n=e._zod.def).when??(n.when=am),e._zod.check=n=>{let r=n.value,i=r.length,a=typeof r==`string`&&i>=t.length&&i<=t.length*2?xu(r):i;if(a===t.length)return;let o=Su(r),s=a>t.length;n.issues.push({origin:o,...s?{code:`too_big`,maximum:t.length}:{code:`too_small`,minimum:t.length},inclusive:!0,exact:!0,input:n.value,inst:e,continue:!t.abort})}}),mm=/*@__PURE__*/ U(`$ZodCheckStringFormat`,(e,t)=>{var n,r;im.init(e,t),t.pattern?(n=e._zod).check??(n.check=n=>{t.pattern.lastIndex=0,t.pattern.test(n.value)||n.issues.push({origin:`string`,code:`invalid_format`,format:t.format,input:n.value,...t.pattern?{pattern:t.pattern.toString()}:{},inst:e,continue:!t.abort})}):(r=e._zod).check??(r.check=()=>{})}),hm=/*@__PURE__*/ U(`$ZodCheckRegex`,(e,t)=>{mm.init(e,t),e._zod.check=n=>{t.pattern.lastIndex=0,t.pattern.test(n.value)||n.issues.push({origin:`string`,code:`invalid_format`,format:`regex`,input:n.value,pattern:t.pattern.toString(),inst:e,continue:!t.abort})}}),gm=/*@__PURE__*/ U(`$ZodCheckLowerCase`,(e,t)=>{t.pattern??=tm,mm.init(e,t)}),_m=/*@__PURE__*/ U(`$ZodCheckUpperCase`,(e,t)=>{t.pattern??=nm,mm.init(e,t)}),vm=/*@__PURE__*/ U(`$ZodCheckIncludes`,(e,t)=>{im.init(e,t);let n=ru(t.includes);t.pattern=new RegExp(typeof t.position==`number`?`^.{${t.position},}${n}`:n),e._zod.check=n=>{n.value.includes(t.includes,t.position)||n.issues.push({origin:`string`,code:`invalid_format`,format:`includes`,includes:t.includes,input:n.value,inst:e,continue:!t.abort})}}),ym=/*@__PURE__*/ U(`$ZodCheckStartsWith`,(e,t)=>{im.init(e,t);let n=RegExp(`^${ru(t.prefix)}.*`);t.pattern??=n,e._zod.check=n=>{n.value.startsWith(t.prefix)||n.issues.push({origin:`string`,code:`invalid_format`,format:`starts_with`,prefix:t.prefix,input:n.value,inst:e,continue:!t.abort})}}),bm=/*@__PURE__*/ U(`$ZodCheckEndsWith`,(e,t)=>{im.init(e,t);let n=RegExp(`.*${ru(t.suffix)}$`);t.pattern??=n,e._zod.check=n=>{n.value.endsWith(t.suffix)||n.issues.push({origin:`string`,code:`invalid_format`,format:`ends_with`,suffix:t.suffix,input:n.value,inst:e,continue:!t.abort})}}),xm=/*@__PURE__*/ U(`$ZodCheckOverwrite`,(e,t)=>{im.init(e,t),e._zod.check=e=>{e.value=t.tx(e.value)}})})),Cm,wm=o((()=>{Cm=class{constructor(e=[],t={}){this.content=[],this.indent=0,this.args=e,this.closed=t}indented(e){this.indent+=1;try{e(this)}finally{--this.indent}}write(e){if(typeof e==`function`){e(this,{execution:`sync`}),e(this,{execution:`async`});return}let t=e.split(`
`).filter(e=>e),n=Math.min(...t.map(e=>e.length-e.trimStart().length)),r=t.map(e=>e.slice(n)).map(e=>` `.repeat(this.indent*2)+e);for(let e of r)this.content.push(e)}compile(){let e=Function,t=this?.content??[``];return new e(...Object.keys(this.closed),`return function (${this.args.join(`, `)}) {
${t.join(`
`)}
};`)(...Object.values(this.closed))}}})),Tm,Em=o((()=>{Tm={major:4,minor:6,patch:7}}));async function eh(e,t){let n={async:!0};return tg(await e._zod.run({value:t,issues:[]},n),n)}function th(e){return{validate:t=>{let n={async:!1};try{let r=e._zod.run({value:t,issues:[]},n);if(!(r instanceof Promise))return tg(r,n)}catch{}return eh(e,t)},vendor:`zod`,version:1}}function nh(e){try{return typeof URL<`u`&&typeof URL.canParse==`function`?URL.canParse(e):(new URL(e),!0)}catch{return!1}}function rh(e,t){return!(`normalize`in t)&&!(`hostname`in t)&&!(`protocol`in t)?nh(e)||2:ih(e,t)}function ih(e,t){if(!t.normalize&&t.protocol?.source===Sp.source&&!/^https?:\/\//i.test(e))return 1;try{if(typeof URL<`u`){let t=URL;if(typeof t.parse==`function`)return t.parse(e)??2}return new URL(e)}catch{return 2}}function ah(e){return e.replace(og,``)}function oh(e,t){return t.lastIndex=0,t.test(e.hostname)}function sh(e,t){return t.lastIndex=0,t.test(e.protocol.endsWith(`:`)?e.protocol.slice(0,-1):e.protocol)}function ch(e){return bg.test(e)?nh(`http://[${e}]`):!1}function lh(e){let t=e.split(`/`);if(t.length!==2)return!1;let[n,r]=t;if(!r)return!1;let i=Number(r);return`${i}`!==r||i<0||i>128?!1:ch(n)}function uh(e){if(e===``)return!0;if(/\s/.test(e)||e.length%4!=0)return!1;try{return atob(e),!0}catch{return!1}}function dh(e){if(!Eg.test(e))return!1;let t=e.replace(/[-_]/g,e=>e===`-`?`+`:`/`);return uh(t.padEnd(Math.ceil(t.length/4)*4,`=`))}function fh(e,t=null){try{let n=e.split(`.`);if(n.length!==3)return!1;let[r]=n;if(!r)return!1;let i=JSON.parse(atob(r));return!(`typ`in i&&i?.typ!==`JWT`||!i.alg||t&&(!(`alg`in i)||i.alg!==t))}catch{return!1}}function ph(e,t){let n=vu(e._zod.def.checks);if(!n.length)return;let r=Math.min(...n.map(e=>e[0])),i=e._zod.parse;e._zod.parse=(n,a)=>{let o=t(n.value);if(o>r&&!a?.skipChecks&&a?.direction!==`backward`){for(let[t,r]of vu(e._zod.def.checks))if(o>t&&r._zod.def.when(n)){let t=n.issues.length;return r._zod.check(n),n.issues[t].continue=!1,yu(n.issues,t,e),n}}return i(n,a)}}function mh(e,t,n){e.issues.length&&t.issues.push(...gu(n,e.issues)),t.value[n]=e.value}function hh(e,t,n,r,i,a){let o=n in r,s=a===`optional`;if(o||!s||i!==`optional`){if(e.issues.length){if(i!==void 0&&s&&!o)return;t.issues.push(...gu(n,e.issues))}!o&&i===void 0?e.issues.length||t.issues.push({code:`invalid_type`,expected:`nonoptional`,input:void 0,path:[n]}):e.value===void 0?(o||i===`defaulted`&&!s)&&(t.value[n]=void 0):t.value[n]=e.value}}function gh(e){let t=Object.keys(e.shape),n=Object.getOwnPropertySymbols(e.shape),r=n.length?n:l_,i=r.length?[...t,...r]:t;for(let t of i)if(!e.shape?.[t]?._zod?.traits?.has(`$ZodType`))throw Error(`Invalid element at key "${String(t)}": expected a Zod schema`);let a=function(e){return Object.keys(e).filter(t=>e[t]._zod.optin!==void 0&&e[t]._zod.optout===`optional`)}(e.shape);return{...e,allKeys:i,symbolKeys:r,keySet:new Set(t),numKeys:t.length,optionalKeys:new Set(a)}}function _h(e,t,n,r,i,a,o){let s=[],c=i.keySet,l=i.catchall._zod,u=l.def.type,d=l.optin,f=l.optout,p=0;for(let i in t){if(o&&n.issues.length!==p){if(mu(n,p))break;p=n.issues.length}if(c.has(i))continue;if(i===`__proto__`){u===`never`&&s.push(i);continue}if(u===`never`){s.push(i);continue}let a=l.run({value:t[i],issues:[]},r);a instanceof Promise?e.push(a.then(e=>hh(e,n,i,t,d,f))):hh(a,n,i,t,d,f)}return s.length&&n.issues.push({code:`unrecognized_keys`,keys:s,input:t,inst:a,continue:!0}),e.length?Promise.all(e).then(()=>n):n}function vh(e,t,n,r){for(let n of e)if(n.issues.length===0)return t.value=n.value,t;let i=e.filter(e=>!mu(e));return i.length===1?(t.value=i[0].value,i[0]):(t.issues.push({code:`invalid_union`,input:t.value,inst:n,errors:e.map(e=>e.issues.map(e=>bu(e,r,_d())))}),t)}function yh(e,t){if(e===t||e instanceof Date&&t instanceof Date&&+e==+t)return{valid:!0,data:e};if(tu(e)&&tu(t)){let n=Object.keys(t),r=Object.keys(e).filter(e=>n.indexOf(e)!==-1),i={...e,...t};Object.prototype.hasOwnProperty.call(i,`__proto__`)&&delete i.__proto__;for(let n of r){if(n===`__proto__`)continue;let r=yh(e[n],t[n]);if(!r.valid)return{valid:!1,mergeErrorPath:[n,...r.mergeErrorPath]};i[n]=r.data}return{valid:!0,data:i}}if(Array.isArray(e)&&Array.isArray(t)){if(e.length!==t.length)return{valid:!1,mergeErrorPath:[]};let n=[];for(let r=0;r<e.length;r++){let i=yh(e[r],t[r]);if(!i.valid)return{valid:!1,mergeErrorPath:[r,...i.mergeErrorPath]};n.push(i.data)}return{valid:!0,data:n}}return{valid:!1,mergeErrorPath:[]}}function bh(e,t,n){let r=/* @__PURE__ */ new Map,i,a=/* @__PURE__ */ new Map,o=(e,t)=>{let n;if(e.code===`unrecognized_keys`&&!e.path?.length)i??=e,n=e.keys;else if(e.code===`invalid_key`&&e.origin===`record`&&e.path?.length===1){let t=String(e.path[0]);a.has(t)||a.set(t,e),n=[t]}else return!1;for(let e of n)r.has(e)||r.set(e,{}),r.get(e)[t]=!0;return!0};for(let n of t.issues)o(n,`l`)||e.issues.push(n);for(let t of n.issues)o(t,`r`)||e.issues.push(t);let s=[...r].filter(([,e])=>e.l&&e.r).map(([e])=>e);if(s.length){let t=i?s.filter(e=>i.keys.includes(e)):[];t.length&&e.issues.push({...i,keys:t});for(let n of s)!t.includes(n)&&a.has(n)&&e.issues.push(a.get(n))}let c=yh(t.value,n.value);if(!c.valid){if(mu(e))return e;throw Error(`Unmergable intersection. Error path: ${JSON.stringify(c.mergeErrorPath)}`)}return e.value=c.data,e}function xh(e,t){return e.value=t.issues.length?void 0:t.value,e}function Sh(e,t){return e.value===void 0&&(e.value=t.defaultValue),e}function Ch(e,t){return!e.issues.length&&e.value===void 0&&e.issues.push({code:`invalid_type`,expected:`nonoptional`,input:e.value,inst:t}),e}function wh(e,t,n,r){return t.issues.length?(e.value=n.catchValue({...t,value:e.value,error:{issues:t.issues.map(e=>bu(e,r,_d()))},input:e.value}),e):(e.value=t.value,t.memo&&(e.memo=!0),e)}function Th(e,t,n){return e.issues.some(e=>e.code!==`unrecognized_keys`)?(e.aborted=!0,e):t._zod.run({value:e.value,issues:e.issues},n)}function Eh(e){return e.memo||(e.value=Object.freeze(e.value)),e}function eg(e,t,n,r){if(!e){let e={code:`custom`,input:n,inst:r,path:[...r._zod.def.path??[]],continue:!r._zod.def.abort};r._zod.def.params&&(e.params=r._zod.def.params),t.issues.push(wu(e))}}var W,tg,ng,G,rg,ig,ag,og,sg,cg,lg,ug,dg,fg,pg,mg,hg,gg,_g,vg,yg,bg,xg,Sg,Cg,wg,Tg,Eg,e_,t_,n_,r_,i_,a_,o_,s_,c_,l_,u_,d_,f_,p_,m_,h_,g_,__,v_,y_,b_,x_,S_,C_,w_,T_,E_=o((()=>{Sm(),wd(),wm(),rm(),hd(),Em(),W=/*@__PURE__*/ U(`$ZodType`,(e,t)=>{var n;e??={},e._zod.def=t,e._zod.bag=e._zod.bag||{},e._zod.version=Tm;let r=e._zod.def.checks,i=e._zod.traits.has(`$ZodCheck`)?[e,...r??[]]:r?.length?[...r]:[];for(let t of i)for(let n of t._zod.onattach)n(e);if(i.length===0)(n=e._zod).deferred??(n.deferred=[]),e._zod.deferred?.push(()=>{e._zod.run=e._zod.parse});else{let t=(t,n,r)=>{if(t.memo)return t;let i=mu(t),a;for(let o of n){if(o._zod.def.when){if(hu(t)||!o._zod.def.when(t))continue}else if(i)continue;let n=t.issues.length,s=o._zod.check(t);if(s instanceof Promise&&r?.async===!1)throw new xd;if(a||s instanceof Promise)a=(a??Promise.resolve()).then(async()=>{await s,t.issues.length!==n&&(yu(t.issues,n,e),i||=mu(t,n))});else{if(t.issues.length===n)continue;yu(t.issues,n,e),i||=mu(t,n)}}return a?a.then(()=>t):t},n=(n,r,a)=>{if(mu(n))return n.aborted=!0,n;let o=t(r,i,a);if(o instanceof Promise){if(a.async===!1)throw new xd;return o.then(t=>e._zod.parse(t,a))}return e._zod.parse(o,a)};e._zod.run=(r,a)=>{if(a.skipChecks)return e._zod.parse(r,a);if(a.direction===`backward`){let t=e._zod.parse({value:r.value,issues:[]},{...a,skipChecks:!0});return t instanceof Promise?t.then(e=>n(e,r,a)):n(t,r,a)}let o=e._zod.parse(r,a);if(o instanceof Promise){if(a.async===!1)throw new xd;return o.then(e=>t(e,i,a))}return t(o,i,a)}}},{get"~standard"(){return ed(this,`~standard`,th(this))},set"~standard"(e){Eu(this,`~standard`,e)}}),tg=(e,t)=>e.issues.length?{issues:e.issues.map(e=>bu(e,t,_d()))}:{value:e.value},ng=/*@__PURE__*/ U(`$ZodString`,(e,t)=>{W.init(e,t),e._zod.pattern=t.pattern??Ep,e._zod.parse=(n,r)=>{if(t.coerce)try{n.value=String(n.value)}catch{}return typeof n.value==`string`||n.issues.push({expected:`string`,code:`invalid_type`,input:n.value,inst:e}),n}}),G=/*@__PURE__*/ U(`$ZodStringFormat`,(e,t)=>{mm.init(e,t),ng.init(e,t)}),rg=/*@__PURE__*/ U(`$ZodGUID`,(e,t)=>{t.pattern??=fp,G.init(e,t)}),ig=/*@__PURE__*/ U(`$ZodUUID`,(e,t)=>{if(t.version){let e={v1:1,v2:2,v3:3,v4:4,v5:5,v6:6,v7:7,v8:8}[t.version];if(e===void 0)throw Error(`Invalid UUID version: "${t.version}"`);t.pattern??=pp(e)}else t.pattern??=pp();G.init(e,t)}),ag=/*@__PURE__*/ U(`$ZodEmail`,(e,t)=>{t.pattern??=mp,G.init(e,t)}),og=/[\t\n\r]/g,sg=/*@__PURE__*/ U(`$ZodURL`,(e,t)=>{G.init(e,t),e._zod.check=n=>{try{let r=n.value.trim(),i=rh(r,t);if(i===1){n.issues.push({code:`invalid_format`,format:`url`,note:`Invalid URL format`,input:n.value,inst:e,continue:!t.abort});return}if(i===2){n.issues.push({code:`invalid_format`,format:`url`,input:n.value,inst:e,continue:!t.abort});return}if(i===!0){n.value=ah(r);return}t.hostname&&!oh(i,t.hostname)&&n.issues.push({code:`invalid_format`,format:`url`,note:`Invalid hostname`,pattern:t.hostname.source,input:n.value,inst:e,continue:!t.abort}),t.protocol&&!sh(i,t.protocol)&&n.issues.push({code:`invalid_format`,format:`url`,note:`Invalid protocol`,pattern:t.protocol.source,input:n.value,inst:e,continue:!t.abort}),n.value=t.normalize?i.href:ah(r)}catch{n.issues.push({code:`invalid_format`,format:`url`,input:n.value,inst:e,continue:!t.abort})}}}),cg=/*@__PURE__*/ U(`$ZodEmoji`,(e,t)=>{t.pattern??=new RegExp(hp,`u`),G.init(e,t)}),lg=/*@__PURE__*/ U(`$ZodNanoID`,(e,t)=>{if(t.length!==void 0&&(!Number.isInteger(t.length)||t.length<1))throw Error(`Invalid nanoid length: ${t.length}`);t.pattern??=t.length===void 0?up:function(e){return RegExp(`^[a-zA-Z0-9_-]{${e}}$`)}(t.length),G.init(e,t)}),ug=/*@__PURE__*/ U(`$ZodCUID`,(e,t)=>{t.pattern??=ap,G.init(e,t)}),dg=/*@__PURE__*/ U(`$ZodCUID2`,(e,t)=>{t.pattern??=op,G.init(e,t)}),fg=/*@__PURE__*/ U(`$ZodULID`,(e,t)=>{t.pattern??=sp,G.init(e,t)}),pg=/*@__PURE__*/ U(`$ZodXID`,(e,t)=>{t.pattern??=cp,G.init(e,t)}),mg=/*@__PURE__*/ U(`$ZodKSUID`,(e,t)=>{t.pattern??=lp,G.init(e,t)}),hg=/*@__PURE__*/ U(`$ZodISODateTime`,(e,t)=>{t.pattern??=ip(t),G.init(e,t)}),gg=/*@__PURE__*/ U(`$ZodISODate`,(e,t)=>{t.pattern??=Tp,G.init(e,t)}),_g=/*@__PURE__*/ U(`$ZodISOTime`,(e,t)=>{t.pattern??=function(e){return RegExp(`^${rp(e)}$`)}(t),G.init(e,t)}),vg=/*@__PURE__*/ U(`$ZodISODuration`,(e,t)=>{t.pattern??=dp,G.init(e,t)}),yg=/*@__PURE__*/ U(`$ZodIPv4`,(e,t)=>{t.pattern??=gp,G.init(e,t)}),bg=/^[0-9a-fA-F:.]+$/,xg=/*@__PURE__*/ U(`$ZodIPv6`,(e,t)=>{t.pattern??=_p,G.init(e,t),e._zod.check=n=>{ch(n.value)||n.issues.push({code:`invalid_format`,format:`ipv6`,input:n.value,inst:e,continue:!t.abort})}}),Sg=/*@__PURE__*/ U(`$ZodCIDRv4`,(e,t)=>{t.pattern??=vp,G.init(e,t)}),Cg=/*@__PURE__*/ U(`$ZodCIDRv6`,(e,t)=>{t.pattern??=yp,G.init(e,t),e._zod.check=n=>{lh(n.value)||n.issues.push({code:`invalid_format`,format:`cidrv6`,input:n.value,inst:e,continue:!t.abort})}}),wg=/^[0-9a-zA-Z+/]*={0,2}$/,Tg=/*@__PURE__*/ U(`$ZodBase64`,(e,t)=>{t.pattern??=wg,G.init(e,t),e._zod.check=n=>{uh(n.value)||n.issues.push({code:`invalid_format`,format:`base64`,input:n.value,inst:e,continue:!t.abort})}}),Eg=/^[A-Za-z0-9_-]*$/,e_=/*@__PURE__*/ U(`$ZodBase64URL`,(e,t)=>{t.pattern??=Eg,G.init(e,t),e._zod.check=n=>{dh(n.value)||n.issues.push({code:`invalid_format`,format:`base64url`,input:n.value,inst:e,continue:!t.abort})}}),t_=/*@__PURE__*/ U(`$ZodE164`,(e,t)=>{t.pattern??=Cp,G.init(e,t)}),n_=/*@__PURE__*/ U(`$ZodJWT`,(e,t)=>{G.init(e,t),e._zod.check=n=>{fh(n.value,t.alg)||n.issues.push({code:`invalid_format`,format:`jwt`,input:n.value,inst:e,continue:!t.abort})}}),r_=/*@__PURE__*/ U(`$ZodNumber`,(e,t)=>{W.init(e,t),e._zod.pattern=em,e._zod.parse=(n,r)=>{if(t.coerce)try{n.value=Number(n.value)}catch{}let i=n.value;if(typeof i==`number`&&!Number.isNaN(i)&&Number.isFinite(i))return n;let a=typeof i==`number`?Number.isNaN(i)?`NaN`:Number.isFinite(i)?void 0:String(i):void 0;return n.issues.push({expected:`number`,code:`invalid_type`,input:i,inst:e,...a?{received:a}:{}}),n}}),i_=/*@__PURE__*/ U(`$ZodNumberFormat`,(e,t)=>{um.init(e,t),r_.init(e,t)}),a_=/*@__PURE__*/ U(`$ZodUnknown`,(e,t)=>{W.init(e,t),e._zod.parse=e=>e}),o_=/*@__PURE__*/ U(`$ZodNever`,(e,t)=>{W.init(e,t),e._zod.parse=(t,n)=>(t.issues.push({expected:`never`,code:`invalid_type`,input:t.value,inst:e}),t)}),s_=e=>Array.isArray(e)?e.length:-1,c_=/*@__PURE__*/ U(`$ZodArray`,(e,t)=>{W.init(e,t);let n=Cd.memoizer;n?.attach(e),e._zod.parse=(r,i)=>{let a=r.value;if(!Array.isArray(a))return r.issues.push({expected:`array`,code:`invalid_type`,input:a,inst:e}),r;r.value=n?n.alloc(e,r,Array(a.length),i):Array(a.length);let o=[],s=i?.abortEarly;for(let e=0;e<a.length;e++){let n=a[e],c=t.element._zod.run({value:n,issues:[]},i);if(c instanceof Promise)o.push(c.then(t=>mh(t,r,e)));else if(mh(c,r,e),s&&c.issues.length!==0&&mu(c))break}return o.length?Promise.all(o).then(()=>r):r},ph(e,s_)}),l_=[],u_=/*@__PURE__*/ U(`$ZodObject`,(e,t)=>{W.init(e,t);let n=Object.getOwnPropertyDescriptor(t,`shape`),r=n?.get?n.get.raw:t.shape??{};if(r){let e=()=>{let n={...r};return Object.defineProperty(t,"shape",{value:n}),e.raw=n,n};e.raw=r,Object.defineProperty(t,"shape",{get:e})}let i=gl(()=>gh(t));H(e,`propValues`,e=>{let t=e.def.shape,n={};for(let e in t){let r=t[e]._zod;if(r.values){Object.prototype.hasOwnProperty.call(n,e)||vl(n,e,/* @__PURE__ */ new Set);for(let t of r.values)n[e].add(t);r.optin!==void 0&&n[e].add(void 0)}}return n});let a=eu,o=t.catchall,s,c=Cd.memoizer;c?.attach(e),e._zod.parse=(t,n)=>{s??=i.value;let r=t.value;if(!a(r))return t.issues.push({expected:`object`,code:`invalid_type`,input:r,inst:e}),t;t.value=c?c.alloc(e,t,{},n):{};let l=[],u=s.shape,d=n?.abortEarly,f=t.issues.length;for(let e of s.allKeys){if(d&&t.issues.length!==f){if(mu(t,f))break;f=t.issues.length}if(e===`__proto__`)continue;let i=u[e],a=i._zod.optin,o=i._zod.optout,s=i._zod.run({value:r[e],issues:[]},n);s instanceof Promise?l.push(s.then(n=>hh(n,t,e,r,a,o))):hh(s,t,e,r,a,o)}return o?_h(l,r,t,n,i.value,e,d===!0):l.length?Promise.all(l).then(()=>t):t}}),d_=/*@__PURE__*/ U(`$ZodObjectJIT`,(e,t)=>{u_.init(e,t);let n=e._zod.parse,r=gl(()=>gh(t)),i=Cd.memoizer,a=t=>{let n=r.value,a=n.symbolKeys,o=new Cm([`payload`,`ctx`],{shape:t,inst:e,memo:i,syms:a}),s=e=>`shape[${e}]._zod.run({ value: input[${e}], issues: [] }, ctx)`,c=(e,t)=>`
          let ${e}_ab = false;
          for (let i = 0; i < ${e}.issues.length; i++) {
            const iss = ${e}.issues[i];
            iss.path = iss.path ? [${t}, ...iss.path] : [${t}];
            payload.issues.push(iss);
            if (iss.continue !== true) ${e}_ab = true;
          }
          if (${e}_ab && ctx && ctx.abortEarly) {
            payload.value = newResult;
            return payload;
          }`;o.write(`const input = payload.value;`);let l=Object.create(null),u=0;for(let e of n.allKeys)l[e]=`key_${u++}`;o.write(i?`const newResult = memo.alloc(inst, payload, {}, ctx);`:`const newResult = {};`);for(let e of n.allKeys){if(e===`__proto__`)continue;let n=l[e],r=typeof e==`symbol`?`syms[${a.indexOf(e)}]`:El(e),i=`${r} in input`,u=t[e],d=u?._zod?.optin,f=d!==void 0,p=u?._zod?.optout===`optional`;if(o.write(`const ${n} = ${s(r)};`),f&&p){let e=d===`optional`?`${n}_present`:`${n}.value !== undefined || ${n}_present`;o.write(`
        const ${n}_present = ${i};
        if (!${n}.issues.length || ${n}_present) {
          if (${n}.issues.length) {${c(n,r)}
          }

          if (${e}) {
            newResult[${r}] = ${n}.value;
          }
        }

      `)}else f?(o.write(`
        if (${n}.issues.length) {${c(n,r)}
        }
      `),d===`defaulted`?o.write(`newResult[${r}] = ${n}.value;`):o.write(`
        if (${n}.value !== undefined || ${i}) {
          newResult[${r}] = ${n}.value;
        }
      `)):o.write(`
        const ${n}_present = ${i};
        if (${n}.issues.length) {${c(n,r)}
        }
        if (!${n}_present && !${n}.issues.length) {
          payload.issues.push({
            code: "invalid_type",
            expected: "nonoptional",
            input: undefined,
            path: [${r}]
          });
          if (ctx && ctx.abortEarly) {
            payload.value = newResult;
            return payload;
          }
        }

        if (${n}_present) {
          newResult[${r}] = ${n}.value;
        }

      `)}return o.write(`payload.value = newResult;`),o.write(`return payload;`),o.compile()},o,s=eu,c=!Cd.jitless,l=c&&od.value,u=t.catchall,d;e._zod.parse=(i,f)=>{d??=r.value;let p=i.value;return s(p)?c&&l&&f?.async===!1&&f.jitless!==!0?(o||=a(t.shape),i=o(i,f),u?_h([],p,i,f,d,e,f?.abortEarly===!0):i):n(i,f):(i.issues.push({expected:`object`,code:`invalid_type`,input:p,inst:e}),i)}}),f_=/*@__PURE__*/ U(`$ZodUnion`,(e,t)=>{W.init(e,t),H(e,`optin`,e=>e.def.options.some(e=>e._zod.optin===`defaulted`)?`defaulted`:e.def.options.some(e=>e._zod.optin!==void 0)?`optional`:void 0),H(e,`optout`,e=>e.def.options.some(e=>e._zod.optout===`optional`)?`optional`:void 0),H(e,`values`,e=>{if(e.def.options.every(e=>e._zod.values))return new Set(e.def.options.flatMap(e=>Array.from(e._zod.values)))}),H(e,`pattern`,e=>{if(e.def.options.every(e=>e._zod.pattern)){let t=e.def.options.map(e=>e._zod.pattern);return RegExp(`^(${t.map(e=>_l(e.source)).join(`|`)})$`)}});let n=t.options.length===1?t.options[0]._zod.run:null;e._zod.parse=(r,i)=>{if(n)return n(r,i);let a=!1,o=[];for(let e of t.options){let t=e._zod.run({value:r.value,issues:[]},i);if(t instanceof Promise)o.push(t),a=!0;else{if(t.issues.length===0)return t;o.push(t)}}return a?Promise.all(o).then(t=>vh(t,r,e,i)):vh(o,r,e,i)}}),p_=/*@__PURE__*/ U(`$ZodIntersection`,(e,t)=>{W.init(e,t),e._zod.parse=(e,n)=>{let r=e.value,i=t.left._zod.run({value:r,issues:[]},n),a=t.right._zod.run({value:r,issues:[]},n);return i instanceof Promise||a instanceof Promise?Promise.all([i,a]).then(([t,n])=>bh(e,t,n)):bh(e,i,a)}}),m_=/*@__PURE__*/ U(`$ZodEnum`,(e,t)=>{W.init(e,t);let n=pl(t.entries),r=new Set(n);e._zod.values=r,H(e,`pattern`,e=>{let t=pl(e.def.entries).filter(e=>sd.has(typeof e));return RegExp(t.length?`^(${t.map(e=>ru(e.toString())).join(`|`)})$`:`^[^\\s\\S]$`)}),e._zod.parse=(t,i)=>{let a=t.value;return r.has(a)||t.issues.push({code:`invalid_value`,values:n,input:a,inst:e}),t}}),h_=/*@__PURE__*/ U(`$ZodTransform`,(e,t)=>{W.init(e,t),e._zod.optin=`optional`,Cd.memoizer?.guard(e),e._zod.parse=(n,r)=>{if(r.direction===`backward`)throw new Sd(e.constructor.name);let i=t.transform(n.value,n);if(r.async)return(i instanceof Promise?i:Promise.resolve(i)).then(e=>(n.value=e,n));if(i instanceof Promise)throw new xd;return n.value=i,n}}),g_=/*@__PURE__*/ U(`$ZodOptional`,(e,t)=>{W.init(e,t),H(e,`optin`,e=>e.def.innerType._zod.optin===`defaulted`?`defaulted`:`optional`),e._zod.optout=`optional`,H(e,`values`,e=>{let t=e.def.innerType._zod.values;return t?/* @__PURE__ */ new Set([...t,void 0]):void 0}),H(e,`pattern`,e=>{let t=e.def.innerType._zod.pattern;return t?RegExp(`^(${_l(t.source)})?$`):void 0}),e._zod.parse=(e,n)=>{if(e.value===void 0){if(t.innerType._zod.optin!==`defaulted`)return e;let r=t.innerType._zod.run({value:e.value,issues:[]},n);return r instanceof Promise?r.then(t=>xh(e,t)):xh(e,r)}return t.innerType._zod.run(e,n)}}),__=/*@__PURE__*/ U(`$ZodExactOptional`,(e,t)=>{g_.init(e,t),H(e,`values`,e=>e.def.innerType._zod.values),H(e,`pattern`,e=>e.def.innerType._zod.pattern),e._zod.parse=(e,n)=>t.innerType._zod.run(e,n)}),v_=/*@__PURE__*/ U(`$ZodNullable`,(e,t)=>{W.init(e,t),H(e,`optin`,e=>e.def.innerType._zod.optin),H(e,`optout`,e=>e.def.innerType._zod.optout),H(e,`pattern`,e=>{let t=e.def.innerType._zod.pattern;return t?RegExp(`^(${_l(t.source)}|null)$`):void 0}),H(e,`values`,e=>e.def.innerType._zod.values?/* @__PURE__ */ new Set([...e.def.innerType._zod.values,null]):void 0),e._zod.parse=(e,n)=>e.value===null?e:t.innerType._zod.run(e,n)}),y_=/*@__PURE__*/ U(`$ZodDefault`,(e,t)=>{W.init(e,t),e._zod.optin=`defaulted`,H(e,`values`,e=>e.def.innerType._zod.values),e._zod.parse=(e,n)=>{if(n.direction===`backward`)return t.innerType._zod.run(e,n);if(e.value===void 0)return e.value=t.defaultValue,e;let r=t.innerType._zod.run(e,n);return r instanceof Promise?r.then(e=>Sh(e,t)):Sh(r,t)}}),b_=/*@__PURE__*/ U(`$ZodPrefault`,(e,t)=>{W.init(e,t),e._zod.optin=`defaulted`,H(e,`values`,e=>e.def.innerType._zod.values),e._zod.parse=(e,n)=>(n.direction===`backward`||e.value===void 0&&(e.value=t.defaultValue),t.innerType._zod.run(e,n))}),x_=/*@__PURE__*/ U(`$ZodNonOptional`,(e,t)=>{W.init(e,t),H(e,`values`,e=>{let t=e.def.innerType._zod.values;return t?new Set([...t].filter(e=>e!==void 0)):void 0}),e._zod.parse=(n,r)=>{let i=t.innerType._zod.run(n,r);return i instanceof Promise?i.then(t=>Ch(t,e)):Ch(i,e)}}),S_=/*@__PURE__*/ U(`$ZodCatch`,(e,t)=>{W.init(e,t),H(e,`optin`,e=>e.def.innerType._zod.optin===`defaulted`?`defaulted`:`optional`),H(e,`optout`,e=>e.def.innerType._zod.optout),H(e,`values`,e=>e.def.innerType._zod.values),e._zod.parse=(e,n)=>{if(n.direction===`backward`)return t.innerType._zod.run(e,n);let r=t.innerType._zod.run({value:e.value,issues:[]},n);return r instanceof Promise?r.then(r=>wh(e,r,t,n)):wh(e,r,t,n)}}),C_=/*@__PURE__*/ U(`$ZodPipe`,(e,t)=>{W.init(e,t),H(e,`values`,e=>e.def.in._zod.values),H(e,`optin`,e=>e.def.in._zod.optin),H(e,`optout`,e=>e.def.out._zod.optout),H(e,`propValues`,e=>e.def.in._zod.propValues),e._zod.parse=(e,n)=>{if(n.direction===`backward`){let r=t.out._zod.run(e,n);return r instanceof Promise?r.then(e=>Th(e,t.in,n)):Th(r,t.in,n)}let r=t.in._zod.run(e,n);return r instanceof Promise?r.then(e=>Th(e,t.out,n)):Th(r,t.out,n)}}),w_=/*@__PURE__*/ U(`$ZodReadonly`,(e,t)=>{W.init(e,t),H(e,`propValues`,e=>e.def.innerType._zod.propValues),H(e,`values`,e=>e.def.innerType._zod.values),H(e,`optin`,e=>e.def.innerType?._zod?.optin),H(e,`optout`,e=>e.def.innerType?._zod?.optout),e._zod.parse=(e,n)=>{if(n.direction===`backward`)return t.innerType._zod.run(e,n);let r=t.innerType._zod.run(e,n);return r instanceof Promise?r.then(Eh):Eh(r)}}),T_=/*@__PURE__*/ U(`$ZodCustom`,(e,t)=>{im.init(e,t),W.init(e,t),e._zod.parse=(e,t)=>e,e._zod.check=n=>{let r=n.value,i=t.fn(r);if(i instanceof Promise)return i.then(t=>eg(t,n,r,e));eg(i,n,r,e)}})}));function e1(e){return typeof e==`object`&&!!e}function t1(e){return e.map(e=>e.path?{...e,path:e.path.slice()}:{...e})}function n1(e,t,n){let r=o1.get(e);if(r!==void 0)return r?l1:s1;if(t.has(e))return l1;t.add(e);let i=s1,a=e=>{if(i!==l1&&e?._zod){let r=n1(e,t,n);r>i&&(i=r)}},o=(e,r)=>{let i=s1;for(let a of Reflect.ownKeys(e)){let o=Object.getOwnPropertyDescriptor(e,a);if(r&&!o.enumerable)continue;let s=o.get?c1:o.value?._zod?n1(o.value,t,n):s1;s>i&&(i=s)}return i},s=e=>{e>i&&(i=e)},c=e._zod.def;switch(c.type){case`object`:{let e=yl(c);s(e?o(e,!0):c1),a(c.catchall);break}case`array`:a(c.element);break;case`tuple`:for(let e of c.items)a(e);a(c.rest);break;case`record`:case`map`:a(c.keyType),a(c.valueType);break;case`set`:a(c.valueType);break;case`union`:for(let e of c.options)a(e);break;case`intersection`:a(c.left),a(c.right);break;case`optional`:case`nullable`:case`default`:case`prefault`:case`catch`:case`readonly`:case`nonoptional`:case`promise`:case`success`:a(c.innerType);break;case`pipe`:a(c.in),a(c.out);break;case`function`:a(c.input),a(c.output);break;case`lazy`:{let r=c._cachedInner??(n?e._zod.innerType:void 0);s(r?n1(r,t,!1):c1);break}case`template_literal`:case`string`:case`number`:case`int`:case`boolean`:case`bigint`:case`symbol`:case`undefined`:case`null`:case`void`:case`never`:case`any`:case`unknown`:case`date`:case`nan`:case`enum`:case`literal`:case`file`:case`transform`:case`custom`:break;default:for(let e in c){let t=Object.getOwnPropertyDescriptor(c,e);if(!t||t.get)continue;let n=t.value;if(n&&typeof n==`object`){if(n._zod)a(n);else if(Array.isArray(n))for(let e of n)a(e)}}}return t.delete(e),function(e,t){return t!==c1&&o1.set(e,t===l1),t}(e,i)}var r1,i1,a1,o1,s1,c1,l1,u1,d1,f1,p1=o((()=>{hd(),r1=class extends Error{constructor(){super(`Cannot parse a reference cycle that closes through a transform`),this.name=`ZodCyclicError`}},i1=`~memo`,a1=[],o1=/*@__PURE__*/ new WeakMap,s1=0,c1=1,l1=2,d1=[],f1={alloc(e,t,n){let r=u1;if(!r)return n;u1=void 0;let i={value:n,issues:null};return r.set(t.value,i),d1.push(i),n},guard(e){var t;(t=e._zod).deferred??(t.deferred=[]),e._zod.deferred.push(()=>{let t=e._zod.parse,n=(e,n)=>{if(n.direction!==`backward`&&function(e,t){let n=e[i1]?.backEdges;return n!==void 0&&e1(t)&&n.has(t)}(n,e.value))throw new r1;return t(e,n)};e._zod.parse=n,e._zod.run===t&&(e._zod.run=n)})},attach(e){var t;let n,r=!1,i,a;(t=e._zod).deferred??(t.deferred=[]),e._zod.deferred.push(()=>{let t=e._zod.parse,o=(s,c)=>{if(n===void 0){let i=n1(e,/* @__PURE__ */ new Set,!1);if(i===s1)return e._zod.parse=t,e._zod.run===o&&(e._zod.run=t),t(s,c);i===l1||r?n=!0:r=!0}let l=s.value;if(!e1(l))return t(s,c);let u=c[i1],d;u||(u={buckets:/* @__PURE__ */ new WeakMap,backEdges:void 0},c[i1]=u),i===c?d=a:(d=function(e,t){let n=e.buckets.get(t);return n||(n=/* @__PURE__ */ new WeakMap,e.buckets.set(t,n)),n}(u,e),i=c,a=d);let f=d.get(l);if(f)return s.value=f.value,f.issues?f.issues.length&&s.issues.push(...t1(f.issues)):(s.memo=!0,u.backEdges??(u.backEdges=/* @__PURE__ */ new WeakSet),u.backEdges.add(f.value)),s;u1=d;let p=d1.length,m=t(s,c);u1=void 0;let h=d1.length>p?d1.pop():void 0;return m instanceof Promise?m.then(e=>(h&&(h.issues=e.issues.length?t1(e.issues):a1),e)):(h&&(h.issues=m.issues.length?t1(m.issues):a1),m)};e._zod.parse=o,e._zod.run===t&&(e._zod.run=o)})}}})),m1,h1=o((()=>{hd(),m1=()=>{let e={string:{unit:`characters`,verb:`to have`},file:{unit:`bytes`,verb:`to have`},array:{unit:`items`,verb:`to have`},set:{unit:`items`,verb:`to have`},map:{unit:`entries`,verb:`to have`}};function t(t){return e[t]??null}let n={regex:`input`,email:`email address`,url:`URL`,emoji:`emoji`,uuid:`UUID`,uuidv4:`UUIDv4`,uuidv6:`UUIDv6`,nanoid:`nanoid`,guid:`GUID`,cuid:`cuid`,cuid2:`cuid2`,ulid:`ULID`,xid:`XID`,ksuid:`KSUID`,datetime:`ISO datetime`,date:`ISO date`,time:`ISO time`,duration:`ISO duration`,ipv4:`IPv4 address`,ipv6:`IPv6 address`,mac:`MAC address`,cidrv4:`IPv4 range`,cidrv6:`IPv6 range`,base64:`base64-encoded string`,base64url:`base64url-encoded string`,json_string:`JSON string`,e164:`E.164 number`,currency_code:`currency code`,credit_card:`credit card number`,iban:`IBAN`,jwt:`JWT`,template_literal:`input`},r={nan:`NaN`};function i(e,t){return e===`number`&&typeof t==`number`&&!Number.isFinite(t)?String(t):r[e]??e}return e=>{switch(e.code){case`invalid_type`:return`Invalid input: expected ${i(e.expected)}, received ${i(Cu(e.input),e.input)}`;case`invalid_value`:return e.values.length===1?`Invalid input: expected ${au(e.values[0])}`:`Invalid option: expected one of ${ml(e.values,`|`)}`;case`too_big`:{let n=e.exact?`exactly `:e.inclusive?`<=`:`<`,r=t(e.origin);return r?`Too big: expected ${e.origin??`value`} to have ${n}${e.maximum.toString()} ${r.unit??`elements`}`:`Too big: expected ${e.origin??`value`} to be ${n}${e.maximum.toString()}`}case`too_small`:{let n=e.exact?`exactly `:e.inclusive?`>=`:`>`,r=t(e.origin);return r?`Too small: expected ${e.origin} to have ${n}${e.minimum.toString()} ${r.unit}`:`Too small: expected ${e.origin} to be ${n}${e.minimum.toString()}`}case`invalid_format`:{let t=e;return t.format===`starts_with`?`Invalid string: must start with "${t.prefix}"`:t.format===`ends_with`?`Invalid string: must end with "${t.suffix}"`:t.format===`includes`?`Invalid string: must include "${t.includes}"`:t.format===`regex`?`Invalid string: must match pattern ${t.pattern}`:`Invalid ${n[t.format]??e.format}`}case`not_multiple_of`:return`Invalid number: must be a multiple of ${e.divisor}`;case`unrecognized_keys`:return`Unrecognized key${e.keys.length>1?`s`:``}: ${ml(e.keys,`, `)}`;case`invalid_key`:return`Invalid key in ${e.origin}`;case`invalid_union`:return e.options&&Array.isArray(e.options)&&e.options.length>0?`Invalid discriminator value. Expected ${e.options.map(e=>`'${e}'`).join(` | `)}`:e.inclusive===!1?`Invalid input: more than one option matched`:`Invalid input`;case`invalid_element`:return`Invalid value in ${e.origin}`;default:return`Invalid input`}}}})),g1,_1,v1,y1=o((()=>{_1=class{constructor(){this._map=/* @__PURE__ */ new WeakMap,this._idmap=/* @__PURE__ */ new Map}add(e,...t){let n=t[0];return this._map.set(e,n),n&&typeof n==`object`&&`id`in n&&this._idmap.set(n.id,e),this}clear(){return this._map=/* @__PURE__ */ new WeakMap,this._idmap=/* @__PURE__ */ new Map,this}remove(e){let t=this._map.get(e);return t&&typeof t==`object`&&`id`in t&&this._idmap.delete(t.id),this._map.delete(e),this}get(e){let t=e._zod.parent;if(t){let n={...this.get(t)??{}};delete n.id;let r={...n,...this._map.get(e)};return Object.keys(r).length?r:void 0}return this._map.get(e)}has(e){return this._map.has(e)}},(g1=globalThis).__zod_globalRegistry??(g1.__zod_globalRegistry=new _1),v1=globalThis.__zod_globalRegistry})),b1=o((()=>{}));function x1(e){return e.checks&&=[...e.checks],e}// @__NO_SIDE_EFFECTS__
function S1(e,t){return new sm({check:`less_than`,...V(t),value:e,inclusive:!1})}// @__NO_SIDE_EFFECTS__
function C1(e,t){return new sm({check:`less_than`,...V(t),value:e,inclusive:!0})}// @__NO_SIDE_EFFECTS__
function w1(e,t){return new cm({check:`greater_than`,...V(t),value:e,inclusive:!1})}// @__NO_SIDE_EFFECTS__
function T1(e,t){return new cm({check:`greater_than`,...V(t),value:e,inclusive:!0})}// @__NO_SIDE_EFFECTS__
function E1(e,t){return new lm({check:`multiple_of`,...V(t),value:e})}// @__NO_SIDE_EFFECTS__
function e0(e,t){return new dm({check:`max_length`,...V(t),maximum:e})}// @__NO_SIDE_EFFECTS__
function t0(e,t){return new fm({check:`min_length`,...V(t),minimum:e})}// @__NO_SIDE_EFFECTS__
function n0(e,t){return new pm({check:`length_equals`,...V(t),length:e})}// @__NO_SIDE_EFFECTS__
function r0(e){return new xm({check:`overwrite`,tx:e})}// @__NO_SIDE_EFFECTS__
function i0(e,t){let n=/* @__PURE__ */ function(e,t){let n=new im({check:`custom`,...V(t)});return n._zod.check=e,n}(t=>(t.addIssue=e=>{if(typeof e==`string`)t.issues.push(wu(e,t.value,n._zod.def));else{let r=e;r.fatal&&(r.continue=!1),r.code??=`custom`,`input`in r||(r.input=t.value),r.inst??=n,r.continue??=!n._zod.def.abort,t.issues.push(wu(r))}},e(t.value,t)),t);return n}var a0=o((()=>{Sm(),hd()}));function o0(e,...t){for(let n of t)for(let t of Reflect.ownKeys(n))Object.prototype.propertyIsEnumerable.call(n,t)&&vl(e,t,n[t]);return e}function s0(e){let t=e?.target??`draft-2020-12`;return t===`draft-4`&&(t=`draft-04`),t===`draft-7`&&(t=`draft-07`),{processors:e.processors??{},metadataRegistry:e?.metadata??v1,target:t,unrepresentable:e?.unrepresentable??`throw`,override:e?.override??(()=>{}),io:e?.io??`output`,counter:0,seen:/* @__PURE__ */ new Map,sharedDefsExtractedFor:void 0,sharedEmitDoneFor:void 0,cycles:e?.cycles??`ref`,reused:e?.reused??`inline`,intersections:[],deferred:[],external:e?.external??void 0}}function c0(e,t,n,r,i){let a=typeof t.unrepresentable==`function`?t.unrepresentable({zodSchema:e,path:r.path,message:i}):t.unrepresentable;if(a===`any`)return!1;if(a===void 0||a===`throw`)throw Error(i);return Object.assign(n,a),!0}function l0(e,t,n={path:[],schemaPath:[]}){var r;let i=e._zod.def,a=t.seen.get(e);if(a)return a.count++,n.schemaPath.includes(e)&&(a.cycle=n.path),a.schema;let o={schema:{},count:1,cycle:void 0,path:n.path};t.seen.set(e,o),t.sharedDefsExtractedFor=void 0,t.sharedEmitDoneFor=void 0;let s=e._zod.toJSONSchema?.();if(s)o.schema=s;else{let r={...n,schemaPath:[...n.schemaPath,e],path:n.path};if(e._zod.processJSONSchema)e._zod.processJSONSchema(t,o.schema,r);else{let n=o.schema,a=t.processors[i.type];if(!a)throw Error(`[toJSONSchema]: Non-representable type encountered: ${i.type}`);a(e,t,n,r)}let a=e._zod.parent;a&&(o.ref||=a,l0(a,t,r),t.seen.get(a).isParent=!0)}let c=t.metadataRegistry.get(e);return c&&o0(o.schema,c),t.io===`input`&&_0(e)&&(delete o.schema.examples,delete o.schema.default),t.io===`input`&&`_prefault`in o.schema&&((r=o.schema).default??(r.default=o.schema._prefault)),delete o.schema._prefault,t.seen.get(e).schema}function u0(e){return e.replace(/~/g,`~0`).replace(/\//g,`~1`)}function d0(e,t){let n=e.seen.get(t);if(!n)throw Error(`Unprocessed schema. This is a bug in Zod.`);if(e.external&&e.sharedDefsExtractedFor===e.external)return;let r=/* @__PURE__ */ new Map;for(let t of e.seen.entries()){let n=e.metadataRegistry.get(t[0])?.id;if(n){let e=r.get(n);if(e&&e!==t[0])throw Error(`Duplicate schema id "${n}" detected during JSON Schema conversion. Two different schemas cannot share the same id when converted together.`);r.set(n,t[0])}}let i=t=>{let r=e.target===`draft-2020-12`?`$defs`:`definitions`;if(e.external){let n=e.external.registry.get(t[0])?.id,i=e.external.uri??(e=>e);if(n)return{ref:i(n)};let a=t[1].defId??t[1].schema.id??`schema${e.counter++}`;return t[1].defId=a,{defId:a,ref:`${i(`__shared`)}#/${r}/${u0(a)}`}}let i=`#/${r}/`;if(t[1]===n&&!t[1].schema.id)return{ref:`#`};let a=t[1].schema.id??`__schema${e.counter++}`;return{defId:a,ref:i+u0(a)}},a=e=>{if(e[1].schema.$ref)return;let t=e[1],{ref:n,defId:r}=i(e);t.def={...t.schema},r&&(t.defId=r);let a=t.schema;for(let e in a)delete a[e];a.$ref=n};if(e.cycles===`throw`)for(let t of e.seen.entries()){let e=t[1];if(e.cycle)throw Error(`Cycle detected: #/${e.cycle?.join(`/`)}/<root>

Set the \`cycles\` parameter to \`"ref"\` to resolve cyclical schemas with defs.`)}for(let n of e.seen.entries()){let r=n[1];if(t===n[0])a(n);else{if(e.external){let r=e.external.registry.get(n[0])?.id;if(t!==n[0]&&r){a(n);continue}}(e.metadataRegistry.get(n[0])?.id||r.cycle||r.count>1&&e.reused===`ref`)&&a(n)}}e.external&&(e.sharedDefsExtractedFor=e.external)}function f0(e){let t=e.anyOf;if(!Array.isArray(t)||t.length===0||e.type!==void 0)return;let n=[];for(let e of t){if(!e||typeof e!=`object`)return;f0(e);let t=Object.keys(e);if(t.length!==1||t[0]!==`type`)return;let r=e.type;for(let e of Array.isArray(r)?r:[r]){if(typeof e!=`string`)return;n.includes(e)||n.push(e)}}delete e.anyOf,e.type=n.length===1?n[0]:n}function p0(e){let t=e.additionalProperties;return t===void 0||t===!1||typeof t!=`object`||!t?null:Object.keys(t).length?t:null}function m0(e){let t=[];for(let n of e){if(typeof n!=`object`||n.type!==`object`)return null;for(let e in n)if(!v0.has(e))return null;t.push(n)}let n={},r=/* @__PURE__ */ new Set;for(let e of t){for(let r in e.properties){if(Object.prototype.hasOwnProperty.call(n,r))continue;let e=[];for(let n of t){let t=n.properties?.[r]??p0(n);t!=null&&(e.some(e=>JSON.stringify(e)===JSON.stringify(t))||e.push(t))}vl(n,r,e.length===1?e[0]:m0(e)??{allOf:e})}for(let t of e.required??[])r.add(t)}let i={type:`object`,properties:n};if(r.size&&(i.required=[...r]),t.every(e=>e.additionalProperties===!1))i.additionalProperties=!1;else{let e=[];for(let n of t){let t=p0(n);t&&!e.some(e=>JSON.stringify(e)===JSON.stringify(t))&&e.push(t)}e.length===1?i.additionalProperties=e[0]:e.length>1&&(i.additionalProperties={allOf:e})}return i}function h0(e){let t=e.allOf;if(!Array.isArray(t)||t.length<2)return;for(let t of v0)if(t in e)return;let n=t.filter(e=>y0.some(t=>Array.isArray(e[t]))),r=null;if(!n.length)r=m0(t);else{let e=n[0],i=y0.find(t=>Array.isArray(e[t]));if(Object.keys(e).length!==1)return;let a=t.filter(t=>t!==e),o=e[i].map(e=>m0([...a,e]));if(o.some(e=>!e))return;r={[i]:o}}r&&(delete e.allOf,o0(e,r))}function g0(e,t){let n=e.seen.get(t);if(!n)throw Error(`Unprocessed schema. This is a bug in Zod.`);let r=t=>{let n=e.seen.get(t);if(n.ref===null)return;let i=n.def??n.schema,a={...i},o=n.ref;if(n.ref=null,o){r(o);let n=e.seen.get(o),s=n.schema;if(s.$ref&&(e.target===`draft-07`||e.target===`draft-04`||e.target===`openapi-3.0`)?(i.allOf=i.allOf??[],i.allOf.push(s)):o0(i,s),o0(i,a),t._zod.parent===o)for(let e in i)e!==`$ref`&&e!==`allOf`&&(e in a||delete i[e]);if(s.$ref&&n.def)for(let e in i)e!==`$ref`&&e!==`allOf`&&e in n.def&&JSON.stringify(i[e])===JSON.stringify(n.def[e])&&delete i[e]}let s=t._zod.parent;if(s&&s!==o){r(s);let t=e.seen.get(s);if(t?.schema.$ref&&(i.$ref=t.schema.$ref,t.def))for(let e in i)e!==`$ref`&&e!==`allOf`&&e in t.def&&JSON.stringify(i[e])===JSON.stringify(t.def[e])&&delete i[e]}e.override({zodSchema:t,jsonSchema:i,path:n.path??[]})};if(!e.external||e.sharedEmitDoneFor!==e.external){for(let t of[...e.seen.entries()].reverse())r(t[0]);if(e.target!==`openapi-3.0`)for(let t of e.seen.entries())f0(t[1].def??t[1].schema);for(let t of e.deferred)t();if(e.intersections.length){let t=/* @__PURE__ */ new Map;for(let n of e.seen.values())for(let e of[n.schema,n.def]){let n=e?.allOf;if(!Array.isArray(n))continue;let r=t.get(n);r?r.push(e):t.set(n,[e])}for(let n of e.intersections)for(let e of t.get(n)??[])h0(e)}}let i={};if(e.target===`draft-2020-12`?i.$schema=`https://json-schema.org/draft/2020-12/schema`:e.target===`draft-07`?i.$schema=`http://json-schema.org/draft-07/schema#`:e.target===`draft-04`?i.$schema=`http://json-schema.org/draft-04/schema#`:e.target,e.external?.uri){let n=e.external.registry.get(t)?.id;if(!n)throw Error("Schema is missing an `id` property");i.$id=e.external.uri(n)}o0(i,n.defId?n.schema:n.def??n.schema);let a=e.metadataRegistry.get(t)?.id;a!==void 0&&i.id===a&&delete i.id;let o=e.external?.defs??{};if(!e.external||e.sharedEmitDoneFor!==e.external)for(let t of e.seen.entries()){let e=t[1];e.def&&e.defId&&(e.def.id===e.defId&&delete e.def.id,vl(o,e.defId,e.def))}e.external&&(e.sharedEmitDoneFor=e.external),e.external||Object.keys(o).length>0&&(e.target===`draft-2020-12`?i.$defs=o:i.definitions=o);try{let n=JSON.parse(JSON.stringify(i));return Object.defineProperty(n,"~standard",{value:{...t[`~standard`],jsonSchema:{input:x0(t,`input`,e.processors),output:x0(t,`output`,e.processors)}},enumerable:!1,writable:!1}),n}catch{throw Error(`Error converting schema to JSON.`)}}function _0(e,t){let n=t??{seen:/* @__PURE__ */ new Set};if(n.seen.has(e))return!1;n.seen.add(e);let r=e._zod.def;if(r.type===`transform`)return!0;if(r.type===`array`)return _0(r.element,n);if(r.type===`set`)return _0(r.valueType,n);if(r.type===`lazy`)return _0(r.getter(),n);if(r.type===`promise`||r.type===`optional`||r.type===`nonoptional`||r.type===`nullable`||r.type===`readonly`||r.type==="default"||r.type===`prefault`||r.type===`catch`)return _0(r.innerType,n);if(r.type===`intersection`)return _0(r.left,n)||_0(r.right,n);if(r.type===`record`||r.type===`map`)return _0(r.keyType,n)||_0(r.valueType,n);if(r.type===`pipe`)return e._zod.traits.has(`$ZodCodec`)?!0:_0(r.in,n)||_0(r.out,n);if(r.type===`object`){for(let e in r.shape)if(_0(r.shape[e],n))return!0;return!1}if(r.type===`union`){for(let e of r.options)if(_0(e,n))return!0;return!1}if(r.type===`tuple`){for(let e of r.items)if(_0(e,n))return!0;return!!(r.rest&&_0(r.rest,n))}return!1}var v0,y0,b0,x0,S0=o((()=>{y1(),hd(),v0=/* @__PURE__ */ new Set([`type`,`properties`,`required`,`additionalProperties`]),y0=[`oneOf`,`anyOf`],b0=(e,t={})=>n=>{let r=s0({...n,processors:t});return l0(e,r),d0(r,e),g0(r,e)},x0=(e,t,n={})=>r=>{let{libraryOptions:i,target:a}=r??{},o=s0({...i??{},target:a,io:t,processors:n});return l0(e,o),d0(o,e),g0(o,e)}}));function C0(e){let t={},n=e._zod.def,r=e._zod.traits.has(`$ZodCheck`)?[e,...n.checks??[]]:n.checks??[];for(let e of r)lv[e._zod.def.check]?.(t,e._zod.def);let i=e._zod.bag;i.minimum!==void 0&&E0(t,`minimum`,i.minimum),i.exclusiveMinimum!==void 0&&E0(t,`exclusiveMinimum`,i.exclusiveMinimum),i.maximum!==void 0&&ev(t,`maximum`,i.maximum),i.exclusiveMaximum!==void 0&&ev(t,`exclusiveMaximum`,i.exclusiveMaximum),i.multipleOf!==void 0&&nv(t,i.multipleOf),i.format!==void 0&&(t.format??=i.format,i.format.includes(`int`)&&(t.isInt=!0)),i.mime&&iv(t,i.mime);for(let e of i.patterns??[])rv(t,e);return t}function w0(e){let t=e._zod.def;return t.type===`pipe`&&t.in._zod.traits.has(`$ZodTransform`)?w0(t.out):t.type===`catch`?w0(t.innerType):e._zod.optin}function T0(e,t,n,r,i){let a=!1,o=JSON.stringify(e,(e,t)=>typeof t==`bigint`?(a=!0,null):t);return a?(c0(t,n,r,i,`BigInt defaults cannot be represented in JSON Schema`),Ev):JSON.parse(o)}var E0,ev,tv,nv,rv,iv,av,ov,sv,cv,lv,uv,dv,fv,pv,mv,hv,gv,_v,vv,yv,bv,xv,Sv,Cv,wv,Tv,Ev,ey,ty,ny,ry,iy,ay,oy=o((()=>{rm(),E_(),S0(),hd(),E0=(e,t,n)=>{(e[t]===void 0||n>e[t])&&(e[t]=n)},ev=(e,t,n)=>{(e[t]===void 0||n<e[t])&&(e[t]=n)},tv=(e,t)=>{E0(e,`minimum`,t),ev(e,`maximum`,t)},nv=(e,t)=>{e.multipleOf??=[],e.multipleOf.includes(t)||e.multipleOf.push(t)},rv=(e,t)=>{e.patterns??=/* @__PURE__ */ new Set,e.patterns.add(t)},iv=(e,t)=>{e.mime=e.mime?e.mime.filter(e=>t.includes(e)):[...t]},av=(e,t)=>{e.format=t,t.includes(`int`)&&(e.isInt=!0)},ov=(e,t)=>E0(e,`minimum`,t.minimum),sv=(e,t)=>ev(e,`maximum`,t.maximum),cv=e=>(t,n)=>{av(t,n.format);let[r,i]=e[n.format];E0(t,`minimum`,r),ev(t,`maximum`,i)},lv={greater_than:(e,t)=>E0(e,t.inclusive?`minimum`:`exclusiveMinimum`,t.value),less_than:(e,t)=>ev(e,t.inclusive?`maximum`:`exclusiveMaximum`,t.value),multiple_of:(e,t)=>nv(e,t.value),number_format:cv(cd),bigint_format:cv(ld),min_length:ov,max_length:sv,length_equals:(e,t)=>tv(e,t.length),min_size:ov,max_size:sv,size_equals:(e,t)=>tv(e,t.size),string_format:(e,t)=>{av(e,t.format),t.pattern&&rv(e,t.pattern),(t.format===`base64`||t.format===`base64url`)&&(e.contentEncoding=t.format),(t.local||t.precision===-1)&&(e.laxFormat=!0)},mime_type:(e,t)=>iv(e,t.mime)},uv={guid:`uuid`,url:`uri`,datetime:`date-time`,json_string:`json-string`,regex:``},dv=/* @__PURE__ */ new Map([[wg,bp],[Eg,xp]]),fv=e=>dv.get(e)??e,pv=(e,t,n,r)=>{let i=n;i.type=`string`;let{minimum:a,maximum:o,format:s,patterns:c,contentEncoding:l,laxFormat:u}=C0(e);if(typeof a==`number`&&(i.minLength=a),typeof o==`number`&&(i.maxLength=o),s&&(i.format=uv[s]??s,i.format===``&&delete i.format,s===`time`||u)&&delete i.format,l&&(i.contentEncoding=l),c&&c.size>0){let e=[...c].map(fv);e.length===1?i.pattern=e[0].source:e.length>1&&(i.allOf=[...e.map(e=>({...t.target===`draft-07`||t.target===`draft-04`||t.target===`openapi-3.0`?{type:`string`}:{},pattern:e.source}))])}},mv=(e,t,n,r)=>{let i=n,{minimum:a,maximum:o,multipleOf:s,exclusiveMaximum:c,exclusiveMinimum:l,isInt:u}=C0(e);i.type=u?`integer`:`number`;let d=typeof l==`number`&&l>=(a??-1/0),f=typeof c==`number`&&c<=(o??1/0),p=t.target===`draft-04`||t.target===`openapi-3.0`;if(d?p?(i.minimum=l,i.exclusiveMinimum=!0):i.exclusiveMinimum=l:typeof a==`number`&&(i.minimum=a),f?p?(i.maximum=c,i.exclusiveMaximum=!0):i.exclusiveMaximum=c:typeof o==`number`&&(i.maximum=o),s){let n=/* @__PURE__ */ new Set;for(let a of s)Number.isFinite(a)&&a!==0?n.add(Math.abs(a)):c0(e,t,i,r,`A multipleOf divisor of ${a} cannot be represented in JSON Schema`);let[a,...o]=n;a!==void 0&&(i.multipleOf=a),o.length&&(i.allOf=[...i.allOf??[],...o.map(e=>({multipleOf:e}))])}},hv=(e,t,n,r)=>{n.not={}},gv=(e,t,n,r)=>{},_v=(e,t,n,r)=>{let i=pl(e._zod.def.entries);i.length===0?n.not={}:(i.every(e=>typeof e==`number`)&&(n.type=`number`),i.every(e=>typeof e==`string`)&&(n.type=`string`),n.enum=i)},vv=(e,t,n,r)=>{c0(e,t,n,r,`Custom types cannot be represented in JSON Schema`)},yv=(e,t,n,r)=>{c0(e,t,n,r,`Transforms cannot be represented in JSON Schema`)},bv=(e,t,n,r)=>{let i=n,a=e._zod.def,{minimum:o,maximum:s}=C0(e);typeof o==`number`&&(i.minItems=o),typeof s==`number`&&(i.maxItems=s),i.type=`array`,i.items=l0(a.element,t,{...r,path:[...r.path,`items`]})},xv=(e,t,n,r)=>{let i=n,a=e._zod.def,o=a.shape;if(Object.getOwnPropertySymbols(o).length&&c0(e,t,i,r,`Symbol keys cannot be represented in JSON Schema`))return;i.type=`object`,i.properties={};for(let e in o)vl(i.properties,e,l0(o[e],t,{...r,path:[...r.path,`properties`,e]}));let s=[];for(let e of Object.keys(o)){let n=a.shape[e];(t.io===`input`?w0(n)===void 0:n._zod.optout===void 0)&&s.push(e)}s.length>0&&(i.required=s),a.catchall?._zod.def.type===`never`?i.additionalProperties=!1:a.catchall?a.catchall&&(i.additionalProperties=l0(a.catchall,t,{...r,path:[...r.path,`additionalProperties`]})):t.io===`output`&&(i.additionalProperties=!1)},Sv=(e,t,n,r)=>{let i=e._zod.def,a=i.inclusive===!1,o=i.options.map((e,n)=>l0(e,t,{...r,path:[...r.path,a?`oneOf`:`anyOf`,n]}));a?n.oneOf=o:n.anyOf=o},Cv=(e,t,n,r)=>{let i=e._zod.def,a=l0(i.left,t,{...r,path:[...r.path,`allOf`,0]}),o=l0(i.right,t,{...r,path:[...r.path,`allOf`,1]}),s=e=>`allOf`in e&&Object.keys(e).length===1,c=[...s(a)?a.allOf:[a],...s(o)?o.allOf:[o]];n.allOf=c,t.intersections.push(c)},wv=(e,t,n,r)=>{let i=e._zod.def,a=l0(i.innerType,t,r),o=t.seen.get(e);t.target===`openapi-3.0`?(o.ref=i.innerType,n.nullable=!0):n.anyOf=[a,{type:`null`}]},Tv=(e,t,n,r)=>{let i=e._zod.def;l0(i.innerType,t,r);let a=t.seen.get(e);a.ref=i.innerType},Ev=Symbol(),ey=(e,t,n,r)=>{let i=e._zod.def;l0(i.innerType,t,r);let a=t.seen.get(e);a.ref=i.innerType;let o=T0(i.defaultValue,e,t,n,r);o!==Ev&&(n.default=o)},ty=(e,t,n,r)=>{let i=e._zod.def;l0(i.innerType,t,r);let a=t.seen.get(e);if(a.ref=i.innerType,t.io!==`input`)return;let o=T0(i.defaultValue,e,t,n,r);o!==Ev&&(n._prefault=o)},ny=(e,t,n,r)=>{let i=e._zod.def;l0(i.innerType,t,r);let a=t.seen.get(e),o;a.ref=i.innerType;try{o=i.catchValue(void 0)}catch{c0(e,t,n,r,`Dynamic catch values are not supported in JSON Schema`);return}n.default=o},ry=(e,t,n,r)=>{let i=e._zod.def,a=i.in._zod.traits.has(`$ZodTransform`),o=t.io===`input`?a?i.out:i.in:i.out;l0(o,t,r);let s=t.seen.get(e);s.ref=o},iy=(e,t,n,r)=>{let i=e._zod.def;l0(i.innerType,t,r);let a=t.seen.get(e);a.ref=i.innerType,n.readOnly=!0},ay=(e,t,n,r)=>{let i=e._zod.def;l0(i.innerType,t,r);let a=t.seen.get(e);a.ref=i.innerType}})),sy=o((()=>{wd(),np(),lf(),E_(),p1(),Sm(),Em(),hd(),rm(),h1(),y1(),wm(),b1(),a0(),S0(),oy()})),cy=o((()=>{sy()}));function ly(e,t,n){Object.defineProperty(e,t,{configurable:!0,enumerable:!1,get(){let e=n(this);return Object.defineProperty(this,t,{value:e,configurable:!0,writable:!0}),e},set(e){Object.defineProperty(this,t,{value:e,configurable:!0,writable:!0})}})}var uy,dy,fy,py=o((()=>{sy(),hd(),uy=/* @__PURE__ */ new WeakSet([Object.prototype,Error.prototype]),dy=(e,t)=>{cf.init(e,t),e.name=`ZodError`;let n=Object.getPrototypeOf(e);uy.has(n)||(uy.add(n),ly(n,`format`,e=>t=>nf(e,t)),ly(n,`flatten`,e=>t=>tf(e,t)),ly(n,`addIssue`,e=>t=>{e.issues.push(t),e.message=JSON.stringify(e.issues,hl,2)}),ly(n,`addIssues`,e=>t=>{e.issues.push(...t),e.message=JSON.stringify(e.issues,hl,2)}),Object.defineProperty(n,"isEmpty",{configurable:!0,enumerable:!1,get(){return this.issues.length===0}}))},fy=/*@__PURE__*/ U(`ZodError`,dy,void 0,{Parent:Error})})),my,hy,gy,_y,vy,yy,by,xy,Sy,Cy,wy,Ty,Ey=o((()=>{sy(),py(),my=/* @__PURE__ */ pf(fy),hy=/* @__PURE__ */ mf(fy),gy=/* @__PURE__ */ hf(fy),_y=/* @__PURE__ */ gf(fy),vy=/* @__PURE__ */ xf(fy),yy=/* @__PURE__ */ Sf(fy),by=/* @__PURE__ */ Cf(fy),xy=/* @__PURE__ */ wf(fy),Sy=/* @__PURE__ */ Tf(fy),Cy=/* @__PURE__ */ Ef(fy),wy=/* @__PURE__ */ ep(fy),Ty=/* @__PURE__ */ tp(fy)}));function e2(){Cd.memoizer||_d({memoizer:f1})}function t2(e){return/* @__PURE__ */ function(e,t){return new e(x1({type:`string`,...V(t)}))}(f2,e)}function n2(e){return/* @__PURE__ */ function(e,t){return new e({type:`number`,check:`number_format`,abort:!1,format:`safeint`,...V(t)})}(u4,e)}function r2(){return/* @__PURE__ */ function(e){return new e({type:`unknown`})}(d4)}function i2(e,t){return/* @__PURE__ */ function(e,t,n){return new e({type:`array`,element:t,...V(n)})}(p4,e,t)}function a2(e,t){let n={type:`object`,shape:e??{},...V(t)};return new m4(n)}function o2(e,t){return new h4({type:`union`,options:e,...V(t)})}function s2(e){return new y4({type:`optional`,innerType:e})}function c2(e){return new x4({type:`nullable`,innerType:e})}function l2(e,t){return new E4({type:`pipe`,in:e,out:t})}function u2(e,t={}){return/* @__PURE__ */ function(e,t,n){return new e({type:`custom`,check:`custom`,fn:t,...V(n)})}(t3,e,t)}var K,d2,f2,q,p2,m2,h2,g2,_2,v2,y2,b2,x2,S2,C2,w2,T2,E2,e4,t4,n4,r4,i4,a4,o4,s4,c4,l4,u4,d4,f4,p4,m4,h4,g4,_4,v4,y4,b4,x4,S4,C4,w4,T4,E4,e3,t3,n3=o((()=>{sy(),oy(),S0(),h1(),cy(),Ey(),K=/*@__PURE__*/ U(`ZodType`,(e,t)=>(Cd.localeError||_d({localeError:m1()}),W.init(e,t),e.def=t,e.type=t.type,e),{check(...e){let t=this.def;return this.clone(Tl(t,{checks:[...t.checks??[],...e.map(e=>typeof e==`function`?{_zod:{check:e,def:{check:`custom`},onattach:[]}}:e)]}),{parent:!0})},with(...e){return this.check(...e)},clone(e,t){return iu(this,e,t)},brand(){return this},register(e,t){return e.add(this,t),this},refine(e,t){return this.check(u2(e,t))},superRefine(e,t){return this.check(function(e,t){return/* @__PURE__ */ i0(e,t)}(e,t))},overwrite(e){return this.check(/* @__PURE__ */ r0(e))},optional(){return s2(this)},exactOptional(){return function(e){return new b4({type:`optional`,innerType:e})}(this)},nullable(){return c2(this)},nullish(){return s2(c2(this))},nonoptional(e){return function(e,t){return new w4({type:`nonoptional`,innerType:e,...V(t)})}(this,e)},array(){return i2(this)},or(e){return o2([this,e])},and(e){return function(e,t){return new g4({type:`intersection`,left:e,right:t})}(this,e)},transform(e){return l2(this,function(e){return new v4({type:`transform`,transform:e})}(e))},default(e){return function(e,t){return new S4({type:`default`,innerType:e,get defaultValue(){return typeof t==`function`?t():nu(t)}})}(this,e)},prefault(e){return function(e,t){return new C4({type:`prefault`,innerType:e,get defaultValue(){return typeof t==`function`?t():nu(t)}})}(this,e)},catch(e){return function(e,t){return new T4({type:`catch`,innerType:e,catchValue:typeof t==`function`?t:function(e){let t=()=>e;return t[md]=!0,t}(t)})}(this,e)},pipe(e){return l2(this,e)},readonly(){return function(e){return new e3({type:`readonly`,innerType:e})}(this)},describe(e){let t=this.clone();return v1.add(t,{description:e}),t},meta(...e){if(e.length===0)return v1.get(this);let t=this.clone();return v1.add(t,e[0]),t},isOptional(){return this.safeParse(void 0).success},isNullable(){return this.safeParse(null).success},apply(e,...t){return t.length===0?e(this):e(this,...t)},get"~standard"(){return ed(this,`~standard`,{...th(this),jsonSchema:{input:x0(this,`input`),output:x0(this,`output`)}})},set"~standard"(e){Eu(this,`~standard`,e)},parse:function e(t,n){return my(this,t,n,{callee:e})},parseAsync:async function e(t,n){return await hy(this,t,n,{callee:e})},safeParse(e,t){return gy(this,e,t)},async safeParseAsync(e,t){return _y(this,e,t)},get spa(){return this?.safeParseAsync},set spa(e){Eu(this,`spa`,e)},validate(e,t){return yf(this,e,t)},validateAsync(e,t){return bf(this,e,t)},encode:function e(t,n){return vy(this,t,n,{callee:e})},decode:function e(t,n){return yy(this,t,n,{callee:e})},encodeAsync:async function e(t,n){return await by(this,t,n,{callee:e})},decodeAsync:async function e(t,n){return await xy(this,t,n,{callee:e})},safeEncode(e,t){return Sy(this,e,t)},safeDecode(e,t){return Cy(this,e,t)},async safeEncodeAsync(e,t){return wy(this,e,t)},async safeDecodeAsync(e,t){return Ty(this,e,t)},toJSONSchema(e){return b0(this,{})(e)},get description(){return v1.get(this)?.description},get _def(){return this._zod.def}}),d2=/*@__PURE__*/ U(`_ZodString`,(e,t)=>{ng.init(e,t),K.init(e,t),e._zod.processJSONSchema=(t,n,r)=>pv(e,t,n,r)},/*@__PURE__*/ td({format:e=>C0(e).format??null,minLength:e=>C0(e).minimum??null,maxLength:e=>C0(e).maximum??null},{regex(...e){return this.check(/* @__PURE__ */ function(e,t){return new hm({check:`string_format`,format:`regex`,...V(t),pattern:e})}(...e))},includes(...e){return this.check(/* @__PURE__ */ function(e,t){return new vm({check:`string_format`,format:`includes`,...V(t),includes:e})}(...e))},startsWith(...e){return this.check(/* @__PURE__ */ function(e,t){return new ym({check:`string_format`,format:`starts_with`,...V(t),prefix:e})}(...e))},endsWith(...e){return this.check(/* @__PURE__ */ function(e,t){return new bm({check:`string_format`,format:`ends_with`,...V(t),suffix:e})}(...e))},min(...e){return this.check(/* @__PURE__ */ t0(...e))},max(...e){return this.check(/* @__PURE__ */ e0(...e))},length(...e){return this.check(/* @__PURE__ */ n0(...e))},nonempty(...e){return this.check(/* @__PURE__ */ t0(1,...e))},lowercase(e){return this.check(/* @__PURE__ */ function(e){return new gm({check:`string_format`,format:`lowercase`,...V(e)})}(e))},uppercase(e){return this.check(/* @__PURE__ */ function(e){return new _m({check:`string_format`,format:`uppercase`,...V(e)})}(e))},trim(){return this.check(/* @__PURE__ */ r0(e=>e.trim()))},normalize(...e){return this.check(/* @__PURE__ */ function(e){return/* @__PURE__ */ r0(t=>t.normalize(e))}(...e))},toLowerCase(){return this.check(/* @__PURE__ */ r0(e=>e.toLowerCase()))},toUpperCase(){return this.check(/* @__PURE__ */ r0(e=>e.toUpperCase()))},slugify(){return this.check(/* @__PURE__ */ r0(e=>e.toLowerCase().trim().replace(/[^\w\s-]/g,``).replace(/[\s_-]+/g,`-`).replace(/^-+|-+$/g,``)))}})),f2=/*@__PURE__*/ U(`ZodString`,(e,t)=>{ng.init(e,t),d2.init(e,t)},{email(e){return this.check(/* @__PURE__ */ function(e,t){return new e({type:`string`,format:`email`,check:`string_format`,abort:!1,...V(t)})}(_2,e))},url(e){return this.check(/* @__PURE__ */ function(e,t){return new e({type:`string`,format:`url`,check:`string_format`,abort:!1,...V(t)})}(b2,e))},jwt(e){return this.check(/* @__PURE__ */ function(e,t){return new e({type:`string`,format:`jwt`,check:`string_format`,abort:!1,...V(t)})}(c4,e))},emoji(e){return this.check(/* @__PURE__ */ function(e,t){return new e({type:`string`,format:`emoji`,check:`string_format`,abort:!1,...V(t)})}(x2,e))},guid(e){return this.check(/* @__PURE__ */ function(e,t){return new e({type:`string`,format:`guid`,check:`string_format`,abort:!1,...V(t)})}(v2,e))},uuid(e){return this.check(/* @__PURE__ */ function(e,t){return new e({type:`string`,format:`uuid`,check:`string_format`,abort:!1,...V(t)})}(y2,e))},uuidv4(e){return this.check(/* @__PURE__ */ function(e,t){return new e({type:`string`,format:`uuid`,check:`string_format`,abort:!1,version:`v4`,...V(t)})}(y2,e))},uuidv6(e){return this.check(/* @__PURE__ */ function(e,t){return new e({type:`string`,format:`uuid`,check:`string_format`,abort:!1,version:`v6`,...V(t)})}(y2,e))},uuidv7(e){return this.check(/* @__PURE__ */ function(e,t){return new e({type:`string`,format:`uuid`,check:`string_format`,abort:!1,version:`v7`,...V(t)})}(y2,e))},nanoid(e){return this.check(/* @__PURE__ */ function(e,t){return new e({type:`string`,format:`nanoid`,check:`string_format`,abort:!1,...V(t)})}(S2,e))},cuid(e){return this.check(/* @__PURE__ */ function(e,t){return new e({type:`string`,format:`cuid`,check:`string_format`,abort:!1,...V(t)})}(C2,e))},cuid2(e){return this.check(/* @__PURE__ */ function(e,t){return new e({type:`string`,format:`cuid2`,check:`string_format`,abort:!1,...V(t)})}(w2,e))},ulid(e){return this.check(/* @__PURE__ */ function(e,t){return new e({type:`string`,format:`ulid`,check:`string_format`,abort:!1,...V(t)})}(T2,e))},base64(e){return this.check(/* @__PURE__ */ function(e,t){return new e({type:`string`,format:`base64`,check:`string_format`,abort:!1,...V(t)})}(a4,e))},base64url(e){return this.check(/* @__PURE__ */ function(e,t){return new e({type:`string`,format:`base64url`,check:`string_format`,abort:!1,...V(t)})}(o4,e))},xid(e){return this.check(/* @__PURE__ */ function(e,t){return new e({type:`string`,format:`xid`,check:`string_format`,abort:!1,...V(t)})}(E2,e))},ksuid(e){return this.check(/* @__PURE__ */ function(e,t){return new e({type:`string`,format:`ksuid`,check:`string_format`,abort:!1,...V(t)})}(e4,e))},ipv4(e){return this.check(/* @__PURE__ */ function(e,t){return new e({type:`string`,format:`ipv4`,check:`string_format`,abort:!1,...V(t)})}(t4,e))},ipv6(e){return this.check(/* @__PURE__ */ function(e,t){return new e({type:`string`,format:`ipv6`,check:`string_format`,abort:!1,...V(t)})}(n4,e))},cidrv4(e){return this.check(/* @__PURE__ */ function(e,t){return new e({type:`string`,format:`cidrv4`,check:`string_format`,abort:!1,...V(t)})}(r4,e))},cidrv6(e){return this.check(/* @__PURE__ */ function(e,t){return new e({type:`string`,format:`cidrv6`,check:`string_format`,abort:!1,...V(t)})}(i4,e))},e164(e){return this.check(/* @__PURE__ */ function(e,t){return new e({type:`string`,format:`e164`,check:`string_format`,abort:!1,...V(t)})}(s4,e))},datetime(e){return this.check(/* @__PURE__ */ function(e,t){return new e({type:`string`,format:`datetime`,check:`string_format`,offset:!1,local:!1,precision:null,...V(t)})}(p2,e))},date(e){return this.check(/* @__PURE__ */ function(e,t){return new e({type:`string`,format:`date`,check:`string_format`,...V(t)})}(m2,e))},time(e){return this.check(/* @__PURE__ */ function(e,t){return new e({type:`string`,format:`time`,check:`string_format`,precision:null,...V(t)})}(h2,e))},duration(e){return this.check(/* @__PURE__ */ function(e,t){return new e({type:`string`,format:`duration`,check:`string_format`,...V(t)})}(g2,e))}}),q=/*@__PURE__*/ U(`ZodStringFormat`,(e,t)=>{G.init(e,t),d2.init(e,t)}),p2=/*@__PURE__*/ U(`ZodISODateTime`,(e,t)=>{hg.init(e,t),q.init(e,t)}),m2=/*@__PURE__*/ U(`ZodISODate`,(e,t)=>{gg.init(e,t),q.init(e,t)}),h2=/*@__PURE__*/ U(`ZodISOTime`,(e,t)=>{_g.init(e,t),q.init(e,t)}),g2=/*@__PURE__*/ U(`ZodISODuration`,(e,t)=>{vg.init(e,t),q.init(e,t)}),_2=/*@__PURE__*/ U(`ZodEmail`,(e,t)=>{ag.init(e,t),q.init(e,t)}),v2=/*@__PURE__*/ U(`ZodGUID`,(e,t)=>{rg.init(e,t),q.init(e,t)}),y2=/*@__PURE__*/ U(`ZodUUID`,(e,t)=>{ig.init(e,t),q.init(e,t)}),b2=/*@__PURE__*/ U(`ZodURL`,(e,t)=>{sg.init(e,t),q.init(e,t)}),x2=/*@__PURE__*/ U(`ZodEmoji`,(e,t)=>{cg.init(e,t),q.init(e,t)}),S2=/*@__PURE__*/ U(`ZodNanoID`,(e,t)=>{lg.init(e,t),q.init(e,t)}),C2=/*@__PURE__*/ U(`ZodCUID`,(e,t)=>{ug.init(e,t),q.init(e,t)}),w2=/*@__PURE__*/ U(`ZodCUID2`,(e,t)=>{dg.init(e,t),q.init(e,t)}),T2=/*@__PURE__*/ U(`ZodULID`,(e,t)=>{fg.init(e,t),q.init(e,t)}),E2=/*@__PURE__*/ U(`ZodXID`,(e,t)=>{pg.init(e,t),q.init(e,t)}),e4=/*@__PURE__*/ U(`ZodKSUID`,(e,t)=>{mg.init(e,t),q.init(e,t)}),t4=/*@__PURE__*/ U(`ZodIPv4`,(e,t)=>{yg.init(e,t),q.init(e,t)}),n4=/*@__PURE__*/ U(`ZodIPv6`,(e,t)=>{xg.init(e,t),q.init(e,t)}),r4=/*@__PURE__*/ U(`ZodCIDRv4`,(e,t)=>{Sg.init(e,t),q.init(e,t)}),i4=/*@__PURE__*/ U(`ZodCIDRv6`,(e,t)=>{Cg.init(e,t),q.init(e,t)}),a4=/*@__PURE__*/ U(`ZodBase64`,(e,t)=>{Tg.init(e,t),q.init(e,t)}),o4=/*@__PURE__*/ U(`ZodBase64URL`,(e,t)=>{e_.init(e,t),q.init(e,t)}),s4=/*@__PURE__*/ U(`ZodE164`,(e,t)=>{t_.init(e,t),q.init(e,t)}),c4=/*@__PURE__*/ U(`ZodJWT`,(e,t)=>{n_.init(e,t),q.init(e,t)}),l4=/*@__PURE__*/ U(`ZodNumber`,(e,t)=>{r_.init(e,t),K.init(e,t),e._zod.processJSONSchema=(t,n,r)=>mv(e,t,n,r),e.isFinite=!0},/*@__PURE__*/ td({minValue:e=>{let{minimum:t,exclusiveMinimum:n}=C0(e);return Math.max(t??-1/0,n??-1/0)},maxValue:e=>{let{maximum:t,exclusiveMaximum:n}=C0(e);return Math.min(t??1/0,n??1/0)},isInt:e=>{let{isInt:t,multipleOf:n}=C0(e);return!!t||!!n?.some(Number.isSafeInteger)},format:e=>C0(e).format??null},{gt(e,t){return this.check(/* @__PURE__ */ w1(e,t))},gte(e,t){return this.check(/* @__PURE__ */ T1(e,t))},min(e,t){return this.check(/* @__PURE__ */ T1(e,t))},lt(e,t){return this.check(/* @__PURE__ */ S1(e,t))},lte(e,t){return this.check(/* @__PURE__ */ C1(e,t))},max(e,t){return this.check(/* @__PURE__ */ C1(e,t))},int(e){return this.check(n2(e))},safe(e){return this.check(n2(e))},positive(e){return this.check(/* @__PURE__ */ w1(0,e))},nonnegative(e){return this.check(/* @__PURE__ */ T1(0,e))},negative(e){return this.check(/* @__PURE__ */ S1(0,e))},nonpositive(e){return this.check(/* @__PURE__ */ C1(0,e))},multipleOf(e,t){return this.check(/* @__PURE__ */ E1(e,t))},step(e,t){return this.check(/* @__PURE__ */ E1(e,t))},finite(){return this}})),u4=/*@__PURE__*/ U(`ZodNumberFormat`,(e,t)=>{i_.init(e,t),l4.init(e,t)}),d4=/*@__PURE__*/ U(`ZodUnknown`,(e,t)=>{a_.init(e,t),K.init(e,t),e._zod.processJSONSchema=(t,n,r)=>gv(e,t,n,r)}),f4=/*@__PURE__*/ U(`ZodNever`,(e,t)=>{o_.init(e,t),K.init(e,t),e._zod.processJSONSchema=(t,n,r)=>hv(e,t,n,r)}),p4=/*@__PURE__*/ U(`ZodArray`,(e,t)=>{e2(),c_.init(e,t),K.init(e,t),e._zod.processJSONSchema=(t,n,r)=>bv(e,t,n,r),e.element=t.element},{min(e,t){return this.check(/* @__PURE__ */ t0(e,t))},nonempty(e){return this.check(/* @__PURE__ */ t0(1,e))},max(e,t){return this.check(/* @__PURE__ */ e0(e,t))},length(e,t){return this.check(/* @__PURE__ */ n0(e,t))},unwrap(){return this.element}}),m4=/*@__PURE__*/ U(`ZodObject`,(e,t)=>{e2(),d_.init(e,t),K.init(e,t),e._zod.processJSONSchema=(t,n,r)=>xv(e,t,n,r),rd(e,`shape`,e=>e._zod.def.shape,!1)},{keyof(){return function(e,t){let n=Array.isArray(e)?Object.fromEntries(e.map(e=>[e,e])):e;return new _4({type:`enum`,entries:n,...V(t)})}(Object.keys(this._zod.def.shape))},catchall(e){return this.clone(Tl(this._zod.def,{catchall:e}))},passthrough(){return this.clone(Tl(this._zod.def,{catchall:r2()}))},loose(){return this.clone(Tl(this._zod.def,{catchall:r2()}))},strict(){return this.clone(Tl(this._zod.def,{catchall:function(e){return/* @__PURE__ */ function(e,t){return new e({type:`never`,...V(t)})}(f4,e)}()}))},strip(){return this.clone(Tl(this._zod.def,{catchall:void 0}))},extend(e){return lu(this,e)},safeExtend(e){return function(e,t){if(!tu(t))throw Error(`Invalid input to safeExtend: expected a plain object`);return iu(e,Tl(e._zod.def,{shape:uu(e,t)}))}(this,e)},merge(e){return du(this,e)},pick(e){return ou(this,e)},omit(e){return cu(this,e)},partial(...e){return fu(y4,this,e[0])},exactPartial(...e){return fu(b4,this,e[0],`exactPartial`)},required(...e){return pu(w4,this,e[0])}}),h4=/*@__PURE__*/ U(`ZodUnion`,(e,t)=>{f_.init(e,t),K.init(e,t),e._zod.processJSONSchema=(t,n,r)=>Sv(e,t,n,r),e.options=t.options}),g4=/*@__PURE__*/ U(`ZodIntersection`,(e,t)=>{p_.init(e,t),K.init(e,t),e._zod.processJSONSchema=(t,n,r)=>Cv(e,t,n,r)}),_4=/*@__PURE__*/ U(`ZodEnum`,(e,t)=>{m_.init(e,t),K.init(e,t),e._zod.processJSONSchema=(t,n,r)=>_v(e,t,n,r),e.enum=t.entries,e.options=[...e._zod.values];let n=new Set(Object.keys(t.entries));e.extract=(e,r)=>{let i={};for(let r of e)if(n.has(r))i[r]=t.entries[r];else throw Error(`Key ${r} not found in enum`);return new _4({...t,checks:[],...V(r),entries:i})},e.exclude=(e,r)=>{let i={...t.entries};for(let t of e)if(n.has(t))delete i[t];else throw Error(`Key ${t} not found in enum`);return new _4({...t,checks:[],...V(r),entries:i})}}),v4=/*@__PURE__*/ U(`ZodTransform`,(e,t)=>{e2(),h_.init(e,t),K.init(e,t),e._zod.processJSONSchema=(t,n,r)=>yv(e,t,n,r),e._zod.parse=(n,r)=>{if(r.direction===`backward`)throw new Sd(e.constructor.name);n.addIssue=r=>{if(typeof r==`string`)n.issues.push(wu(r,n.value,t));else{let t=r;t.fatal&&(t.continue=!1),t.code??=`custom`,`input`in t||(t.input=n.value),t.inst??=e,n.issues.push(wu(t))}};let i=t.transform(n.value,n);return i instanceof Promise?i.then(e=>(n.value=e,n)):(n.value=i,n)}}),y4=/*@__PURE__*/ U(`ZodOptional`,(e,t)=>{g_.init(e,t),K.init(e,t),e._zod.processJSONSchema=(t,n,r)=>ay(e,t,n,r),e.unwrap=()=>e._zod.def.innerType}),b4=/*@__PURE__*/ U(`ZodExactOptional`,(e,t)=>{__.init(e,t),K.init(e,t),e._zod.processJSONSchema=(t,n,r)=>ay(e,t,n,r),e.unwrap=()=>e._zod.def.innerType}),x4=/*@__PURE__*/ U(`ZodNullable`,(e,t)=>{v_.init(e,t),K.init(e,t),e._zod.processJSONSchema=(t,n,r)=>wv(e,t,n,r),e.unwrap=()=>e._zod.def.innerType}),S4=/*@__PURE__*/ U(`ZodDefault`,(e,t)=>{y_.init(e,t),K.init(e,t),e._zod.processJSONSchema=(t,n,r)=>ey(e,t,n,r),e.unwrap=()=>e._zod.def.innerType,e.removeDefault=e.unwrap}),C4=/*@__PURE__*/ U(`ZodPrefault`,(e,t)=>{b_.init(e,t),K.init(e,t),e._zod.processJSONSchema=(t,n,r)=>ty(e,t,n,r),e.unwrap=()=>e._zod.def.innerType}),w4=/*@__PURE__*/ U(`ZodNonOptional`,(e,t)=>{x_.init(e,t),K.init(e,t),e._zod.processJSONSchema=(t,n,r)=>Tv(e,t,n,r),e.unwrap=()=>e._zod.def.innerType}),T4=/*@__PURE__*/ U(`ZodCatch`,(e,t)=>{S_.init(e,t),K.init(e,t),e._zod.processJSONSchema=(t,n,r)=>ny(e,t,n,r),e.unwrap=()=>e._zod.def.innerType,e.removeCatch=e.unwrap}),E4=/*@__PURE__*/ U(`ZodPipe`,(e,t)=>{C_.init(e,t),K.init(e,t),e._zod.processJSONSchema=(t,n,r)=>ry(e,t,n,r),e.in=t.in,e.out=t.out}),e3=/*@__PURE__*/ U(`ZodReadonly`,(e,t)=>{w_.init(e,t),K.init(e,t),e._zod.processJSONSchema=(t,n,r)=>iy(e,t,n,r),e.unwrap=()=>e._zod.def.innerType}),t3=/*@__PURE__*/ U(`ZodCustom`,(e,t)=>{T_.init(e,t),K.init(e,t),e._zod.processJSONSchema=(t,n,r)=>vv(e,t,n,r)})})),r3=o((()=>{sy()}));function i3(e){return/* @__PURE__ */ function(e,t){return new e(x1({type:`string`,coerce:!0,...V(t)}))}(f2,e)}function a3(e){return/* @__PURE__ */ function(e,t){return new e(x1({type:`number`,coerce:!0,checks:[],...V(t)}))}(l4,e)}var o3=o((()=>{sy(),n3()})),s3=o((()=>{sy(),n3(),cy(),py(),Ey(),r3(),oy(),y1(),hd(),E_(),h1(),o3()})),c3=o((()=>{s3(),s3()})),l3,u3,d3,f3=o((()=>{c3(),l3=/^-?\d+(?:\.\d+)?%$/g,u3=a2({from:o2([a3(),t2().regex(l3)]),color:i3()}),d3=a2({pos:o2([a3(),t2().regex(l3)]),color:i3()})}));c3(),fs(),hs(),f3();const p3=/* @__PURE__ */ new Map;function m3(e,t,n,r){let i;try{i=JSON.stringify(e)}catch{i=String(e)}return`${t}|${n}|${+!!r}|${i}`}function h3(e,t){if(p3.delete(e),p3.set(e,t),p3.size>200){let e=p3.keys().next().value;e!==void 0&&p3.delete(e)}}function g3(e,t,n,r,i){let a=!1,o=(()=>{let e=i2(u3).safeParse(t);if(e.success)return a=!0,e.data.map(({from:e,color:t})=>({pos:e,color:t}));let n=i2(d3).safeParse(t);if(n.success)return n.data})();if(!o)return e.error(`Invalid segments definition:`,t),[{pos:n,color:`#ff0000`}];let s=[];o.forEach(e=>{if(String(e.pos).endsWith(`%`)){let t=Number(String(e.pos).slice(0,-1))/100*(r-n)+n;s.push({pos:t,color:e.color})}else s.push({pos:Number(e.pos),color:e.color})}),s.sort((e,t)=>e.pos-t.pos);let c=[],l=s[0];if(n<l.pos&&c.push({pos:n,color:ps().info}),r<=l.pos)return c.push({pos:r,color:ps().info}),c;let u=s.length;if(a&&i&&u>1){n<l.pos&&c.push({pos:(n+l.pos)/2,color:ps().info}),c.push({pos:l.pos,color:l.color});for(let e=0;e<u-1;e++){let t=s[e],n=s[e+1],r=(t.pos+n.pos)/2;c.push({pos:r,color:t.color})}let e=s[u-1];if(r>e.pos){let t=(e.pos+r)/2;c.push({pos:t,color:e.color})}else c.push({pos:s[u-1].pos,color:s[u-1].color})}else c=[...c,...s];return c}function _3(e,t,n,r,i,a=!1){let o=t(`${n===`main`?``:`inner.`}segments`);if(!o||o.length===0)return[{pos:r,color:R.severity.defaultColor()}];let s=m3(o,r,i,a),c=function(e){let t=p3.get(e);if(t)return p3.delete(e),p3.set(e,t),t}(s);if(c)return c;let l=g3(e,o,r,i,a);return h3(s,l),l}function v3(e,t,n,r,i,a=!1){let o=_3(e,t,n,r,i,a),s=o.length;if(s<2)return[{angle:0,color:o[0].color},{angle:180,color:o[0].color}];let c=[],l=i-r;for(let e=0;e<s;e++){let t=o[e].pos,n=o[e].color,a;if(t<r){let i,c;if(e+1<s){if(i=o[e+1].pos,c=o[e+1].color,i<=r)continue}else continue;n=fl({min:t,colorMin:ss(n),max:i,colorMax:ss(c),value:r}),a=0}else if(t>i){let r,s;if(e>0){if(r=o[e-1].pos,s=o[e-1].color,r>=i)continue}else continue;n=fl({min:r,colorMin:ss(s),max:t,colorMax:ss(n),value:i}),a=180}else a=(t-r)/l*180;c.push({angle:a,color:n})}if(c.length<2){if(i<=o[0].pos){let e=ss(o[0].color);return[{angle:0,color:e},{angle:180,color:e}]}{let e=ss(o[s-1].color);return[{angle:0,color:e},{angle:180,color:e}]}}return c}function y3(e,t,n,r,i,a,o=!1){let s=(e,t,n)=>Math.min(Math.max(e,t),n),c=b3(e,t,n,r,i,o),l=s(a,R.gradient.numericalResolutionMin,R.gradient.numericalResolutionMax),u=[];for(let e=0;e<l;e++){let t=e/l,n=fl({gradientSegments:c,min:0,max:1,value:t});u.push({angle:t*180,color:n})}return u}function b3(e,t,n,r,i,a=!1){return v3(e,t,n,r,i,a).map(e=>({pos:e.angle/180,color:ss(e.color)}))}hs();function x3(e,t,n,r,i,a,o,s=!1){let c=a===`auto`?v3(e,t,n,r,i,s):y3(e,t,n,r,i,a,s),l=[];if(o===void 0)for(let e=0;e<c.length;e++)l.push(`${c[e].color} ${c[e].angle}deg`),a!==`auto`&&(e+1<c.length?l.push(`${c[e].color} ${c[e+1].angle}deg`):l.push(`${c[e].color} 180deg`));else l=c.map(({color:e,angle:t})=>`color-mix(in srgb, ${e} ${o*100}%, transparent) ${t}deg`);let u=c[0].color,d=c[c.length-1].color;return l.push(`${d} 270deg`,`${u} 270deg`,`${u} 360deg`),l.join(`, `)}function S3(e,t,n,r,i,a,o,s=!1){if(n!==`gradient`)return s&&(o=Math.max(o,i)),n===`interpolation`?fl({gradientSegments:b3(e,t,r,i,a,!0),min:i,max:a,value:Math.min(o,a)}):C3(e,t,r,i,a,o)}function C3(e,t,n,r,i,a){let o=_3(e,t,n,r,i);for(let e=0;e<o.length;e++){let t=o[e];if(t&&a>=t.pos&&(e+1===o.length||a<o[e+1]?.pos))return t.color}return ps().info}function w3(e,t,n,r,i){let a=_3(e,t,n,r,i),o=a.length;if(o<2)return a[0].color;let s=i-r,c=[];for(let e=0;e<o;e++){let t=a[e].pos,n=a[e].color,l;if(t<=r){if(e+1<o&&a[e+1].pos<=r)continue;l=0}else if(t>=i)break;else l=(t-r)/s*180;c.push({angle:l,color:n})}let l=[];for(let e=0;e<c.length;e++)l.push(`${c[e].color} ${c[e].angle}deg`),e+1<c.length?l.push(`${c[e].color} ${c[e+1].angle}deg`):l.push(`${c[e].color} 180deg`);let u=a[0].color,d=a[a.length-1].color;return l.push(`${d} 270deg`,`${u} 270deg`,`${u} 360deg`),l.join(`, `)}function T3(e){return{type:`custom:gauge-card-pro`,entity:e,segments:[{pos:0,color:`red`},{pos:25,color:`#FFA500`},{pos:50,color:`rgb(255, 255, 0)`},{pos:100,color:`var(--green-color)`}],needle:!0,gradient:!0,titles:{primary:{value:`{{ state_attr(entity, 'friendly_name') }}`}},round:`small`}}gs();function E3(e){let t=I(e,`tap_action.action`,`more-info`,!0,!1).result;return t=I(t,`value_texts.primary.tap_action.action`,`none`,!0,!1).result,t=I(t,`value_texts.secondary.tap_action.action`,`none`,!0,!1).result,t=I(t,`inner.mode`,R.inner.mode,!1,!1).result}function e6(e,t){let n=t.icons?.[e];if(!n)return;let r=t.entity,i=(()=>{switch(n.type){case`battery`:return n.value??r;case`fan-mode`:case`hvac-mode`:case`preset-mode`:case`swing-mode`:return t.feature_entity??r;case`template`:return r}})();if(i!==void 0)return{actionEntity:i,tapAction:n.tap_action,holdAction:n.hold_action,doubleTapAction:n.double_tap_action}}function t6(e){return e===`needle`||e===`on_main`}const n6={},r6=`var(--card-background-color)`,i6={default:n6,ha:{default:{main:{normal:{color:r6,width:`0.8`},withInner:{color:r6,width:`0.8`},setpoint:void 0,setpointWithLabel:void 0},inner:{normal:{color:r6,width:`0.8`},onMain:{color:r6,width:`0.8`},setpoint:void 0,setpointOnMain:void 0}},equal:{main:{normal:{color:r6,width:`0.8`},withInner:{color:r6,width:`0.8`},setpoint:void 0,setpointWithLabel:void 0},inner:{normal:{color:r6,width:`0.8`},onMain:{color:r6,width:`0.8`},setpoint:void 0,setpointOnMain:void 0}}}},a6={default:{default:{main:{normal:`
        M -28 0
        L -27.5 -2
        L -47.5 0
        L -27.5 2.25
        Z`,withInner:`
        M -49 -2
        L -40 0
        L -49 2
        Z`,setpoint:`
        M -49 -1.25
        L -42 0
        L -49 1.25
        Z`,setpointWithLabel:`
        M -38.5 0
        A 1 1 0 1 0 -41.5 0
        A 1 1 0 1 0 -38.5 0
        Z`,keyForInnerSeverityGauge:`normal`},inner:{normal:`
        M -27.5 -2
        L -32 0
        L -27.5 2
        Z`,onMain:`
        M -30 -2
        L -34.5 0
        L -30 2
        Z`,setpoint:`
        M -27.5 -1.25
        L -31 0
        L -27.5 1.25
        Z`,setpointOnMain:`
        M -30 -1.25
        L -33.5 0
        L -30 1.25
        Z`}},equal:{main:{normal:`
        M -34.5 0
        L -34 -2
        L -47.5 0
        L -34 2.25
        Z`,withInner:`
        M -49 -2
        L -43.25 0
        L -49 2
        Z`,setpoint:`
        M -49 -1.25
        L -44.75 0
        L -49 1.25
        Z`,setpointWithLabel:`
        M -40 0
        A 1 1 0 1 0 -43 0
        A 1 1 0 1 0 -40 0
        Z`,keyForInnerSeverityGauge:`withInner`},inner:{normal:`
        M -28 -2
        L -33.75 0
        L -28 2
        Z`,onMain:`
        M -37.5 -2
        L -43.25 0
        L -37.5 2
        Z`,setpoint:`
        M -28 -1.25
        L -32.25 0
        L -28 1.25
        Z`,setpointOnMain:`
        M -37.5 -1.25
        L -41.75 0
        L -37.5 1.25
        Z`}}},ha:{default:{main:{normal:`
        M -33.357 2.875 
        A 3 3 0 1 0 -33.357 -2.875 
        L -39.786 -0.958 
        A 1 1 0 0 0 -39.786 0.958 
        L -33.5 2.828
        Z`,withInner:`
        M -46.964 2.442 
        A 2.5 2.5 0 1 1 -46.964 -2.442 
        L -40.286 -0.977 
        A 1 1 0 0 1 -40.286 0.977 
        L -46.964 2.442 
        Z`,setpoint:`
        M -49 -1.25
        L -42 0
        L -49 1.25
        Z`,setpointWithLabel:`
        M -38.5 0
        A 1 1 0 1 0 -41.5 0
        A 1 1 0 1 0 -38.5 0
        Z`,keyForInnerSeverityGauge:`withInner`},inner:{normal:`
        M -29.357 1.807
        A 2 2 0 1 0 -29.357 -1.807
        L -32.214 -0.452 
        A 0.5 0.5 0 0 0 -32.214 0.452 
        L -29.357 1.807
        Z`,onMain:`
        M -31.857 1.807 
        A 2 2 0 1 0 -31.857 -1.807 
        L -34.714 -0.452 
        A 0.5 0.5 0 0 0 -34.714 0.452 
        L -31.857 1.807 
        Z`,setpoint:`
        M -27.5 -1.25
        L -31 0
        L -27.5 1.25
        Z`,setpointOnMain:`
        M -30 -1.25
        L -33.5 0
        L -30 1.25
        Z`}},equal:{main:{normal:`
        M -39.75 2.385 
        A 2.5 2.5 0 1 0 -39.75 -2.385 
        L -44.3 -0.954 
        A 1 1 0 0 0 -44.3 0.954 
        L -39.75 2.385 
        Z`,withInner:`
        M -47 1.677
        A 1.75 1.75 0 1 1 -47 -1.677 
        L -43.786 -0.719 
        A 0.75 0.75 0 0 1 -43.786 0.719 
        L -47 1.677 
        Z`,setpoint:`
        M -49 -1.25
        L -44.75 0
        L -49 1.25
        Z`,setpointWithLabel:`
        M -40 0
        A 1 1 0 1 0 -43 0
        A 1 1 0 1 0 -40 0
        Z`,keyForInnerSeverityGauge:`withInner`},inner:{normal:`
        M -30 1.677 
        A 1.75 1.75 0 1 0 -30 -1.677 
        L -33.214 -0.719 
        A 0.75 0.75 0 0 0 -33.214 0.719 
        L -30 1.677 
        Z`,onMain:`
        M -39.5 1.677 
        A 1.75 1.75 0 1 0 -39.5 -1.677 
        L -42.714 -0.719 
        A 0.75 0.75 0 0 0 -42.714 0.719 
        L -39.5 1.677 
        Z`,setpoint:`
        M -28 -1.25
        L -32.25 0
        L -28 1.25
        Z`,setpointOnMain:`
        M -37.5 -1.25
        L -41.75 0
        L -37.5 1.25
        Z`}}}};gs();function o6(e,t){return{layout:e.gaugeLayout,needle_style:e.needleStyle,mainNeedle:s6(e),innerNeedle:c6(e),primaryValueText:{actionEntity:t.entity,tapAction:t.value_texts?.primary?.tap_action,holdAction:t.value_texts?.primary?.hold_action,doubleTapAction:t.value_texts?.primary?.double_tap_action},secondaryValueText:{actionEntity:t.entity2,tapAction:t.value_texts?.secondary?.tap_action,holdAction:t.value_texts?.secondary?.hold_action,doubleTapAction:t.value_texts?.secondary?.double_tap_action},animation_speed:t.animation_speed??R.ui.animationSpeed,innerGaugeMode:e.innerMode}}function s6(e){if(!e.hasMainNeedle)return;let t=a6[e.needleStyle][e.gaugeLayout],n=e.hasInnerGauge?t6(e.innerMode)?`withInner`:t.main.keyForInnerSeverityGauge:`normal`;return{svg:t.main[n],stroke:i6[e.needleStyle][e.gaugeLayout]?.main?.[n]}}function c6(e){if(!t6(e.innerMode))return;let t=e.innerMode===`on_main`?`onMain`:`normal`;return{svg:a6[e.needleStyle][e.gaugeLayout].inner[t],stroke:i6[e.needleStyle][e.gaugeLayout]?.inner?.[t]}}var l6,u6,d6,f6,p6,m6,h6,g6,_6,v6,y6,b6,x6,S6,C6,w6,T6,E6,eb,tb,nb,rb,ib,ab,ob,sb,cb,lb,ub,db,fb,pb,mb,hb,gb,_b,vb,yb,bb,xb,Sb,Cb,wb,Tb,Eb,e8,t8,n8,r8,i8,a8,o8,s8,c8,l8=o((()=>{l6=`M18 16H14V18H18V20L21 17L18 14V16M11 4C8.8 4 7 5.8 7 8S8.8 12 11 12 15 10.2 15 8 13.2 4 11 4M11 14C6.6 14 3 15.8 3 18V20H12.5C12.2 19.2 12 18.4 12 17.5C12 16.3 12.3 15.2 12.9 14.1C12.3 14.1 11.7 14 11 14`,u6=`M3 7A2 2 0 0 0 1 9V17H3V13H5V17H7V9A2 2 0 0 0 5 7H3M3 9H5V11H3M15 10.5V9A2 2 0 0 0 13 7H9V17H13A2 2 0 0 0 15 15V13.5A1.54 1.54 0 0 0 13.5 12A1.54 1.54 0 0 0 15 10.5M13 15H11V13H13V15M13 11H11V9H13M19 7A2 2 0 0 0 17 9V15A2 2 0 0 0 19 17H21A2 2 0 0 0 23 15V14H21V15H19V9H21V10H23V9A2 2 0 0 0 21 7Z`,d6=`M13,11H18L16.5,9.5L17.92,8.08L21.84,12L17.92,15.92L16.5,14.5L18,13H13V18L14.5,16.5L15.92,17.92L12,21.84L8.08,17.92L9.5,16.5L11,18V13H6L7.5,14.5L6.08,15.92L2.16,12L6.08,8.08L7.5,9.5L6,11H11V6L9.5,7.5L8.08,6.08L12,2.16L15.92,6.08L14.5,7.5L13,6V11Z`,f6=`M9.5,13.09L10.91,14.5L6.41,19H10V21H3V14H5V17.59L9.5,13.09M10.91,9.5L9.5,10.91L5,6.41V10H3V3H10V5H6.41L10.91,9.5M14.5,13.09L19,17.59V14H21V21H14V19H17.59L13.09,14.5L14.5,13.09M13.09,9.5L17.59,5H14V3H21V10H19V6.41L14.5,10.91L13.09,9.5Z`,p6=`M6.45,17.45L1,12L6.45,6.55L7.86,7.96L4.83,11H19.17L16.14,7.96L17.55,6.55L23,12L17.55,17.45L16.14,16.04L19.17,13H4.83L7.86,16.04L6.45,17.45Z`,m6=`M6 14H9L5 18L1 14H4C4 11.3 5.7 6.6 11 6.1V8.1C7.6 8.6 6 11.9 6 14M20 14C20 11.3 18.3 6.6 13 6.1V8.1C16.4 8.7 18 11.9 18 14H15L19 18L23 14H20Z`,h6=`M13 8.1V6.1C18.3 6.6 20 11.4 20 14H23L20.1 16.9L17.2 14H18C18 11.9 16.4 8.6 13 8.1M7.8 7.1L2.4 1.7L1.1 3L6.3 8.2C4.7 10 4 12.4 4 14H1L5 18L9 14H6C6 12.7 6.6 11 7.9 9.7L20.9 22.7L22.2 21.4L9.3 8.7L7.8 7.1M11 6.1L9.5 6.4L11 7.8V6.1Z`,g6=`M17.45,17.55L12,23L6.55,17.55L7.96,16.14L11,19.17V4.83L7.96,7.86L6.55,6.45L12,1L17.45,6.45L16.04,7.86L13,4.83V19.17L16.04,16.14L17.45,17.55Z`,_6=`M13,2V10H21A8,8 0 0,0 13,2M19.32,15.89C20.37,14.54 21,12.84 21,11H6.44L5.5,9H2V11H4.22C4.22,11 6.11,15.07 6.34,15.42C5.24,16 4.5,17.17 4.5,18.5A3.5,3.5 0 0,0 8,22C9.76,22 11.22,20.7 11.46,19H13.54C13.78,20.7 15.24,22 17,22A3.5,3.5 0 0,0 20.5,18.5C20.5,17.46 20.04,16.53 19.32,15.89M8,20A1.5,1.5 0 0,1 6.5,18.5A1.5,1.5 0 0,1 8,17A1.5,1.5 0 0,1 9.5,18.5A1.5,1.5 0 0,1 8,20M17,20A1.5,1.5 0 0,1 15.5,18.5A1.5,1.5 0 0,1 17,17A1.5,1.5 0 0,1 18.5,18.5A1.5,1.5 0 0,1 17,20Z`,v6=`M12,2A10,10 0 0,0 2,12A10,10 0 0,0 12,22A10,10 0 0,0 22,12C22,10.84 21.79,9.69 21.39,8.61L19.79,10.21C19.93,10.8 20,11.4 20,12A8,8 0 0,1 12,20A8,8 0 0,1 4,12A8,8 0 0,1 12,4C12.6,4 13.2,4.07 13.79,4.21L15.4,2.6C14.31,2.21 13.16,2 12,2M19,2L15,6V7.5L12.45,10.05C12.3,10 12.15,10 12,10A2,2 0 0,0 10,12A2,2 0 0,0 12,14A2,2 0 0,0 14,12C14,11.85 14,11.7 13.95,11.55L16.5,9H18L22,5H19V2M12,6A6,6 0 0,0 6,12A6,6 0 0,0 12,18A6,6 0 0,0 18,12H16A4,4 0 0,1 12,16A4,4 0 0,1 8,12A4,4 0 0,1 12,8V6Z`,y6=`M13,2.05V5.08C16.39,5.57 19,8.47 19,12C19,12.9 18.82,13.75 18.5,14.54L21.12,16.07C21.68,14.83 22,13.45 22,12C22,6.82 18.05,2.55 13,2.05M12,19A7,7 0 0,1 5,12C5,8.47 7.61,5.57 11,5.08V2.05C5.94,2.55 2,6.81 2,12A10,10 0 0,0 12,22C15.3,22 18.23,20.39 20.05,17.91L17.45,16.38C16.17,18 14.21,19 12,19Z`,b6=`M8.59,16.58L13.17,12L8.59,7.41L10,6L16,12L10,18L8.59,16.58Z`,x6=`M12,8A4,4 0 0,0 8,12A4,4 0 0,0 12,16A4,4 0 0,0 16,12A4,4 0 0,0 12,8Z`,S6=`M12 2C17.5 2 22 6.5 22 12C22 17.5 17.5 22 12 22C6.5 22 2 17.5 2 12C2 6.5 6.5 2 12 2M12 4C7.58 4 4 7.58 4 12C4 16.42 7.58 20 12 20C16.42 20 20 16.42 20 12C20 7.58 16.42 4 12 4M12 5C15.87 5 19 8.13 19 12C19 15.87 15.87 19 12 19V5Z`,C6=`M20 4H4A2 2 0 0 0 2 6V18A2 2 0 0 0 4 20H20A2 2 0 0 0 22 18V6A2 2 0 0 0 20 4M20 18H9V6H20Z`,w6=`M20 4H4A2 2 0 0 0 2 6V18A2 2 0 0 0 4 20H20A2 2 0 0 0 22 18V6A2 2 0 0 0 20 4M15 18H4V6H15Z`,T6=`M12,11A1,1 0 0,0 11,12A1,1 0 0,0 12,13A1,1 0 0,0 13,12A1,1 0 0,0 12,11M12.5,2C17,2 17.11,5.57 14.75,6.75C13.76,7.24 13.32,8.29 13.13,9.22C13.61,9.42 14.03,9.73 14.35,10.13C18.05,8.13 22.03,8.92 22.03,12.5C22.03,17 18.46,17.1 17.28,14.73C16.78,13.74 15.72,13.3 14.79,13.11C14.59,13.59 14.28,14 13.88,14.34C15.87,18.03 15.08,22 11.5,22C7,22 6.91,18.42 9.27,17.24C10.25,16.75 10.69,15.71 10.89,14.79C10.4,14.59 9.97,14.27 9.65,13.87C5.96,15.85 2,15.07 2,11.5C2,7 5.56,6.89 6.74,9.26C7.24,10.25 8.29,10.68 9.22,10.87C9.41,10.39 9.73,9.97 10.14,9.65C8.15,5.96 8.94,2 12.5,2Z`,E6=`M12.5 2C8.93 2 8.14 5.96 10.13 9.65C9.72 9.97 9.4 10.39 9.21 10.87C8.28 10.68 7.23 10.25 6.73 9.26C5.56 6.89 2 7 2 11.5C2 15.07 5.95 15.85 9.64 13.87C9.96 14.27 10.39 14.59 10.88 14.79C10.68 15.71 10.24 16.75 9.26 17.24C6.9 18.42 7 22 11.5 22C12.31 22 13 21.78 13.5 21.41C13.19 20.67 13 19.86 13 19C13 17.59 13.5 16.3 14.3 15.28C14.17 14.97 14.03 14.65 13.86 14.34C14.26 14 14.57 13.59 14.77 13.11C15.26 13.21 15.78 13.39 16.25 13.67C17.07 13.25 18 13 19 13C20.05 13 21.03 13.27 21.89 13.74C21.95 13.37 22 12.96 22 12.5C22 8.92 18.03 8.13 14.33 10.13C14 9.73 13.59 9.42 13.11 9.22C13.3 8.29 13.74 7.24 14.73 6.75C17.09 5.57 17 2 12.5 2M12 11C12.54 11 13 11.45 13 12C13 12.55 12.54 13 12 13C11.43 13 11 12.55 11 12C11 11.45 11.43 11 12 11M18 15C16.89 15 16 15.9 16 17V23H18V21H20V23H22V17C22 15.9 21.1 15 20 15M18 17H20V19H18Z`,eb=`M12.5,2C9.64,2 8.57,4.55 9.29,7.47L15,13.16C15.87,13.37 16.81,13.81 17.28,14.73C18.46,17.1 22.03,17 22.03,12.5C22.03,8.92 18.05,8.13 14.35,10.13C14.03,9.73 13.61,9.42 13.13,9.22C13.32,8.29 13.76,7.24 14.75,6.75C17.11,5.57 17,2 12.5,2M3.28,4L2,5.27L4.47,7.73C3.22,7.74 2,8.87 2,11.5C2,15.07 5.96,15.85 9.65,13.87C9.97,14.27 10.4,14.59 10.89,14.79C10.69,15.71 10.25,16.75 9.27,17.24C6.91,18.42 7,22 11.5,22C13.8,22 14.94,20.36 14.94,18.21L18.73,22L20,20.72L3.28,4Z`,tb=`M17.66 11.2C17.43 10.9 17.15 10.64 16.89 10.38C16.22 9.78 15.46 9.35 14.82 8.72C13.33 7.26 13 4.85 13.95 3C13 3.23 12.17 3.75 11.46 4.32C8.87 6.4 7.85 10.07 9.07 13.22C9.11 13.32 9.15 13.42 9.15 13.55C9.15 13.77 9 13.97 8.8 14.05C8.57 14.15 8.33 14.09 8.14 13.93C8.08 13.88 8.04 13.83 8 13.76C6.87 12.33 6.69 10.28 7.45 8.64C5.78 10 4.87 12.3 5 14.47C5.06 14.97 5.12 15.47 5.29 15.97C5.43 16.57 5.7 17.17 6 17.7C7.08 19.43 8.95 20.67 10.96 20.92C13.1 21.19 15.39 20.8 17.03 19.32C18.86 17.66 19.5 15 18.56 12.72L18.43 12.46C18.22 12 17.66 11.2 17.66 11.2M14.5 17.5C14.22 17.74 13.76 18 13.4 18.1C12.28 18.5 11.16 17.94 10.5 17.28C11.69 17 12.4 16.12 12.61 15.23C12.78 14.43 12.46 13.77 12.33 13C12.21 12.26 12.23 11.63 12.5 10.94C12.69 11.32 12.89 11.7 13.13 12C13.9 13 15.11 13.44 15.37 14.8C15.41 14.94 15.43 15.08 15.43 15.23C15.46 16.05 15.1 16.95 14.5 17.5H14.5Z`,nb=`M7,5H21V7H7V5M7,13V11H21V13H7M4,4.5A1.5,1.5 0 0,1 5.5,6A1.5,1.5 0 0,1 4,7.5A1.5,1.5 0 0,1 2.5,6A1.5,1.5 0 0,1 4,4.5M4,10.5A1.5,1.5 0 0,1 5.5,12A1.5,1.5 0 0,1 4,13.5A1.5,1.5 0 0,1 2.5,12A1.5,1.5 0 0,1 4,10.5M7,19V17H21V19H7M4,16.5A1.5,1.5 0 0,1 5.5,18A1.5,1.5 0 0,1 4,19.5A1.5,1.5 0 0,1 2.5,18A1.5,1.5 0 0,1 4,16.5Z`,rb=`M7,13V11H21V13H7M7,19V17H21V19H7M7,7V5H21V7H7M3,8V5H2V4H4V8H3M2,17V16H5V20H2V19H4V18.5H3V17.5H4V17H2M4.25,10A0.75,0.75 0 0,1 5,10.75C5,10.95 4.92,11.14 4.79,11.27L3.12,13H5V14H2V13.08L4,11H2V10H4.25Z`,ib=`M12,2A10,10 0 0,1 22,12A10,10 0 0,1 12,22A10,10 0 0,1 2,12A10,10 0 0,1 12,2M12,4A8,8 0 0,0 4,12C4,14.4 5,16.5 6.7,18C8.1,16.7 10,16 12,16C14,16 15.8,16.7 17.3,18C19,16.5 20,14.4 20,12A8,8 0 0,0 12,4M14,6A1,1 0 0,1 15,7A1,1 0 0,1 14,8A1,1 0 0,1 13,7A1,1 0 0,1 14,6M10,6A1,1 0 0,1 11,7A1,1 0 0,1 10,8A1,1 0 0,1 9,7A1,1 0 0,1 10,6M6.91,8.94C7.04,8.94 7.16,8.97 7.3,9L10.5,10.32L10.77,10.43C11.33,10 12.09,9.88 12.75,10.15C13.77,10.56 14.27,11.73 13.85,12.75C13.44,13.77 12.27,14.27 11.25,13.85C10.59,13.59 10.12,13 10,12.28L9.77,12.18L6.55,10.88L6.53,10.87C6,10.66 5.77,10.08 5.97,9.56C6.13,9.18 6.5,8.93 6.91,8.94V8.94M17,9A1,1 0 0,1 18,10A1,1 0 0,1 17,11A1,1 0 0,1 16,10A1,1 0 0,1 17,9Z`,ab=`M12,2A10,10 0 0,0 2,12A10,10 0 0,0 12,22A10,10 0 0,0 22,12A10,10 0 0,0 12,2M12,4A8,8 0 0,1 20,12C20,14.4 19,16.5 17.3,18C15.9,16.7 14,16 12,16C10,16 8.2,16.7 6.7,18C5,16.5 4,14.4 4,12A8,8 0 0,1 12,4M10,6A1,1 0 0,0 9,7A1,1 0 0,0 10,8A1,1 0 0,0 11,7A1,1 0 0,0 10,6M14,6A1,1 0 0,0 13,7A1,1 0 0,0 14,8A1,1 0 0,0 15,7A1,1 0 0,0 14,6M17.09,8.94C16.96,8.94 16.84,8.97 16.7,9L13.5,10.32L13.23,10.43C12.67,10 11.91,9.88 11.25,10.15C10.23,10.56 9.73,11.73 10.15,12.75C10.56,13.77 11.73,14.27 12.75,13.85C13.41,13.59 13.88,13 14,12.28L14.23,12.18L17.45,10.88L17.47,10.87C18,10.66 18.23,10.08 18.03,9.56C17.87,9.18 17.5,8.93 17.09,8.94M7,9A1,1 0 0,0 6,10A1,1 0 0,0 7,11A1,1 0 0,0 8,10A1,1 0 0,0 7,9Z`,ob=`M10,9A1,1 0 0,1 11,8A1,1 0 0,1 12,9V13.47L13.21,13.6L18.15,15.79C18.68,16.03 19,16.56 19,17.14V21.5C18.97,22.32 18.32,22.97 17.5,23H11C10.62,23 10.26,22.85 10,22.57L5.1,18.37L5.84,17.6C6.03,17.39 6.3,17.28 6.58,17.28H6.8L10,19V9M11,5A4,4 0 0,1 15,9C15,10.5 14.2,11.77 13,12.46V11.24C13.61,10.69 14,9.89 14,9A3,3 0 0,0 11,6A3,3 0 0,0 8,9C8,9.89 8.39,10.69 9,11.24V12.46C7.8,11.77 7,10.5 7,9A4,4 0 0,1 11,5Z`,sb=`M3,10C2.76,10 2.55,10.09 2.41,10.25C2.27,10.4 2.21,10.62 2.24,10.86L2.74,13.85C2.82,14.5 3.4,15 4,15H7C7.64,15 8.36,14.44 8.5,13.82L9.56,10.63C9.6,10.5 9.57,10.31 9.5,10.19C9.39,10.07 9.22,10 9,10H3M7,17H4C2.38,17 0.96,15.74 0.76,14.14L0.26,11.15C0.15,10.3 0.39,9.5 0.91,8.92C1.43,8.34 2.19,8 3,8H9C9.83,8 10.58,8.35 11.06,8.96C11.17,9.11 11.27,9.27 11.35,9.45C11.78,9.36 12.22,9.36 12.64,9.45C12.72,9.27 12.82,9.11 12.94,8.96C13.41,8.35 14.16,8 15,8H21C21.81,8 22.57,8.34 23.09,8.92C23.6,9.5 23.84,10.3 23.74,11.11L23.23,14.18C23.04,15.74 21.61,17 20,17H17C15.44,17 13.92,15.81 13.54,14.3L12.64,11.59C12.26,11.31 11.73,11.31 11.35,11.59L10.43,14.37C10.07,15.82 8.56,17 7,17M15,10C14.78,10 14.61,10.07 14.5,10.19C14.42,10.31 14.4,10.5 14.45,10.7L15.46,13.75C15.64,14.44 16.36,15 17,15H20C20.59,15 21.18,14.5 21.25,13.89L21.76,10.82C21.79,10.62 21.73,10.4 21.59,10.25C21.45,10.09 21.24,10 21,10H15Z`,cb=`M10,20V14H14V20H19V12H22L12,3L2,12H5V20H10Z`,lb=`M8.58 14C8.3 13.55 8.11 13.03 8.06 12.5H15.94C15.89 13.03 15.7 13.55 15.47 14H8.58M12 16C10.97 16 10.08 15.61 9.38 15H14.63C13.92 15.61 13.03 16 12 16M12 8C13.03 8 13.92 8.39 14.63 9H9.38C10.08 8.39 10.97 8 12 8M8.58 10H15.42C15.7 10.45 15.89 10.97 15.94 11.5H8.06C8.11 10.97 8.3 10.45 8.58 10M3 3V21H21V3H3M12 18C8.67 18 6 15.33 6 12S8.67 6 12 6 18 8.67 18 12 15.33 18 12 18Z`,ub=`M12,16L19.36,10.27L21,9L12,2L3,9L4.63,10.27M12,18.54L4.62,12.81L3,14.07L12,21.07L21,14.07L19.37,12.8L12,18.54Z`,db=`M12,18.54L19.37,12.8L21,14.07L12,21.07L3,14.07L4.62,12.81L12,18.54M12,16L3,9L12,2L21,9L12,16M12,4.53L6.26,9L12,13.47L17.74,9L12,4.53Z`,fb=`M17,8C8,10 5.9,16.17 3.82,21.34L5.71,22L6.66,19.7C7.14,19.87 7.64,20 8,20C19,20 22,3 22,3C21,5 14,5.25 9,6.25C4,7.25 2,11.5 2,13.5C2,15.5 3.75,17.25 3.75,17.25C7,8 17,8 17,8Z`,pb=`M19,13H5V11H19V13Z`,mb=`M4,17V9H2V7H6V17H4M22,15C22,16.11 21.1,17 20,17H16V15H20V13H18V11H20V9H16V7H20A2,2 0 0,1 22,9V10.5A1.5,1.5 0 0,1 20.5,12A1.5,1.5 0 0,1 22,13.5V15M14,15V17H8V13C8,11.89 8.9,11 10,11H12V9H8V7H12A2,2 0 0,1 14,9V11C14,12.11 13.1,13 12,13H10V15H14Z`,hb=`M12,22A10,10 0 0,1 2,12A10,10 0 0,1 12,2C17.5,2 22,6 22,11A6,6 0 0,1 16,17H14.2C13.9,17 13.7,17.2 13.7,17.5C13.7,17.6 13.8,17.7 13.8,17.8C14.2,18.3 14.4,18.9 14.4,19.5C14.5,20.9 13.4,22 12,22M12,4A8,8 0 0,0 4,12A8,8 0 0,0 12,20C12.3,20 12.5,19.8 12.5,19.5C12.5,19.3 12.4,19.2 12.4,19.1C12,18.6 11.8,18.1 11.8,17.5C11.8,16.1 12.9,15 14.3,15H16A4,4 0 0,0 20,11C20,7.1 16.4,4 12,4M6.5,10C7.3,10 8,10.7 8,11.5C8,12.3 7.3,13 6.5,13C5.7,13 5,12.3 5,11.5C5,10.7 5.7,10 6.5,10M9.5,6C10.3,6 11,6.7 11,7.5C11,8.3 10.3,9 9.5,9C8.7,9 8,8.3 8,7.5C8,6.7 8.7,6 9.5,6M14.5,6C15.3,6 16,6.7 16,7.5C16,8.3 15.3,9 14.5,9C13.7,9 13,8.3 13,7.5C13,6.7 13.7,6 14.5,6M17.5,10C18.3,10 19,10.7 19,11.5C19,12.3 18.3,13 17.5,13C16.7,13 16,12.3 16,11.5C16,10.7 16.7,10 17.5,10Z`,gb=`M19,13H13V19H11V13H5V11H11V5H13V11H19V13Z`,_b=`M16.56,5.44L15.11,6.89C16.84,7.94 18,9.83 18,12A6,6 0 0,1 12,18A6,6 0 0,1 6,12C6,9.83 7.16,7.94 8.88,6.88L7.44,5.44C5.36,6.88 4,9.28 4,12A8,8 0 0,0 12,20A8,8 0 0,0 20,12C20,9.28 18.64,6.88 16.56,5.44M13,3H11V13H13`,vb=`M18.73,18C15.4,21.69 9.71,22 6,18.64C2.33,15.31 2.04,9.62 5.37,5.93C6.9,4.25 9,3.2 11.27,3C7.96,6.7 8.27,12.39 12,15.71C13.63,17.19 15.78,18 18,18C18.25,18 18.5,18 18.73,18Z`,yb=`M12.68 6H11.32L7 16H9L9.73 14H14.27L15 16H17L12.68 6M10.3 12.5L12 8L13.7 12.5H10.3M17.4 20.4L19 22H14V17L16 19C18.39 17.61 20 14.95 20 12C20 7.59 16.41 4 12 4S4 7.59 4 12C4 14.95 5.61 17.53 8 18.92V21.16C4.47 19.61 2 16.1 2 12C2 6.5 6.5 2 12 2S22 6.5 22 12C22 15.53 20.17 18.62 17.4 20.4Z`,bb=`M13.13 22.19L11.5 18.36C13.07 17.78 14.54 17 15.9 16.09L13.13 22.19M5.64 12.5L1.81 10.87L7.91 8.1C7 9.46 6.22 10.93 5.64 12.5M21.61 2.39C21.61 2.39 16.66 .269 11 5.93C8.81 8.12 7.5 10.53 6.65 12.64C6.37 13.39 6.56 14.21 7.11 14.77L9.24 16.89C9.79 17.45 10.61 17.63 11.36 17.35C13.5 16.53 15.88 15.19 18.07 13C23.73 7.34 21.61 2.39 21.61 2.39M14.54 9.46C13.76 8.68 13.76 7.41 14.54 6.63S16.59 5.85 17.37 6.63C18.14 7.41 18.15 8.68 17.37 9.46C16.59 10.24 15.32 10.24 14.54 9.46M8.88 16.53L7.47 15.12L8.88 16.53M6.24 22L9.88 18.36C9.54 18.27 9.21 18.12 8.91 17.91L4.83 22H6.24M2 22H3.41L8.18 17.24L6.76 15.83L2 20.59V22M2 19.17L6.09 15.09C5.88 14.79 5.73 14.47 5.64 14.12L2 17.76V19.17Z`,xb=`M11,13.5V21.5H3V13.5H11M9,15.5H5V19.5H9V15.5M12,2L17.5,11H6.5L12,2M12,5.86L10.08,9H13.92L12,5.86M17.5,13C20,13 22,15 22,17.5C22,20 20,22 17.5,22C15,22 13,20 13,17.5C13,15 15,13 17.5,13M17.5,15A2.5,2.5 0 0,0 15,17.5A2.5,2.5 0 0,0 17.5,20A2.5,2.5 0 0,0 20,17.5A2.5,2.5 0 0,0 17.5,15Z`,Sb=`M18.25 17C18.25 17.88 18.07 18.74 17.71 19.53H16.31C17.71 17.15 16.91 14.09 14.53 12.69C13.76 12.24 12.89 12 12 12C9.24 12 7 9.76 7 7C7 4.24 9.24 2 12 2C14.76 2 17 4.24 17 7H15.75C15.75 4.93 14.07 3.25 12 3.25C9.93 3.25 8.25 4.93 8.25 7C8.25 9.07 9.93 10.75 12 10.75C15.45 10.75 18.25 13.56 18.25 17M6.29 19.53C5.93 18.74 5.75 17.87 5.75 17H7C7 17.93 7.25 18.79 7.69 19.53H6.29M18.25 20.75V22H5.75V20.75H9.5V15.75H8.25V14.5H15.75V15.75H14.5V20.75H18.25M13.25 15.75H10.75V20.75H13.25V15.75M14.44 7.07C14.4 8.4 13.33 9.47 12 9.5C10.62 9.46 9.53 8.32 9.57 6.94C9.6 5.61 10.67 4.53 12 4.5C13.38 4.54 14.47 5.68 14.44 7.07M13.25 7C13.25 6.31 12.69 5.75 12 5.75C11.31 5.75 10.75 6.31 10.75 7C10.75 7.69 11.31 8.25 12 8.25C12.69 8.25 13.25 7.69 13.25 7Z`,Cb=`M20.79,13.95L18.46,14.57L16.46,13.44V10.56L18.46,9.43L20.79,10.05L21.31,8.12L19.54,7.65L20,5.88L18.07,5.36L17.45,7.69L15.45,8.82L13,7.38V5.12L14.71,3.41L13.29,2L12,3.29L10.71,2L9.29,3.41L11,5.12V7.38L8.5,8.82L6.5,7.69L5.92,5.36L4,5.88L4.47,7.65L2.7,8.12L3.22,10.05L5.55,9.43L7.55,10.56V13.45L5.55,14.58L3.22,13.96L2.7,15.89L4.47,16.36L4,18.12L5.93,18.64L6.55,16.31L8.55,15.18L11,16.62V18.88L9.29,20.59L10.71,22L12,20.71L13.29,22L14.7,20.59L13,18.88V16.62L15.5,15.17L17.5,16.3L18.12,18.63L20,18.12L19.53,16.35L21.3,15.88L20.79,13.95M9.5,10.56L12,9.11L14.5,10.56V13.44L12,14.89L9.5,13.44V10.56Z`,wb=`M12.5 7C12.5 5.89 13.39 5 14.5 5H18C19.1 5 20 5.9 20 7V9.16C18.84 9.57 18 10.67 18 11.97V14H12.5V7M6 11.96V14H11.5V7C11.5 5.89 10.61 5 9.5 5H6C4.9 5 4 5.9 4 7V9.15C5.16 9.56 6 10.67 6 11.96M20.66 10.03C19.68 10.19 19 11.12 19 12.12V15H5V12C5 10.9 4.11 10 3 10S1 10.9 1 12V17C1 18.1 1.9 19 3 19V21H5V19H19V21H21V19C22.1 19 23 18.1 23 17V12C23 10.79 21.91 9.82 20.66 10.03Z`,Tb=`M12,16A3,3 0 0,1 9,13C9,11.88 9.61,10.9 10.5,10.39L20.21,4.77L14.68,14.35C14.18,15.33 13.17,16 12,16M12,3C13.81,3 15.5,3.5 16.97,4.32L14.87,5.53C14,5.19 13,5 12,5A8,8 0 0,0 4,13C4,15.21 4.89,17.21 6.34,18.65H6.35C6.74,19.04 6.74,19.67 6.35,20.06C5.96,20.45 5.32,20.45 4.93,20.07V20.07C3.12,18.26 2,15.76 2,13A10,10 0 0,1 12,3M22,13C22,15.76 20.88,18.26 19.07,20.07V20.07C18.68,20.45 18.05,20.45 17.66,20.06C17.27,19.67 17.27,19.04 17.66,18.65V18.65C19.11,17.2 20,15.21 20,13C20,12 19.81,11 19.46,10.1L20.67,8C21.5,9.5 22,11.18 22,13Z`,Eb=`M12 1.38L9.14 12.06C8.8 13.1 9.04 14.29 9.86 15.12C11.04 16.29 12.94 16.29 14.11 15.12C14.9 14.33 15.16 13.2 14.89 12.21M14.6 3.35L15.22 5.68C18.04 6.92 20 9.73 20 13C20 15.21 19.11 17.21 17.66 18.65H17.65C17.26 19.04 17.26 19.67 17.65 20.06C18.04 20.45 18.68 20.45 19.07 20.07C20.88 18.26 22 15.76 22 13C22 8.38 18.86 4.5 14.6 3.35M9.4 3.36C5.15 4.5 2 8.4 2 13C2 15.76 3.12 18.26 4.93 20.07C5.32 20.45 5.95 20.45 6.34 20.06C6.73 19.67 6.73 19.04 6.34 18.65C4.89 17.2 4 15.21 4 13C4 9.65 5.94 6.86 8.79 5.65`,e8=`M12 16C13.66 16 15 14.66 15 13C15 11.88 14.39 10.9 13.5 10.39L3.79 4.77L9.32 14.35C9.82 15.33 10.83 16 12 16M12 3C10.19 3 8.5 3.5 7.03 4.32L9.13 5.53C10 5.19 11 5 12 5C16.42 5 20 8.58 20 13C20 15.21 19.11 17.21 17.66 18.65H17.65C17.26 19.04 17.26 19.67 17.65 20.06C18.04 20.45 18.68 20.45 19.07 20.07C20.88 18.26 22 15.76 22 13C22 7.5 17.5 3 12 3M2 13C2 15.76 3.12 18.26 4.93 20.07C5.32 20.45 5.95 20.45 6.34 20.06C6.73 19.67 6.73 19.04 6.34 18.65C4.89 17.2 4 15.21 4 13C4 12 4.19 11 4.54 10.1L3.33 8C2.5 9.5 2 11.18 2 13Z`,t8=`M12.92 1.58L11.18 2.58L12.39 4.67L11.8 6.85L9 7.6L7.38 6L7.42 3.59L5.43 3.59L5.43 5.42L3.59 5.42L3.6 7.42L6 7.42L7.65 9.03L6.9 11.82L4.68 12.4L2.59 11.2L1.59 12.93L3.17 13.84L2.26 15.42L4 16.42L5.19 14.33L7.42 13.75L7.92 14.26L9.32 12.86L8.78 12.32L9.53 9.54L12.32 8.78L12.85 9.32L14.26 7.91L13.73 7.37L14.32 5.19L16.41 4L15.41 2.25L13.83 3.16L12.92 1.58M20.72 4L4 20.72L5.27 22L10.16 17.11C10.63 17.43 11.15 17.68 11.71 17.83C14.38 18.55 17.12 16.96 17.83 14.29C18.22 12.86 17.93 11.36 17.11 10.16L22 5.27L20.72 4M18.74 9C19.18 9.63 19.53 10.38 19.75 11.19C19.97 12 20.03 12.81 19.96 13.61L22.65 10.41L18.74 9M19.32 15.95C19 16.67 18.5 17.35 17.93 17.94C17.34 18.53 16.66 19 15.96 19.34L20.05 20.06L19.32 15.95M9 18.71L10.41 22.66L13.59 19.95C12.81 20 12 19.97 11.19 19.76C10.36 19.54 9.62 19.17 9 18.71Z`,n8=`M11,2V4.07C7.38,4.53 4.53,7.38 4.07,11H2V13H4.07C4.53,16.62 7.38,19.47 11,19.93V22H13V19.93C16.62,19.47 19.47,16.62 19.93,13H22V11H19.93C19.47,7.38 16.62,4.53 13,4.07V2M11,6.08V8H13V6.09C15.5,6.5 17.5,8.5 17.92,11H16V13H17.91C17.5,15.5 15.5,17.5 13,17.92V16H11V17.91C8.5,17.5 6.5,15.5 6.08,13H8V11H6.09C6.5,8.5 8.5,6.5 11,6.08M12,11A1,1 0 0,0 11,12A1,1 0 0,0 12,13A1,1 0 0,0 13,12A1,1 0 0,0 12,11Z`,r8=`M15 13V5A3 3 0 0 0 9 5V13A5 5 0 1 0 15 13M12 4A1 1 0 0 1 13 5V8H11V5A1 1 0 0 1 12 4Z`,i8=`M12 2C6.5 2 2 6.5 2 12S6.5 22 12 22C12.4 22 12.7 22 13.1 21.9L15.4 15.3L14.8 14.7C15.5 14 16 13 16 11.9C16 11.2 15.8 10.5 15.4 9.9L17.6 7.7C18.5 9 19 10.4 19 12H20C20.3 12 20.6 12.1 20.8 12.2C20.8 12.2 20.9 12.2 20.9 12.3C21.3 12.5 21.7 12.9 21.9 13.4C22 12.9 22 12.5 22 12C22 6.5 17.5 2 12 2M14 8.6C13.4 8.2 12.7 8 12 8C9.8 8 8 9.8 8 12C8 13.1 8.4 14.1 9.2 14.8L7.1 16.9C5.8 15.7 5 13.9 5 12C5 8.1 8.1 5 12 5C13.6 5 15 5.5 16.2 6.4L14 8.6M20 14H18L14.8 23H16.7L17.4 21H20.6L21.3 23H23.2L20 14M17.8 19.7L19 16L20.2 19.7H17.8Z`,a8=`M3,17V19H9V17H3M3,5V7H13V5H3M13,21V19H21V17H13V15H11V21H13M7,9V11H3V13H7V15H9V9H7M21,13V11H11V13H21M15,9H17V7H21V5H17V3H15V9Z`,o8=`M12,3.25C12,3.25 6,10 6,14C6,17.32 8.69,20 12,20A6,6 0 0,0 18,14C18,10 12,3.25 12,3.25M14.47,9.97L15.53,11.03L9.53,17.03L8.47,15.97M9.75,10A1.25,1.25 0 0,1 11,11.25A1.25,1.25 0 0,1 9.75,12.5A1.25,1.25 0 0,1 8.5,11.25A1.25,1.25 0 0,1 9.75,10M14.25,14.5A1.25,1.25 0 0,1 15.5,15.75A1.25,1.25 0 0,1 14.25,17A1.25,1.25 0 0,1 13,15.75A1.25,1.25 0 0,1 14.25,14.5Z`,s8=`M17.75,4.09L15.22,6.03L16.13,9.09L13.5,7.28L10.87,9.09L11.78,6.03L9.25,4.09L12.44,4L13.5,1L14.56,4L17.75,4.09M21.25,11L19.61,12.25L20.2,14.23L18.5,13.06L16.8,14.23L17.39,12.25L15.75,11L17.81,10.95L18.5,9L19.19,10.95L21.25,11M18.97,15.95C19.8,15.87 20.69,17.05 20.16,17.8C19.84,18.25 19.5,18.67 19.08,19.07C15.17,23 8.84,23 4.94,19.07C1.03,15.17 1.03,8.83 4.94,4.93C5.34,4.53 5.76,4.17 6.21,3.85C6.96,3.32 8.14,4.21 8.06,5.04C7.79,7.9 8.75,10.87 10.95,13.06C13.14,15.26 16.1,16.22 18.97,15.95M17.33,17.97C14.5,17.81 11.7,16.64 9.53,14.5C7.36,12.31 6.2,9.5 6.04,6.68C3.23,9.82 3.34,14.64 6.35,17.66C9.37,20.67 14.19,20.78 17.33,17.97Z`,c8=`M4,10A1,1 0 0,1 3,9A1,1 0 0,1 4,8H12A2,2 0 0,0 14,6A2,2 0 0,0 12,4C11.45,4 10.95,4.22 10.59,4.59C10.2,5 9.56,5 9.17,4.59C8.78,4.2 8.78,3.56 9.17,3.17C9.9,2.45 10.9,2 12,2A4,4 0 0,1 16,6A4,4 0 0,1 12,10H4M19,12A1,1 0 0,0 20,11A1,1 0 0,0 19,10C18.72,10 18.47,10.11 18.29,10.29C17.9,10.68 17.27,10.68 16.88,10.29C16.5,9.9 16.5,9.27 16.88,8.88C17.42,8.34 18.17,8 19,8A3,3 0 0,1 22,11A3,3 0 0,1 19,14H5A1,1 0 0,1 4,13A1,1 0 0,1 5,12H19M18,18H4A1,1 0 0,1 3,17A1,1 0 0,1 4,16H18A3,3 0 0,1 21,19A3,3 0 0,1 18,22C17.17,22 16.42,21.66 15.88,21.12C15.5,20.73 15.5,20.1 15.88,19.71C16.27,19.32 16.9,19.32 17.29,19.71C17.47,19.89 17.72,20 18,20A1,1 0 0,0 19,19A1,1 0 0,0 18,18Z`})),J,u8,d8,f8,p8,m8,h8,g8,_8,v8=o((()=>{l8(),J={ADJUST_TEMPERATURE:`adjust-temperature`,CLIMATE_FAN_MODES:`climate-fan-modes`,CLIMATE_HVAC_MODES:`climate-hvac-modes`,CLIMATE_SWING_MODES:`climate-swing-modes`,CLIMATE_PRESET_MODES:`climate-preset-modes`,CUSTOM:`custom`,OVERVIEW:`overview`},u8=[J.OVERVIEW,J.ADJUST_TEMPERATURE,J.CLIMATE_HVAC_MODES,J.CLIMATE_FAN_MODES,J.CLIMATE_SWING_MODES,J.CLIMATE_PRESET_MODES,J.CUSTOM],d8={[J.ADJUST_TEMPERATURE]:r8,[J.CLIMATE_FAN_MODES]:T6,[J.CLIMATE_HVAC_MODES]:lb,[J.CLIMATE_PRESET_MODES]:nb,[J.CLIMATE_SWING_MODES]:m6,[J.CUSTOM]:a8,[J.OVERVIEW]:sb},f8={[J.ADJUST_TEMPERATURE]:`var(--orange-color)`,[J.CLIMATE_FAN_MODES]:`var(--cyan-color)`,[J.CLIMATE_HVAC_MODES]:`var(--amber-color)`,[J.CLIMATE_PRESET_MODES]:`var(--blue-color)`,[J.CLIMATE_SWING_MODES]:`var(--orange-color)`,[J.CUSTOM]:`var(--purple-color)`,[J.OVERVIEW]:`var(--green-color)`},p8={auto:{icon:`mdi:fan-auto`,path:E6},diffuse:{icon:`mdi:weather-windy`,path:c8},focus:{icon:`mdi:target`,path:n8},high:{icon:`mdi:speedometer`,path:Tb},low:{icon:`mdi:speedometer-slow`,path:e8},lowmedium:{icon:`mdi:speedometer-slow`,path:e8},medium:{icon:`mdi:speedometer-medium`,path:Eb},mediumhigh:{icon:`mdi:speedometer-medium`,path:Eb},middle:{icon:`mdi:speedometer-medium`,path:Eb},night:{icon:`mdi:weather-night`,path:s8},off:{icon:`mdi:fan-off`,path:eb},on:{icon:`mdi:fan`,path:T6}},m8={auto:`var(--green-color)`,cool:`var(--blue-color)`,dry:`var(--orange-color)`,fan_only:`var(--cyan-color)`,heat:`var(--deep-orange-color)`,heat_cool:`var(--amber-color)`,off:`var(--disabled-color)`},h8={auto:{icon:`mdi:thermostat-auto`,path:i8},cool:{icon:`mdi:snowflake`,path:Cb},dry:{icon:`mdi:water-percent`,path:o8},fan_only:{icon:`mdi:fan`,path:T6},heat:{icon:`mdi:fire`,path:tb},heat_cool:{icon:`mdi:sun-snowflake-variant`,path:t8},off:{icon:`mdi:power`,path:_b}},g8={auto:{icon:`mdi:refresh-auto`,path:yb},away:{icon:`mdi:account-arrow-right`,path:l6},baby:{icon:`mdi:baby-carriage`,path:_6},boost:{icon:`mdi:rocket-launch`,path:bb},comfort:{icon:`mdi:sofa`,path:wb},eco:{icon:`mdi:leaf`,path:fb},home:{icon:`mdi:home`,path:cb},none:{icon:`mdi:circle-medium`,path:x6},normal:{icon:`mdi:water-percent`,path:o8},sleep:{icon:`mdi:power-sleep`,path:vb}},_8={both:{icon:`mdi:arrow-all`,path:d6},"h+v":{icon:`mdi:arrow-all`,path:d6},c:{icon:`mdi:arrow-expand-all`,path:f6},h:{icon:`mdi:arrow-left-right`,path:p6},horizontal:{icon:`mdi:arrow-left-right`,path:p6},v:{icon:`mdi:arrow-up-down`,path:g6},vertical:{icon:`mdi:arrow-up-down`,path:g6},off:{icon:`mdi:arrow-oscillating-off`,path:h6},on:{icon:`mdi:arrow-oscillating`,path:m6}}}));function y8(e,t){return e.features?.some(e=>e.type===t)??!1}function Y(e,t){return e.features?.find(e=>e.type===t)}function b8(e,t){if(t===J.CUSTOM){let t=Y(e,J.CUSTOM)?.page_icon;if(t)return{icon:t}}return{path:d8[t]}}function x8(e,t){if(t===J.CUSTOM){let t=Y(e,J.CUSTOM)?.page_icon_color;if(t)return t}return f8[t]}function S8(e,t,n,r){return{...e,features:e.features?.map(e=>e.type===t?{...e,[n]:r}:e)}}function C8(e,t,n){return{...e,features:e.features?.map(e=>{if(e.type!==t)return e;let{[n]:r,...i}=e;return i})}}var w8=o((()=>{v8()}));oo(),gs(),w8(),v8();function T8(e,t){E8(e,t),ex(e,t),tx(e,t),function(e,t){e.hasCardAction=ha(t.tap_action)}(e,t),nx(e,t),rx(e,t),function(e,t){e.valueElementsConfig=o6(e,t)}(e,t),function(e,t){e.leftIconConfig=e6(`left`,t),e.rightIconConfig=e6(`right`,t)}(e,t)}function E8(e,t){e.header=t.header??void 0,e.gaugeLayout=t.layout??R.ui.layout,e.needleStyle=t.needle_style??R.ui.needleStyle,e.featureEntity=t.feature_entity??(t?.entity?.startsWith(`climate`)?t.entity:void 0);let n=Y(t,J.OVERVIEW);n!==void 0&&(e.hasSeparatedOverviewControls=n.separate??!1);let r=new Set(t.features?.map(e=>e.type)),i=u8.filter(e=>e!==J.OVERVIEW&&r.has(e));e.enabledFeaturePages=u8.filter(e=>r.has(e)&&(e!==J.OVERVIEW||i.length>1)),e.scrollableFeaturePages=e.enabledFeaturePages.filter(t=>!(e.hasSeparatedOverviewControls&&t===J.OVERVIEW)),e.scrollableFeaturePages.length>=1&&(e._activeFeaturePage=e.scrollableFeaturePages[0]),e.hideBackground=t.hide_background??!1}function ex(e,t){e.hasMainNeedle=t.needle??!1,e.hasMainNeedle?(e.mainSeverityColorMode=void 0,e.mainSeverityCentered=void 0,e.hasMainGradientBackground=void 0,e.hasMainGradient=t.gradient??!1):(e.hasMainGradient=void 0,e.mainSeverityColorMode=t.severity_color_mode??R.severity.colorMode,e.mainSeverityCentered=t.severity_centered??!1,e.hasMainGradientBackground=t.gradient_background??!1),e.mainGradientResolution=e.usesGradientBackground(`main`)?t.gradient_resolution??R.gradient.resolution:void 0}function tx(e,t){e.hasInnerGauge=t.inner!=null&&typeof t.inner==`object`,e.hasInnerGauge?(e.innerMode=t.inner.mode??`severity`,e.innerMode===`severity`?(e.hasInnerGradient=void 0,e.innerSeverityColorMode=t.inner.severity_color_mode??R.severity.colorMode,e.innerSeverityCentered=t.inner.severity_centered??!1,e.hasInnerGradientBackground=t.inner.gradient_background??!1):(e.innerSeverityColorMode=void 0,e.innerSeverityCentered=void 0,e.hasInnerGradientBackground=void 0,e.hasInnerGradient=t.inner.gradient??!1),e.innerGradientResolution=e.usesGradientBackground(`inner`)?t.inner.gradient_resolution??R.gradient.resolution:void 0):(e.innerMode=void 0,e.innerSeverityColorMode=void 0,e.innerSeverityCentered=void 0,e.hasInnerGradientBackground=void 0,e.hasInnerGradient=void 0,e.innerGradientResolution=void 0)}function nx(e,t){e.mainGaugeConfig={layout:e.gaugeLayout,mode:e.hasMainNeedle?e.hasMainGradient?`gradient-arc`:`flat-arc`:`severity`,round:t.round,animation_speed:t.animation_speed??R.ui.animationSpeed},e.mainGaugeConfig.severity=e.hasMainNeedle?void 0:{mode:e.mainSeverityColorMode,fromCenter:e.mainSeverityCentered,withGradientBackground:e.hasMainGradientBackground}}function rx(e,t){e.hasInnerGauge?(e.innerGaugeConfig={layout:e.gaugeLayout,mode:e.innerMode===`severity`?`severity`:e.hasInnerGradient?`gradient-arc`:`flat-arc`,round:t.inner?.round,animation_speed:t.animation_speed??R.ui.animationSpeed},e.innerGaugeConfig.severity=e.innerMode===`severity`?{mode:e.innerSeverityColorMode,fromCenter:e.innerSeverityCentered,withGradientBackground:e.hasInnerGradientBackground}:void 0):e.innerGaugeConfig=void 0}var ix,ax,ox=o((()=>{ix=`invalid_entity`,ax=[`normal`,`fast`,`off`]}));ox(),ao();const sx=(e,t,n)=>io(ro(e,t,n),t,n)*180/100;var X,cx=o((()=>{X=class e{static isNumeric(e){return typeof e==`boolean`||e===null||typeof e==`string`&&e.trim()===``?!1:Number.isFinite(Number(e))}static tryToNumber(t){if(e.isNumeric(t))return typeof t==`number`?t:Number(t)}static toNumberOrDefault(t,n){return e.tryToNumber(t)??n}}}));cx();function lx(e,t,n=3){return ux(e,t,0,n)}function ux(e,t,n,r){if(e===t)return!0;if(e==null||t==null||typeof e!=typeof t||n>=r)return!1;if(Array.isArray(e))return!Array.isArray(t)||e.length!==t.length?!1:e.every((e,i)=>ux(e,t[i],n+1,r));if(typeof e==`object`){let i=e,a=t,o=Object.keys(i),s=Object.keys(a);return o.length===s.length&&o.every(e=>ux(i[e],a[e],n+1,r))}return!1}var dx=/* @__PURE__ */ c({card:()=>px,default:()=>hx,editor:()=>fx,features:()=>mx}),fx={actions:`Actions`,add_feature:`Add feature`,add_segment:`Add segment`,adjust_temperature:`Adjust temperature`,adjust_temperature_text:`This feature has no further options`,advanced:`Advanced`,animation_speed:`Animation speed`,auto:`Auto`,attribute_inner:`Attribute of entity2 (general tab) to use as value`,attribute_main:`Attribute of entity (general tab) to use as value`,basic:`Basic`,battery:`Battery`,climate_fan_modes:`Climate fan modes`,climate_hvac_modes:`Climate HVAC modes`,climate_preset_modes:`Climate preset modes`,climate_swing_modes:`Climate swing modes`,color:`Color`,configure_segments:`Add segments to enable Gradient options`,configure_inner_segments:`Add inner segments to enable Gradient options`,customise_fan_modes:`Customise fan modes`,customise_hvac_modes:`Customise modes`,customise_preset_modes:`Customise preset modes`,customise_swing_modes:`Customise swing modes`,custom:`Custom controls`,custom_text:`Configure the controls of this feature in YAML`,default:`Default`,delete_feature:`Delete this feature`,delete_segment:`Delete this segment`,double_tap_action:`Double tap behavior`,dropdown:`Dropdown`,enable_inner:`Enable inner gauge`,entities:`Entities`,entity:`Entity (used for main gauge, templates and actions)`,entity2:`Entity2 (used for inner gauge and templates)`,equal:`Equal main and inner gauge`,fan_mode:`Fan mode`,fan_modes:`Fan modes`,fast:`Fast`,feature_entity:`Entity (climate) - If empty 'entity' will be used`,features:`Features`,features_max_icons:`Max. 5 icons will be shown. Features with more than 5 items will always be shown as dropdown.`,font_size:`Font-size`,font_size_reduction:`Font-size reduction`,from:`From`,general:`General`,gradient:`Gradient`,gradient_background:`Gradient background`,gradient_background_opacity:`Gradient background opacity`,gradient_resolution:`Gradient resolution`,gradient_resolution_mode:`Gradient resolution mode`,ha:`Home Assistant`,header:`Header`,hvac_mode:`HVAC mode`,hvac_modes:`HVAC modes`,hide_background:`Hide background`,hide_label:`Hide label`,hold_action:`Hold behavior`,icon:`Icon`,icons:`Icons`,icon_left_double_tap_action:`Left icon double tap behavior`,icon_left_hold_action:`Left icon hold behavior`,icon_left_tap_action:`Left icon tap behavior`,icon_right_double_tap_action:`Right icon double tap behavior`,icon_right_hold_action:`Right icon hold behavior`,icon_right_tap_action:`Right icon tap behavior`,icon_type:`Icon type`,inner:`Inner gauge`,inner_gauge:`Inner gauge`,inner_max_indicator:`Inner gauge maximum indicator`,inner_min_indicator:`Inner gauge minimum indicator`,inner_needle:`Inner gauge needle`,inner_setpoint_needle:`Inner gauge setpoint needle`,inner_mode_options:{severity:`Severity`,static:`Static`,needle:`Needle`,on_main:`On main`},interactions:`Interactions`,interpolation:`Interpolation`,label:`Label`,label_color:`Label color`,layout:`Layout`,left:`Left`,main_gauge:`Main gauge`,main_max_indicator:`Main gauge maximum indicator`,main_min_indicator:`Main gauge minimum indicator`,main_needle:`Main gauge needle`,main_setpoint_needle:`Main gauge setpoint needle`,max:`Maximum`,min:`Minimum`,max_indicator:`Maximum indicator`,min_indicator:`Minimum indicator`,mode:`Mode`,needle:`Needle`,needle_style:`Needle style`,no_items_available:`No items available`,numerical:`Numerical`,off:`Off`,opacity:`Opacity`,overview:`Overview`,page_icon:`Page icon`,page_icon_color:`Page icon color`,normal:`Normal`,number:`Fixed number`,precision:`Precision`,preset_mode:`Preset mode`,preset_modes:`Preset modes`,primary:`Primary`,primary_value_text_double_tap_action:`Primary value-text double tap behavior`,primary_value_text_hold_action:`Primary value-text hold behavior`,primary_value_text_tap_action:`Primary value-text tap behavior`,right:`Right`,round:`Round ends`,round_off:`Off`,round_full:`Fully rounded`,round_medium:`Medium radius`,round_small:`Small radius`,secondary:`Secondary`,secondary_value_text_double_tap_action:`Secondary value-text double tap behavior`,secondary_value_text_hold_action:`Secondary value-text hold behavior`,secondary_value_text_tap_action:`Secondary value-text tap behavior`,segments:`Segments`,segments_alert:{title_gradient:`Color rendering`,title_severity:`Color determination`,description:{from:`You are using 'from'-segments. The colors peak in between two segments. Convert to 'pos'-segments to peak colors at the exact value.`,pos:`You are using 'pos'-segments. The colors peak at the exact value. Convert to 'from'-segments to peak in between two segments.`},convert_to_from:`Convert to from`,convert_to_pos:`Convert to pos`},separated_overview:`Separated overview`,setpoint:`Setpoint`,setpoint_entity:`Entity`,severity:`Severity`,severity_centered:`Centered`,severity_color_mode:`Color mode`,shapes:`Customise element shapes`,spacer:``,state:`State`,style:`Style`,styling:`Styling`,sort:`Sort`,swing_mode:`Swing mode`,swing_modes:`Swing modes`,tap_action:`Tap behavior`,template:`Template`,thanks_for_using_gcp:`Thanks for using Gauge Card Pro!`,threshold:`Threshold`,titles:`Titles`,type:`Type`,ui:`User interface`,unit_before_value:`Unit before value`,unit_of_measurement:`Unit of measurement`,value:`Value`,value_texts:`Value texts`,value_texts_note1:`ℹ️ 'Value' and 'Unit of measurement' can be made blank/empty by setting the parameter to "" in the Code Editor (yaml).`,value_texts_note2:`For example`,value_texts_note3:`⚠️ Deleting configuration of any of these fields in this Visual Editor also causes this to happen. Please delete this manually in the Code Editor to return to using default values.`},px={not_found:`Entity not found`},mx={fan_modes:{auto:`Auto`,diffuse:`Diffuse`,focus:`Focus`,high:`High`,low:`Low`,lowmedium:`Low-Medium`,medium:`Medium`,middle:`Middle`,mediumhigh:`Medium-High`,night:`Night`,off:`Off`,on:`On`},hvac_modes:{auto:`Auto`,cool:`Cool`,dry:`Dry`,fan_only:`Fan only`,heat:`Heat`,heat_cool:`Heat/Cool`,off:`Off`,unavailable:`Unavailable`},overview:{temperature:`Temp`,fan_mode:`Fan mode`,hvac_mode:`HVAC mode`,preset_mode:`Preset`,swing_mode:`Swing mode`},preset_modes:{auto:`Auto`,away:`Away`,baby:`Baby`,boost:`Boost`,comfort:`Comfort`,eco:`Eco`,home:`Home`,none:`None`,normal:`Normal`,sleep:`Sleep`},swing_modes:{both:`Both`,"h+v":`Both`,c:`Comfort`,h:`Horizontal`,horizontal:`Horizontal`,v:`Vertical`,vertical:`Vertical`,off:`Off`,on:`On`}},hx={editor:fx,card:px,features:mx},gx=/* @__PURE__ */ c({default:()=>vx,editor:()=>_x}),_x={color:`Colour`,color_interpolation:`Interpolate severity colour (gradient)`,customise_fan_modes:`Customize fan modes`,customise_hvac_modes:`Customize modes`,customise_swing_modes:`Customize swing modes`,double_tap_action:`Double tap behaviour`,hold_action:`Hold behaviour`,icon_double_tap_action:`Icon double tap behaviour`,icon_hold_action:`Icon hold behaviour`,icon_tap_action:`Icon tap behaviour`,label_color:`Label colour`,page_icon_color:`Page icon colour`,primary_value_text_double_tap_action:`Primary value-text double tap behaviour`,primary_value_text_hold_action:`Primary value-text hold behaviour`,primary_value_text_tap_action:`Primary value-text tap behaviour`,secondary_value_text_double_tap_action:`Secondary value-text double tap behaviour`,secondary_value_text_hold_action:`Secondary value-text hold behaviour`,secondary_value_text_tap_action:`Secondary value-text tap behaviour`,segments_alert:{title_gradient:`Colour rendering`,title_severity:`Colour determination`,description:{from:`You are using 'from'-segments. The colours peak in between two segments. Convert to 'pos'-segments to peak colours at the exact value.`,pos:`You are using 'pos'-segments. The colours peak at the exact value. Convert to 'from'-segments to peak in between two segments.`}},severity_color_mode:`Colour mode`,shapes:`Customize element shapes`,tap_action:`Tap behaviour`},vx={editor:_x},yx=/* @__PURE__ */ c({card:()=>xx,default:()=>Cx,editor:()=>bx,features:()=>Sx}),bx={actions:`الإجراءات`,add_feature:`إضافة ميزة`,add_segment:`إضافة مقطع`,adjust_temperature:`ضبط درجة الحرارة`,adjust_temperature_text:`لا توجد خيارات إضافية لهذه الميزة`,advanced:`متقدم`,animation_speed:`سرعة الحركة`,auto:`تلقائي`,attribute_inner:`سمة entity2 (تبويب عام) لاستخدامها كقيمة`,attribute_main:`سمة entity (تبويب عام) لاستخدامها كقيمة`,basic:`أساسي`,battery:`البطارية`,climate_fan_modes:`أوضاع مروحة التكييف`,climate_hvac_modes:`أوضاع التكييف`,climate_preset_modes:`الأوضاع المسبقة للتكييف`,climate_swing_modes:`أوضاع تأرجح التكييف`,color:`اللون`,configure_segments:`أضف مقاطع لتفعيل خيارات التدرج`,configure_inner_segments:`أضف مقاطع داخلية لتفعيل خيارات التدرج`,customise_fan_modes:`تخصيص أوضاع المروحة`,customise_hvac_modes:`تخصيص الأوضاع`,customise_preset_modes:`تخصيص الأوضاع المسبقة`,customise_swing_modes:`تخصيص أوضاع التأرجح`,custom:`عناصر تحكم مخصصة`,custom_text:`اضبط عناصر تحكم هذه الميزة في YAML`,default:`افتراضي`,delete_feature:`حذف هذه الميزة`,delete_segment:`حذف هذا المقطع`,double_tap_action:`سلوك النقر المزدوج`,dropdown:`قائمة منسدلة`,enable_inner:`تفعيل المقياس الداخلي`,entities:`الكيانات`,entity:`الكيان (يُستخدم للمقياس الرئيسي والقوالب والإجراءات)`,entity2:`الكيان 2 (يُستخدم للمقياس الداخلي والقوالب)`,equal:`مساواة المقياس الرئيسي والداخلي`,fan_mode:`وضع المروحة`,fan_modes:`أوضاع المروحة`,fast:`سريع`,feature_entity:`الكيان (تكييف) - إذا كان فارغًا فسيُستخدم 'entity'`,features:`الميزات`,features_max_icons:`تُعرض 5 أيقونات كحد أقصى. الميزات التي تحتوي على أكثر من 5 عناصر تُعرض دائمًا كقائمة منسدلة.`,font_size:`حجم الخط`,font_size_reduction:`تصغير حجم الخط`,from:`من`,general:`عام`,gradient:`تدرج`,gradient_background:`خلفية متدرجة`,gradient_background_opacity:`شفافية الخلفية المتدرجة`,gradient_resolution:`دقة التدرج`,gradient_resolution_mode:`وضع دقة التدرج`,ha:`Home Assistant`,header:`الترويسة`,hvac_mode:`وضع التكييف`,hvac_modes:`أوضاع التكييف`,hide_background:`إخفاء الخلفية`,hide_label:`إخفاء التسمية`,hold_action:`سلوك الضغط المطوّل`,icon:`الأيقونة`,icons:`الأيقونات`,icon_left_double_tap_action:`سلوك النقر المزدوج على الأيقونة اليسرى`,icon_left_hold_action:`سلوك الضغط المطوّل على الأيقونة اليسرى`,icon_left_tap_action:`سلوك النقر على الأيقونة اليسرى`,icon_right_double_tap_action:`سلوك النقر المزدوج على الأيقونة اليمنى`,icon_right_hold_action:`سلوك الضغط المطوّل على الأيقونة اليمنى`,icon_right_tap_action:`سلوك النقر على الأيقونة اليمنى`,icon_type:`نوع الأيقونة`,inner:`المقياس الداخلي`,inner_gauge:`المقياس الداخلي`,inner_max_indicator:`مؤشر الحد الأقصى للمقياس الداخلي`,inner_min_indicator:`مؤشر الحد الأدنى للمقياس الداخلي`,inner_needle:`إبرة المقياس الداخلي`,inner_setpoint_needle:`إبرة القيمة المضبوطة للمقياس الداخلي`,inner_mode_options:{severity:`الشدة`,static:`ثابت`,needle:`إبرة`,on_main:`على الرئيسي`},interactions:`التفاعلات`,interpolation:`الاستيفاء`,label:`التسمية`,label_color:`لون التسمية`,layout:`التخطيط`,left:`يسار`,main_gauge:`المقياس الرئيسي`,main_max_indicator:`مؤشر الحد الأقصى للمقياس الرئيسي`,main_min_indicator:`مؤشر الحد الأدنى للمقياس الرئيسي`,main_needle:`إبرة المقياس الرئيسي`,main_setpoint_needle:`إبرة القيمة المضبوطة للمقياس الرئيسي`,max:`الحد الأقصى`,min:`الحد الأدنى`,max_indicator:`مؤشر الحد الأقصى`,min_indicator:`مؤشر الحد الأدنى`,mode:`الوضع`,needle:`الإبرة`,needle_style:`نمط الإبرة`,no_items_available:`لا توجد عناصر متاحة`,numerical:`رقمي`,off:`إيقاف`,opacity:`الشفافية`,overview:`نظرة عامة`,page_icon:`أيقونة الصفحة`,page_icon_color:`لون أيقونة الصفحة`,normal:`عادي`,number:`رقم ثابت`,precision:`الدقة`,preset_mode:`الوضع المسبق`,preset_modes:`الأوضاع المسبقة`,primary:`أساسي`,primary_value_text_double_tap_action:`سلوك النقر المزدوج على نص القيمة الأساسية`,primary_value_text_hold_action:`سلوك الضغط المطوّل على نص القيمة الأساسية`,primary_value_text_tap_action:`سلوك النقر على نص القيمة الأساسية`,right:`يمين`,round:`أطراف مستديرة`,round_off:`إيقاف`,round_full:`مستديرة بالكامل`,round_medium:`نصف قطر متوسط`,round_small:`نصف قطر صغير`,secondary:`ثانوي`,secondary_value_text_double_tap_action:`سلوك النقر المزدوج على نص القيمة الثانوية`,secondary_value_text_hold_action:`سلوك الضغط المطوّل على نص القيمة الثانوية`,secondary_value_text_tap_action:`سلوك النقر على نص القيمة الثانوية`,segments:`المقاطع`,segments_alert:{title_gradient:`عرض الألوان`,title_severity:`تحديد الألوان`,description:{from:`أنت تستخدم مقاطع 'from'. تبلغ الألوان ذروتها بين مقطعين. حوّلها إلى مقاطع 'pos' لتبلغ الألوان ذروتها عند القيمة نفسها.`,pos:`أنت تستخدم مقاطع 'pos'. تبلغ الألوان ذروتها عند القيمة نفسها. حوّلها إلى مقاطع 'from' لتبلغ ذروتها بين مقطعين.`},convert_to_from:`تحويل إلى from`,convert_to_pos:`تحويل إلى pos`},separated_overview:`نظرة عامة منفصلة`,setpoint:`القيمة المضبوطة`,setpoint_entity:`الكيان`,severity:`الشدة`,severity_centered:`في المنتصف`,severity_color_mode:`وضع الألوان`,shapes:`تخصيص أشكال العناصر`,spacer:``,state:`الحالة`,style:`النمط`,styling:`التنسيق`,sort:`الترتيب`,swing_mode:`وضع التأرجح`,swing_modes:`أوضاع التأرجح`,tap_action:`سلوك النقر`,template:`قالب`,thanks_for_using_gcp:`شكرًا لاستخدامك Gauge Card Pro!`,threshold:`العتبة`,titles:`العناوين`,type:`النوع`,ui:`واجهة المستخدم`,unit_before_value:`الوحدة قبل القيمة`,unit_of_measurement:`وحدة القياس`,value:`القيمة`,value_texts:`نصوص القيم`,value_texts_note1:`ℹ️ يمكن جعل 'القيمة' و'وحدة القياس' فارغتين بضبط المعامل على "" في محرر الكود (yaml).`,value_texts_note2:`مثال`,value_texts_note3:`⚠️ حذف إعداد أي من هذه الحقول في المحرر المرئي يؤدي إلى ذلك أيضًا. يُرجى حذفه يدويًا في محرر الكود للعودة إلى القيم الافتراضية.`},xx={not_found:`لم يُعثر على الكيان`},Sx={fan_modes:{auto:`تلقائي`,diffuse:`منتشر`,focus:`مركّز`,high:`عالية`,low:`منخفضة`,lowmedium:`منخفضة-متوسطة`,medium:`متوسطة`,middle:`وسط`,mediumhigh:`متوسطة-عالية`,night:`ليلي`,off:`إيقاف`,on:`تشغيل`},hvac_modes:{auto:`تلقائي`,cool:`تبريد`,dry:`تجفيف`,fan_only:`المروحة فقط`,heat:`تدفئة`,heat_cool:`تدفئة/تبريد`,off:`إيقاف`,unavailable:`غير متاح`},overview:{temperature:`الحرارة`,fan_mode:`وضع المروحة`,hvac_mode:`وضع التكييف`,preset_mode:`الوضع المسبق`,swing_mode:`وضع التأرجح`},preset_modes:{auto:`تلقائي`,away:`خارج المنزل`,baby:`طفل`,boost:`تعزيز`,comfort:`راحة`,eco:`اقتصادي`,home:`في المنزل`,none:`لا شيء`,normal:`عادي`,sleep:`نوم`},swing_modes:{both:`كلاهما`,"h+v":`كلاهما`,c:`راحة`,h:`أفقي`,horizontal:`أفقي`,v:`عمودي`,vertical:`عمودي`,off:`إيقاف`,on:`تشغيل`}},Cx={editor:bx,card:xx,features:Sx};function Z(e,t,n=`none`){if(t===void 0)return t;let r=function(e){return function(t){let n=wx(t,e??Ex);return(n||=wx(t,Ex))??t}}(e),i=t.substring(0,t.indexOf(`.`));if([`card`,`features`,`migration`].includes(i))return r(`${t}`);switch(t){case`attribute`:return r(n===`main`?`editor.attribute_main`:n===`inner`?`editor.attribute_inner`:`editor.${t}`);case`primary_color`:case`secondary_color`:return r(`editor.color`);case`primary_unit`:case`secondary_unit`:return r(`editor.unit_of_measurement`);case`fan_style`:case`hvac_style`:case`preset_style`:case`swing_style`:return r(`editor.style`);default:return r(`editor.${t}`)}}function wx(e,t){try{return e.split(`.`).reduce((e,t)=>e[t],Tx[t])}catch{}}var Tx,Ex,e5=o((()=>{Tx={en:dx,"en-GB":gx,ar:yx},Ex=`en`}));e5(),l8(),v8();function t5(e){return p8[e.toLowerCase()]?.icon??`mdi:circle-medium`}function n5(e){return p8[e.toLowerCase()]?.path??`M12,11A1,1 0 0,0 11,12A1,1 0 0,0 12,13A1,1 0 0,0 13,12A1,1 0 0,0 12,11M12.5,2C17,2 17.11,5.57 14.75,6.75C13.76,7.24 13.32,8.29 13.13,9.22C13.61,9.42 14.03,9.73 14.35,10.13C18.05,8.13 22.03,8.92 22.03,12.5C22.03,17 18.46,17.1 17.28,14.73C16.78,13.74 15.72,13.3 14.79,13.11C14.59,13.59 14.28,14 13.88,14.34C15.87,18.03 15.08,22 11.5,22C7,22 6.91,18.42 9.27,17.24C10.25,16.75 10.69,15.71 10.89,14.79C10.4,14.59 9.97,14.27 9.65,13.87C5.96,15.85 2,15.07 2,11.5C2,7 5.56,6.89 6.74,9.26C7.24,10.25 8.29,10.68 9.22,10.87C9.41,10.39 9.73,9.97 10.14,9.65C8.15,5.96 8.94,2 12.5,2Z`}function r5(e){return m8[e]??m8.off}function i5(e){return h8[e]?.icon??`mdi:circle-medium`}function a5(e){return h8[e]?.path??`M16.95,16.95L14.83,14.83C15.55,14.1 16,13.1 16,12C16,11.26 15.79,10.57 15.43,10L17.6,7.81C18.5,9 19,10.43 19,12C19,13.93 18.22,15.68 16.95,16.95M12,5C13.57,5 15,5.5 16.19,6.4L14,8.56C13.43,8.21 12.74,8 12,8A4,4 0 0,0 8,12C8,13.1 8.45,14.1 9.17,14.83L7.05,16.95C5.78,15.68 5,13.93 5,12A7,7 0 0,1 12,5M12,2A10,10 0 0,0 2,12A10,10 0 0,0 12,22A10,10 0 0,0 22,12C22,6.47 17.5,2 12,2Z`}function o5(e){return g8[e.toLowerCase()]?.icon??`mdi:circle-medium`}function s5(e){return g8[e.toLowerCase()]?.path??`M12,8A4,4 0 0,0 8,12A4,4 0 0,0 12,16A4,4 0 0,0 16,12A4,4 0 0,0 12,8Z`}function c5(e){return _8[e.toLowerCase()]?.icon??`mdi:circle-medium`}function l5(e){return _8[e.toLowerCase()]?.path??`M12,10A2,2 0 0,0 10,12C10,13.11 10.9,14 12,14C13.11,14 14,13.11 14,12A2,2 0 0,0 12,10Z`}oo(),gs();function u5(e,t,n,r,i){if(!t?.icons?.[e])return;let a=t.icons[e].type,o=n.locale.language;switch(a){case`battery`:{let a=r(`icons.${e}.value`);if(!a)return;let o=n?.states[a];if(!o)return;let s=o.state,c=X.tryToNumber(t.icons[e].threshold);if(c!==void 0&&X.isNumeric(s)&&Number(s)>=c)return;let l=t.icons[e].state,u=l!=null&&[`charging`,`on`].includes(n?.states[l]?.state??``),d=ir(s,u),f=`var(${er(s)})`,p=``,m=t.icons[e].hide_label;m!==!0&&(p=X.isNumeric(s)?`${Math.round(Number(s))}${_i(n.locale)}%`:s);let h=m?void 0:i(`icons.${e}.label_color`);return{icon:d,color:f,label:p,labelColor:h}}case`fan-mode`:case`hvac-mode`:case`preset-mode`:case`swing-mode`:{let s=r(`icons.${e}.value`)??t.feature_entity??t.entity;if(!s||or(s)!==`climate`)return;let c=n?.states[s];if(!c)return;let l={"fan-mode":{mode:c.attributes.fan_mode,icon:t5,color:void 0},"hvac-mode":{mode:c.state,icon:e=>i5(e),color:e=>r5(e)},"preset-mode":{mode:c.attributes.preset_mode,icon:o5,color:void 0},"swing-mode":{mode:c.attributes.swing_mode,icon:c5,color:void 0}}[a],u=l.mode;if(!u)return;let d=l.icon(u),f=l.color?.(u),p=``,m=t.icons[e].hide_label;if(m!==!0){let e=`features.${a.replace(`-`,`_`)}s.${u}`;(p=Z(o,e))===e&&(p=u)}let h=m?void 0:i(`icons.${e}.label_color`);return{icon:d,color:f,label:p,labelColor:h}}case`template`:{let t=r(`icons.${e}.value`);return!t||typeof t!=`object`||!Object.keys(t).includes(`icon`)?void 0:{icon:t.icon,color:t.color??R.ui.iconColor,label:t.label??``,labelColor:t.label_color??void 0}}}}oo(),cx();const d5=(e,t)=>{if(!e||!t)return;let n=e.states[t];if(!n||n.state===`unavailable`||!X.isNumeric(n.state))return``;let r=e.locale,i=_r(n,e.entities[n.entity_id]);return gr(n.state,r,i)},f5=(e,t)=>{if(!e)return;let n=X.tryToNumber(t);if(n===void 0)return;let r=e.locale;return gr(n,r,void 0)};var p5,m5=o((()=>{p5={minMax:{indicator:`
      M-29.5 0
      A 29.5 29.5 0 0 0 29.5 0
      L 34.5 0
      A 34.5 34.5 0 0 1 -34.5 0
      L-34.5 0
      Z`},basePath:`M -32 0 A 32 32 0 1 1 32 0`,masks:{divider:{severity:{full:`
          M -29.5 0.045
          A 3.5 3.5 0 0 1 -35.391 -2.773
          A 35.5 35.5 0 0 1 35.391 -2.773
          A 3.5 3.5 0 0 1 29.5 0.0045
          A 29.5 29.5 0 0 0 -29.5 0.045
          Z`,small:`
          M -29.493 0.63
          A 2.25 2.25 0 0 1 -30.725 1
          L -33.226 1
          A 2.25 2.25 0 0 1 -35.475 -1.335
          A 35.5 35.5 0 0 1 35.465 -1.335
          A 2.25 2.25 0 0 1 33.226 1
          L 30.725 1
          A 2.25 2.25 0 0 1 29.493 0.63
          A 29.5 29.5 0 0 0 -29.493 0.63
          Z`},static:{full:`
          M -34.352 0
          A 3.5 3.5 0 0 1 -35.391 -2.773
          A 35.5 35.5 0 0 1 35.391 -2.773
          A 3.5 3.5 0 0 1 34.352 0
          L 32 0
          A 2.5 2.5 0 0 1 29.41 -2.305
          A 29.5 29.5 0 0 0 -29.41 -2.305
          A 2.5 2.5 0 0 1 -32 0
          L-34.352 0
          Z`,small:`
          M -30.725 0
          L -35.097 0
          A 2.25 2.25 0 0 1 -35.475 -1.335
          A 35.5 35.5 0 0 1 35.475 -1.335
          A 2.25 2.25 0 0 1 35.097 0
          L 30.725 0
          A 1.25 1.25 0 0 1 29.476 -1.2
          A 29.5 29.5 0 0 0 -29.476 -1.2
          A 1.25 1.25 0 0 1 -30.725 0
          Z`}},gauge:{flat:`
        M 29.5 -0
        A 29.5 29.5 180 0 0 -29.5 0
        L -34.5 0
        A -34.5 -34.5 180 0 1 34.5 -0
        L 34.5 -0
        Z`,full:`
        M -32 0
        A 2.5 2.5 0 0 1 -34.402 -2.594
        A 34.5 34.5 0 0 1 34.402 -2.594
        A 2.5 2.5 0 0 1 32 0
        A 2.5 2.5 0 0 1 29.41 -2.305
        A 29.5 29.5 0 0 0 -29.41 -2.305
        A 2.5 2.5 0 0 1 -32 0
        Z`,small:`
        M -33.226 0
        A 1.25 1.25 0 0 1 -34.476 -1.298
        A 34.5 34.5 0 0 1 34.476 -1.298
        A 1.25 1.25 0 0 1 33.226 0
        L 30.725 0
        A 1.25 1.25 0 0 1 29.476 -1.2
        A 29.5 29.5 0 0 0 -29.476 -1.2
        A 1.25 1.25 0 0 1 -30.725 0
        L -33.226 0
        Z`}},staticDividerPath:`M -32.5 0 A 32.5 32.5 0 0 1 32.5 0`,severity:{path:`M -32 0 A 32 32 0 1 0 32 0`,radius:32,dividerPath:`M -32.5 0 A 32.5 32.5 0 0 0 32.5 0`,dividerRadius:32.5}}})),h5,g5=o((()=>{h5={minMax:{indicator:`
      M-29.5 0
      A 29.5 29.5 0 0 0 29.5 0
      L 38 0
      A 38 38 0 0 1 -38 0
      L-38 0
      Z`,labelTextPath:`
      M 33.75 0
      A 33.75 33.75 0 0 1 -33.75 0`},basePath:`M -33.75 0 A 33.75 33.75 0 0 1 33.75 0`,masks:{divider:{severity:{full:`
          M -37.876 -3.429 
          A 38 38 0 0 1 37.876 -3.429
          A 4.25 4.25 0 0 1 29.398 -2.8147 
          A 29.5 29.5 0 0 0 -29.398 -2.8147 
          A 4.25 4.25 0 0 1 -37.876 -3.429
          Z`,small:`
          M -35.7977 0.9374 
          A 2.127 2.127 0 0 1 -37.979 -1.2593 
          A 38 38 0 0 1 37.979 -1.2593 
          A 2.127 2.127 0 0 1 35.7977 0.9374
          L 31.5452 0.826
          A 2.127 2.127 0 0 1 29.4748 -1.2129
          A 29.5 29.5 0 0 0 -29.4748 -1.2129 
          A 2.127 2.127 0 0 1 -31.5452 0.826 
          L -35.7977 0.9374 
          Z`},static:{full:`
          M -37.698 -4.785
          A 38 38 0 0 1  37.698 -4.785
          A 4.25 4.25 0 0 1 29.265 -3.715
          A 29.5 29.5 0 0 0 -29.265 -3.715
          A 4.25 4.25 0 0 1 -37.698 -4.785
          Z`,small:`
          M -35.81 0
          A 2.127 2.127 0 0 1 -37.933 -2.253
          A 38 38 0 0 1 37.933 -2.253
          A 2.127 2.127 0 0 1 35.81 0
          L 31.556 0
          A 2.127 2.127 0 0 1 29.433 -1.984
          A 29.5 29.5 0 0 0 -29.433 -1.984
          A 2.127 2.127 0 0 1 -31.556 0
          L -35.81 0
          Z`}},gauge:{flat:`
        M 29.5 -0
        A 29.5 29.5 180 0 0 -29.5 0
        L -38 0
        A -38 -38 180 0 1 38 -0
        L 38 -0
        Z`,full:`
        M -37.698 -4.785
        A 38 38 0 0 1  37.698 -4.785
        A 4.25 4.25 0 0 1 29.265 -3.715
        A 29.5 29.5 0 0 0 -29.265 -3.715
        A 4.25 4.25 0 0 1 -37.698 -4.785
        Z`,small:`
        M -35.81 0
        A 2.127 2.127 0 0 1 -37.933 -2.253
        A 38 38 0 0 1 37.933 -2.253
        A 2.127 2.127 0 0 1 35.81 0
        L 31.556 0
        A 2.127 2.127 0 0 1 29.433 -1.984
        A 29.5 29.5 0 0 0 -29.433 -1.984
        A 2.127 2.127 0 0 1 -31.556 0
        L -35.81 0
        Z`}},staticDividerPath:void 0,severity:{path:`M -33.75 0 A 33.75 33.75 0 1 0 33.75 0`,radius:33.75,dividerPath:`M -33.75 0 A 33.75 33.75 0 0 0 33.75 0`,dividerRadius:33.75}}})),_5,v5=o((()=>{m5(),g5(),_5={default:p5,equal:h5}}));cx(),v5();function y5(e,t,n,r,i,a){let o=e===`main`,s=`${o?``:`inner.`}${t}`,c=os(n,`${s}.type`);if(c===void 0)return;let l=a(`${s}.color`),u;if(c===`attribute`){let e=o?n?.entity:n?.entity2;if(!e)return;let t=os(n,`${s}.value`);if(typeof t!=`string`)return;let i=r?.states[e];if(!i)return;u=X.tryToNumber(i.attributes[t])}else if(c===`entity`){let e=os(n,`${s}.value`);if(typeof e!=`string`)return;let t=r?.states[e];if(!t)return;u=X.tryToNumber(t.state)}else if(c===`number`){let e=os(n,`${s}.value`);u=X.tryToNumber(e)}else c===`template`&&(u=X.tryToNumber(i(o?`${t}.value`:`inner.${t}.value`)));if(u==null)return;let d=function(e,t){let n=t(e);return n===``||po(n)?n:void 0}(`shapes.${e}_${t===`setpoint`?`setpoint_needle`:t}`,i);return{value:u,customColor:l,customShape:d}}function b5(e,t,n,r,i,a,o,s){let c=`${t}_indicator`,l=y5(e,c,n,r,i,a);if(!l)return;let u=e===`main`,d=`${u?``:`inner.`}${c}`,f={customColor:l.customColor,customShape:l.customShape};if(f.opacity=os(n,`${d}.opacity`),(u||_5[s].minMax.labelTextPath!==void 0)&&(os(n,`${d}.label`)??!1)){let e=l.value,t=os(n,`${d}.precision`);if(t!==void 0){let n=10**t;e=Math.round(e*n)/n}let i=f5(r,e),s=f;s.label={text:i,customColor:a(`${d}.label_color`),hasInner:o}}return{value:l.value,opts:f}}function x5(e,t,n,r,i){let a=y5(e,`setpoint`,t,n,r,i);if(!a)return;let o={customColor:a.customColor,customShape:a.customShape};if(e===`main`&&(t?.setpoint?.label??!1)){let e=a.value,r=os(t,`setpoint.precision`);if(r!==void 0){let t=10**r;e=Math.round(e*t)/t}let i=f5(n,e),s=o;s.label={text:i}}return{value:a.value,opts:o}}oo(),cx();function S5(e,t,n,r){let i=function(e,t){let n=e===`main`,r=n?`primary`:`secondary`;return{valueKey:n?`value`:`inner.value`,valueTextKey:`value_texts.${r}.value`,unitKey:`value_texts.${r}.unit_of_measurement`,unitBeforeValue:t?.value_texts?.[r]?.unit_before_value??!1,entity:n?t?.entity:t?.entity2,attribute:n?t?.attribute:t?.inner?.attribute}}(e,t),a=i.entity,o=i.attribute,s=r(i.valueKey),c=r(i.valueTextKey),l,u;a!==void 0&&(u=n.states[a]);let d=X.tryToNumber(s)??(o===void 0?X.tryToNumber(u?.state):X.tryToNumber(u?.attributes[o]));if(d===void 0){if(a&&!u)return{value:void 0,valueText:ix};if(u&&!Ei(u))return{value:void 0,valueText:ea};d=void 0}if(c===``)return{value:d,valueText:``};if(c!==void 0){if(X.isNumeric(c))l=f5(n,c)??``;else return{value:d,valueText:c}}else l=s!==void 0||o?f5(n,d)??``:a?d5(n,a)??``:``;let f=r(i.unitKey),p=f===``?``:f||(o?``:u?.attributes?.unit_of_measurement)||``;return i.unitBeforeValue?l=p===``?l:`${p} ${l}`:(p===`%`?p=`${_i(n.locale)}%`:p!==``&&(p=` ${p}`),l+=p),{value:d,valueText:l}}oo(),ox(),gs(),cx();function C5(e){w5(e),T5(e),e7(e),t7(e),n7(e),r7(e),function(e){e.leftIconData=u5(`left`,e._config,e.hass,e.getValueBound,e.getLightDarkModeColorBound),e.rightIconData=u5(`right`,e._config,e.hass,e.getValueBound,e.getLightDarkModeColorBound)}(e)}function w5(e){e.mainMin=X.toNumberOrDefault(e.getValue(`min`),R.values.min),e.mainMax=X.toNumberOrDefault(e.getValue(`max`),R.values.max),e.hasInnerGauge&&(e.innerMin=X.toNumberOrDefault(e.getValue(`inner.min`),e.mainMin),e.innerMax=X.toNumberOrDefault(e.getValue(`inner.max`),e.mainMax))}function T5(e){e.primaryValueAndValueText=S5(`main`,e._config,e.hass,e.getValueBound),e.secondaryValueAndValueText=S5(`inner`,e._config,e.hass,e.getValueBound),e.mainValue=e.primaryValueAndValueText?.value??e.mainMin,e.mainMinIndicator=b5(`main`,`min`,e._config,e.hass,e.getValueBound,e.getLightDarkModeColorBound,e.hasInnerGauge,e.gaugeLayout),e.mainMaxIndicator=b5(`main`,`max`,e._config,e.hass,e.getValueBound,e.getLightDarkModeColorBound,e.hasInnerGauge,e.gaugeLayout),e.mainSetpoint=x5(`main`,e._config,e.hass,e.getValueBound,e.getLightDarkModeColorBound),e.hasInnerGauge&&(e.innerValue=e.secondaryValueAndValueText?.value??e.innerMin,e.innerMinIndicator=b5(`inner`,`min`,e._config,e.hass,e.getValueBound,e.getLightDarkModeColorBound,e.hasInnerGauge,e.gaugeLayout),e.innerMaxIndicator=b5(`inner`,`max`,e._config,e.hass,e.getValueBound,e.getLightDarkModeColorBound,e.hasInnerGauge,e.gaugeLayout),e.innerSetpoint=x5(`inner`,e._config,e.hass,e.getValueBound,e.getLightDarkModeColorBound))}function E5(e,t,n,r,i){!e._initializedAnimatedElements.has(t)&&e._config?.animation_speed!==`off`?(e._initializedAnimatedElements.add(t),r(0),i.push(()=>r(n()))):r(n())}function e7(e){let t=[];if(E5(e,`mainNeedle`,()=>sx(e.mainValue,e.mainMin,e.mainMax),t=>{e.mainAngle=t},t),e.mainMinIndicator){let n=e.mainMinIndicator;E5(e,`mainMinIndicator`,()=>sx(n.value,e.mainMin,e.mainMax),t=>{e.mainMinIndicatorAngle=t},t)}if(e.mainMaxIndicator){let n=e.mainMaxIndicator;E5(e,`mainMaxIndicator`,()=>180-sx(n.value,e.mainMin,e.mainMax),t=>{e.mainMaxIndicatorAngle=t},t)}if(e.mainSetpoint){let n=e.mainSetpoint;E5(e,`mainSetpoint`,()=>sx(n.value,e.mainMin,e.mainMax),t=>{e.mainSetpointAngle=t},t)}e.hasInnerGauge&&E5(e,`innerNeedle`,()=>sx(e.innerValue,e.innerMin,e.innerMax),t=>{e.innerAngle=t},t),e.innerMinIndicator&&E5(e,`innerMinIndicator`,()=>sx(e.innerMinIndicator.value,e.innerMin,e.innerMax),t=>{e.innerMinIndicatorAngle=t},t),e.innerMaxIndicator&&E5(e,`innerMaxIndicator`,()=>180-sx(e.innerMaxIndicator.value,e.innerMin,e.innerMax),t=>{e.innerMaxIndicatorAngle=t},t),e.innerSetpoint&&E5(e,`innerSetpoint`,()=>sx(e.innerSetpoint.value,e.innerMin,e.innerMax),t=>{e.innerSetpointAngle=t},t),t.length>0&&xi(()=>{for(let e of t)e();e._pendingAnimationInit=!0,e.requestUpdate()})}function t7(e){let t=X.isNumeric(e.mainGradientResolution)?e.mainGradientResolution:R.gradient.resolution,n=!e.hasMainNeedle&&e.hasMainGradientBackground?e._config.gradient_background_opacity??R.gradient.backgroundOpacity:void 0,r=e.mainMinIndicator?.opts;r&&(r.angle=e.mainMinIndicatorAngle);let i=e.mainMaxIndicator?.opts;i&&(i.angle=e.mainMaxIndicatorAngle);let a={data:{min:e.mainMin,max:e.mainMax},background:``,min_indicator:r,max_indicator:i,unavailable:[ea,ix].includes(e.primaryValueAndValueText?.valueText??``)};if(e.usesGradientBackground(`main`)&&(a.background=e.getConicGradientString(`main`,e.mainMin,e.mainMax,t,n)),e.hasMainNeedle&&!e.hasMainGradient&&(a.background=e.getFlatArcConicGradientString(`main`,e.mainMin,e.mainMax)),!e.hasMainNeedle){let n=e.mainSeverityColorMode===`gradient`?e.getConicGradientString(`main`,e.mainMin,e.mainMax,t):e.computeSeverity(`main`,e.mainMin,e.mainMax,e.mainValue);a.severity={angle:e.mainAngle,color:n}}lx(e.mainGaugeData,a)||(e.mainGaugeData=a)}function n7(e){if(!e.hasInnerGauge||e.innerMin===void 0||e.innerMax===void 0)return;let t,n;e.innerMode!==`on_main`&&(t=X.isNumeric(e.innerGradientResolution)?e.innerGradientResolution:R.gradient.resolution,n=e.innerMode===`severity`&&e.hasInnerGradientBackground?e._config.inner?.gradient_background_opacity??R.gradient.backgroundOpacity:void 0);let r=e.innerMinIndicator?.opts;r&&(r.angle=e.innerMinIndicatorAngle);let i=e.innerMaxIndicator?.opts;i&&(i.angle=e.innerMaxIndicatorAngle);let a={data:{min:e.innerMin,max:e.innerMax},background:``,min_indicator:r,max_indicator:i,unavailable:[ea,ix].includes(e.secondaryValueAndValueText?.valueText??``)};if(e.usesGradientBackground(`inner`)&&(a.background=e.getConicGradientString(`inner`,e.innerMin,e.innerMax,t,n)),e.innerMode!==`severity`&&!e.hasInnerGradient&&(a.background=e.getFlatArcConicGradientString(`inner`,e.innerMin,e.innerMax)),e.innerMode===`severity`){let n=e.innerSeverityColorMode===`gradient`?e.getConicGradientString(`inner`,e.innerMin,e.innerMax,t):e.computeSeverity(`inner`,e.innerMin,e.innerMax,e.innerValue??e.innerMin);a.severity={angle:e.innerAngle,color:n}}lx(e.innerGaugeData,a)||(e.innerGaugeData=a)}function r7(e){let t=e.primaryValueAndValueText?.valueText,n=e.secondaryValueAndValueText?.valueText,r=e.hasMainNeedle?{angle:e.mainAngle,color:e.getLightDarkModeColor(`needle_color`),customShape:e.getValidatedSvgPath(`shapes.main_needle`)}:void 0,i=e.mainSetpoint?.opts;i&&(i.angle=e.mainSetpointAngle);let a=e.hasInnerGauge&&t6(e.innerMode)?{angle:e.innerAngle,color:e.getLightDarkModeColor(`inner.needle_color`),customShape:e.getValidatedSvgPath(`shapes.inner_needle`)}:void 0,o=e.innerSetpoint?.opts;o&&(o.angle=e.innerSetpointAngle);let s={mainNeedle:r,mainSetpoint:i,innerNeedle:a,innerSetpoint:o,primaryValueText:t?{text:t,color:e.getLightDarkModeColor(`value_texts.primary.color`),fontSizeReduction:e.getValue(`value_texts.primary.font_size_reduction`)}:void 0,secondaryValueText:n?{text:n,color:e.getLightDarkModeColor(`value_texts.secondary.color`)}:void 0};lx(e.valueElementsData,s)||(e.valueElementsData=s)}Tt(),yn();
/**
* @license
* Copyright 2018 Google LLC
* SPDX-License-Identifier: BSD-3-Clause
*/const Q=_n(class extends vn{constructor(e){if(super(e),e.type!==gn.ATTRIBUTE||e.name!==`class`||e.strings?.length>2)throw Error("`classMap()` can only be used in the `class` attribute and must be the only part in the attribute.")}render(e){return` `+Object.keys(e).filter((t=>e[t])).join(` `)+` `}update(e,[t]){if(this.st===void 0){this.st=/* @__PURE__ */ new Set,e.strings!==void 0&&(this.nt=new Set(e.strings.join(` `).split(/\s/).filter((e=>e!==``))));for(let e in t)t[e]&&!this.nt?.has(e)&&this.st.add(e);return this.render(t)}let n=e.element.classList;for(let e of this.st)e in t||(n.remove(e),this.st.delete(e));for(let e in t){let r=!!t[e];r===this.st.has(e)||this.nt?.has(e)||(r?(n.add(e),this.st.add(e)):(n.remove(e),this.st.delete(e)))}return ft}});E(),gs();function i7(e,t,n){var r;let i=t(`titles.${e}.value`);if(!i)return T;let a=n(`titles.${e}.color`)??R.ui.titleColor,o=t(`titles.${e}.font_size`);return o&&typeof(r=o)==`string`&&CSS.supports(`font-size`,r)||(o=e===`primary`?R.ui.titleFontSizePrimary:R.ui.titleFontSizeSecondary),C` <div
    class=${Q({title:!0,"primary-title":e===`primary`})}
    style=${k({color:a,"font-size":o})}
    .title=${i}
  >
    ${i}
  </div>`}Tt();
/**
* @license
* Copyright 2018 Google LLC
* SPDX-License-Identifier: BSD-3-Clause
*/const a7=e=>e??T,o7={basePath:`M -40 0 A 40 40 0 0 1 40 0`,minMax:{indicator:`
      M -32.3 0
      A 32.3 32.3 0 0 0 32.3 0
      L 47.7 0
      A 47.7 47.7 0 0 1 -47.7 0
      L-47.7 0
      Z`,labelTextPath:`
      M 40 0
      A 40 40 0 0 1 -40 0`,labelTextPathWithInner:`
      M 41 0
      A 41 41 0 0 1 -41 0`},masks:{flat:`
      M 32.5 -0
      A 32.5 32.5 180 0 0 -32.5 0
      L -47.5 0
      A -47.5 -47.5 180 0 1 47.5 -0
      L 47.5 -0
      Z`,full:`
      M -40 0
      A 7.5 7.5 0 0 1 -46.658 -8.906
      A 47.5 47.5 0 0 1 46.658 -8.906
      A 7.5 7.5 0 0 1 40 0
      A 7.5 7.5 0 0 1 31.925 -6.094
      A 32.5 32.5 0 0 0 -31.925 -6.094
      A 7.5 7.5 0 0 1 -40 0
      Z`,medium:`
      M -41.501 0
      A 5.62 5.62 0 0 1 -47.07 -6.374
      A 47.5 47.5 0 0 1 47.07 -6.374
      A 5.62 5.62 0 0 1 41.501 0
      L 37.703 0
      A 5.62 5.62 0 0 1 32.145 -4.791
      A 32.5 32.5 0 0 0 -32.145 -4.791
      A 5.62 5.62 0 0 1 -37.703 0
      L -41.501 0
      Z`,small:`
      M -43.58 0
      A 3.758 3.758 0 0 1 -47.324 -4.081
      A 47.5 47.5 0 0 1 47.324 -4.081
      A 3.758 3.758 0 0 1 43.58 0
      L 36.063 0
      A 3.758 3.758 0 0 1 32.325 -3.369
      A 32.5 32.5 0 0 0 -32.325 -3.369
      A 3.758 3.758 0 0 1 -36.063 0
      L -43.58 0
      Z`},severitySolid:{path:`M -40 0 A 40 40 0 1 0 40 0`,radius:40}},s7={basePath:`M -43.25 0 A 43.25 43.25 0 0 1 43.25 0`,minMax:{indicator:`
      M -38.8 0
      A 38.8 38.8 0 0 0 38.8 0
      L 47.7 0
      A 47.7 47.7 0 0 1 -47.7 0
      L-47.7 0
      Z`,labelTextPath:`
      M 43.25 0
      A 43.25 43.25 0 0 1 -43.25 0`,labelTextPathWithInner:`
      M 43.25 0
      A 43.25 43.25 0 0 1 -43.25 0`},masks:{flat:`
      M -39 0 
      L -47.5 0 
      A 47.5 47.5 0 0 1 47.5 0
      L 39 0
      A 39 39 0 0 0 -39 0
      Z`,full:`
      M -47.27 -4.668
      A 47.5 47.5 0 0 1 47.27 -4.668
      A 4.25 4.25 0 0 1 38.811 -3.832
      A 39 39 0 0 0 -38.811 -3.832
      A 4.25 4.25 0 0 1 -47.27 -4.668
      Z`,medium:`
      M -44.189 0
      A 3.195 3.195 0 0 1 -47.376 -3.426
      A 47.5 47.5 0 0 1 47.376 -3.426
      A 3.195 3.195 0 0 1 44.189 0
      L 42.074 0
      A 3.195 3.195 0 0 1 38.888 -2.954
      A 39 39 0 0 0 -38.888 -2.954
      A 3.195 3.195 0 0 1 -42.074 0
      L -44.189 0
      Z`,small:`
      M -45.324 0
      A 2.126 2.126 0 0 1 -47.448 -2.226
      A 47.5 47.5 0 0 1 47.448 -2.226
      A 2.126 2.126 0 0 1 45.324 0
      L 41.071 0
      A 2.126 2.126 0 0 1 38.948 -2.016
      A 39 39 0 0 0 -38.948 -2.016
      A 2.126 2.16 0 0 1 -41.071 0
      L -45.324 0
      Z`},severitySolid:{path:`M -43.25 0 A 43.25 43.25 0 1 0 43.25 0`,radius:43.25}},c7={default:o7,equal:s7},l7={default:{positive:{flat:`
      M -32.5 -0 
      L -47.5 0
      A 47.5 47.5 0 0 1 -47.4837 -1.2434
      L -32.4889 -0.8508
      A 32.5 32.5 0 0 0 -32.5 0
      Z`,full:`
      M -32.0726 5.2562 
      A 7.5 7.5 1.5 0 0 -46.8751 7.6816 
      A 47.5 47.5 1.5 0 0 -46.658 8.906 
      A 7.5 7.5 3 0 1 -31.924 6.094 
      A 32.5 32.5 1.5 0 1 -32.0726 5.2562 
      Z`,medium:`
      M -32.145 4.791
      A 5.62 5.62 0 0 0 -37.703 0
      L -41.501 0
      A 5.62 5.62 0 0 0 -47.07 6.374
      A 47.5 47.5 0 0 1 -47.2207 5.1397
      A 5.62 5.62 -1.5 0 1 -41.4868 -1.0864
      L -37.6901 -0.9869
      A 5.62 5.62 -1.5 0 1 -32.2594 3.9479 
      A 32.5 32.5 0 0 0 -32.145 4.791
      Z`,small:`
      M -32.325 3.369
      A 3.758 3.758 0 0 0 -36.063 0
      L -43.58 0
      A 3.758 3.758 0 0 0 -47.324 4.081
      A 47.5 47.5 0 0 1 -47.4146 2.8408
      A 3.758 3.758 0 0 1 -43.5651 -1.1408
      L -36.0506 -0.944 
      A 3.758 3.758 0 0 1 -32.4021 2.5217 
      A 32.5 32.5 0 0 0 -32.325 3.369
      Z`},negative:{flat:`
      M -32.4889 0.8508 
      L -47.4837 1.2434 
      A 47.5 47.5 0 0 1 -47.5 0 
      L -32.5 -0 
      A 32.5 32.5 0 0 0 -32.4889 0.8508 
      Z`,full:`
      M -31.924 -6.094
      A 32.5 32.5 0 0 0 -32.406 -2.471
      A 8.526 8.526 0 0 1 -47.283 -4.532
      A 47.5 47.5 0 0 1 -46.658 -8.906
      A 7.5 7.5 0 0 0 -31.924 -6.094 
      Z`,medium:`
      M -32.145 -4.791
      A 5.62 5.62 0 0 1 -37.703 0
      L -41.501 0
      A 5.62 5.62 0 0 1 -47.07 -6.374
      A 47.5 47.5 0 0 0 -47.2207 -5.1397
      A 5.62 5.62 -1.5 0 0 -41.4868 1.0864
      L -37.6901 0.9869
      A 5.62 5.62 -1.5 0 0 -32.2594 -3.9479 
      A 32.5 32.5 0 0 1 -32.145 -4.791
      Z`,small:`
      M -32.325 -3.369
      A 3.758 3.758 0 0 1 -36.063 0
      L -43.58 0
      A 3.758 3.758 0 0 1 -47.324 -4.081
      A 47.5 47.5 0 0 0 -47.4146 -2.8408
      A 3.758 3.758 0 0 0 -43.5651 1.1408
      L -36.0506 0.944 
      A 3.758 3.758 0 0 0 -32.4021 -2.5217 
      A 32.5 32.5 0 0 1 -32.325 -3.369
      Z`}},equal:{positive:{flat:`
      M -39 -0 
      L -47.5 -0 
      A 47.5 47.5 0 0 1 -47.4837 -1.2434 
      L -38.9866 -1.0209 
      A 39 39 0 0 0 -39 -0 
      Z`,full:`
      M -38.898 2.8147 
      A 4.25 4.25 181.5 0 0 -47.376 3.429 
      A 39 39 181.5 0 0 -47.27 4.668 
      A 4.25 4.25 183 0 1 -38.811 3.832 
      A 29.5 29.5 181.5 0 0 -38.898 2.8147 
      Z`,medium:`
      M -38.888 2.954 
      A 3.195 3.195 0 0 0 -42.074 0 
      L -44.189 0 
      A 3.195 3.195 0 0 0 -47.376 3.426 
      A 47.5 47.5 0 0 1 -47.4494 2.1847 
      A 3.195 3.195 0 0 1 -44.1739 -1.1567 
      L -42.0596 -1.1014 
      A 3.195 3.195 0 0 1 -38.952 1.935 
      A 39 39 0 0 1 -38.888 2.954
      Z`,small:`
      M -38.948 2.016 
      A 2.126 2.16 0 0 0 -41.071 0 
      L -45.324 0 
      A 2.126 2.126 0 0 0 -47.448 2.226 
      A 47.5 47.5 0 0 1 -47.49 0.9832 
      A 2.126 2.126 1.5 0 1 -45.3085 -1.1864 
      L -41.0569 -1.0751 
      A 2.126 2.126 0 0 1 -38.9874 0.9958 
      A 39 39 0 0 1 -38.948 2.016
      Z`},negative:{flat:`
      M -39 0 
      L -47.5 0 
      A 47.5 47.5 0 0 0 -47.4837 1.2434 
      L -38.9866 1.0209 
      A 39 39 0 0 1 -39 0 
      Z`,full:`
      M -38.898 -2.8147 
      A 4.25 4.25 0 0 1 -47.376 -3.429 
      A 39 39 0 0 1 -47.27 -4.668 
      A 4.25 4.25 0 0 0 -38.811 -3.832 
      A 29.5 29.5 0 0 1 -38.898 -2.8147 
      Z`,medium:`
      M -38.888 -2.954 
      A 3.195 3.195 0 0 1 -42.074 0 
      L -44.189 0 
      A 3.195 3.195 0 0 1 -47.376 -3.426 
      A 47.5 47.5 0 0 0 -47.4494 -2.1847 
      A 3.195 3.195 0 0 0 -44.1739 1.1567 
      L -42.0596 1.1014 
      A 3.195 3.195 0 0 0 -38.952 -1.935 
      A 39 39 0 0 0 -38.888 -2.954 
      Z`,small:`
      M -38.948 -2.016 
      A 2.126 2.16 0 0 1 -41.071 0 
      L -45.324 0 
      A 2.126 2.126 0 0 1 -47.448 -2.226 
      A 47.5 47.5 0 0 0 -47.49 -0.9832 
      A 2.126 2.126 1.5 0 0 -45.3085 1.1864 
      L -41.0569 1.0751 
      A 2.126 2.126 0 0 0 -38.9874 -0.9958 
      A 39 39 0 0 0 -38.948 -2.016 
      Z`}}};E(),Cn();function u7(e,t){return w`
    <g clip-path="url(#${e}-conic-gradient)">
      <foreignObject
        x="-50"
        y="-50"
        width="100"
        height="100"
      >
        <div
          xmlns="http://www.w3.org/1999/xhtml"
          style=${k({width:`100%`,height:`100%`,background:`conic-gradient(from -90deg, ${t})`})}
        ></div>
      </foreignObject>
    </g>`}E(),Cn();function d7(e,t,n){return w`
    <g clip-path="url(#${e}-conic-gradient)">
      <g clip-path="url(#${e}-severity-gradient-value)">
        <g clip-path=${a7(t?`url(#${e}-severity-rounding)`:void 0)}>
          <foreignObject x="-50" y="-50" width="100" height="100">
            <div
              xmlns="http://www.w3.org/1999/xhtml"
              style=${k({width:`100%`,height:`100%`,background:`conic-gradient(from -90deg, ${n})`})}
            ></div>
          </foreignObject>
        </g>
      </g>
    </g>`}E(),Cn(),v5(),gs();const f7=(e,t)=>e===`main`?c7[t].minMax.indicator:_5[t].minMax.indicator,p7=(e,t,n)=>e===`inner`?_5[t].minMax.labelTextPath:n?c7[t].minMax.labelTextPathWithInner:c7[t].minMax.labelTextPath;function m7(e,t,n,r,i,a){let{angle:o,customColor:s,opacity:c,customShape:l,label:u}=a,d=n===`min`?o:o*-1,f=u?p7(e,t,u.hasInner):void 0,p,m;return f&&(p=n===`min`?d-5:d+5,m=n===`min`?`100%`:`0%`),w`
    <g clip-path=${a7(r?`url(#${e}-rounding)`:void 0)}>
      <g 
        class=${Q({"slow-transition":i===`normal`,"normal-transition":i===`fast`})} 
        style=${k({transform:`rotate(${d}deg)`,transformOrigin:`0px 0px`})}
      >
        <path
          d=${l??f7(e,t)}
          style=${k({fill:s??R.ui.minMaxIndicators.fill,"fill-opacity":c??R.ui.minMaxIndicators.opacity,stroke:`var(--${e}-${n}-indicator-stroke-color)`,"stroke-width":`var(--${e}-${n}-indicator-stroke-width)`})}
        ></path>
      </g>

      ${u&&f?w`
          <g
            class=${Q({"slow-transition":i===`normal`,"normal-transition":i===`fast`})} 
            id="${e}-${n}-indicator-label-group" 
            transform="rotate(${p} 0 0)"
            >
            <path
              id="${e}-${n}-indicator-label-path"
              d="${f}"
              style=${k({fill:`none`})}>
          
            > </path>

            <text
              class="label-text"
              id="${e}-${n}-indicator-label"
              style=${k({fill:u.customColor??R.ui.minMaxIndicators.labelColor,"text-anchor":n===`min`?`end`:void 0,stroke:`var(--${e}-${n}-indicator-label-stroke-color)`,"stroke-width":`var(--${e}-${n}-indicator-label-stroke-width)`,"paint-order":`stroke`})}
              dominant-baseline="middle"
            >
              <textPath
                href=${`#${e}-${n}-indicator-label-path`}
                startOffset="${m}"
              >
                ${u.text}
              </textPath>
            </text>
          </g>`:T}
    </g>`}E();const h7=y`
  .fast-transition {
    transition: all 0.5s ease 0s;
  }

  .normal-transition {
    transition: all 1s ease 0s;
  }

  .slow-transition {
    transition: all 1.5s ease 0s;
  }
`;E(),Cn(),m5(),g5();const g7={main:{default:o7.severitySolid,equal:s7.severitySolid},inner:{default:p5.severity,equal:h5.severity}};function _7(e,t,n,r,i,a,o){let s={"fast-transition":n.mode!==`gradient`&&a===`fast`,"normal-transition":n.mode!==`gradient`&&a===`normal`},c;return c=n.fromCenter?w`
      <g transform="rotate(-90)" class=${Q(s)}>
        <circle
          class=${Q({[`${e}-severity-gauge-${r}`]:!0,...s})}
          r="${g7[e][r].radius}"
          stroke=${t.color}
          pathLength="360"
          stroke-dasharray=${o.dashArray}
          stroke-dashoffset=${o.dashOffset}
        ></circle>
      </g>`:w`
        <g
          class=${Q(s)}
          style=${k({transform:`rotate(${t.angle}deg)`,transformOrigin:`0px 0px`})}
        >
          <path
            class="${e}-severity-gauge-${r}"
            style=${k({stroke:t.color})}
            d="${g7[e][r].path}"
          ></path>
        </g>`,w`
    <g clip-path=${a7(i?`url(#${e}-rounding)`:void 0)}>
      <g clip-path=${a7(i?`url(#${e}-severity-rounding)`:void 0)}>
        ${c}
      </g>
    </g>`}E();const v7={severityRoundAngle:0,severityGradientValueClippath:``,severityCenteredDashArray:``,severityCenteredDashOffset:0};var y7=class extends en{constructor(...e){super(...e),this.isRounded=!1,this.severityRoundAngle=0,this.severityGradientValueClippath=``,this.severityCenteredDashArray=``,this.severityCenteredDashOffset=0}willUpdate(e){super.willUpdate(e),e.has(`config`)&&this.updateConfig(),e.has(`data`)&&this.updateData()}updateData(){Object.assign(this,b7(this.gaugeConfig,this.gaugeData))}};function b7(e,t){if(e.mode!==`severity`)return v7;let n=e.severity,r=t.severity?.angle;if(!n||r==null)return v7;let i=n.fromCenter&&r<90?r:-180+r,a,o,s;if(a=n.mode===`gradient`?x7(r,n.fromCenter):``,n.fromCenter){if(r<90){let e=90-r;o=`${e} ${360-e+.01}`,s=e}else{let e=r-90;o=`${e} ${360-e+.01}`,s=0}}else o=``,s=0;return{severityRoundAngle:i,severityGradientValueClippath:a,severityCenteredDashArray:o,severityCenteredDashOffset:s}}function x7(e,t){let n=Math.PI-Math.max(0,Math.min(180,e))*Math.PI/180,r=+(50*Math.cos(n)).toFixed(3),i=+(-50*Math.sin(n)).toFixed(3);return t&&e==90?``:t?[`M 0 0`,`L 0 -50`,`A 50 50 0 0 ${e<=90?0:1} ${r} ${i}`,`L 0 0`,`Z`].join(` `):[`M 0 0`,`L -50 0`,`A 50 50 0 0 1 ${r} ${i}`,`L 0 0`,`Z`].join(` `)}function $(e,t,n,r){var i=arguments.length,a=i<3?t:r===null?r=Object.getOwnPropertyDescriptor(t,n):r,o;if(typeof Reflect==`object`&&typeof Reflect.decorate==`function`)a=Reflect.decorate(e,t,n,r);else for(var s=e.length-1;s>=0;s--)(o=e[s])&&(a=(i<3?o(a):i>3?o(t,n,a):o(t,n))||a);return i>3&&a&&Object.defineProperty(t,n,a),a}E(),Cn();let S7=class extends y7{get gaugeConfig(){return this.config}get gaugeData(){return this.data}render(){let e=this.config.layout,t=this.config.mode===`severity`,n=this.config.severity,r=this.data.severity,i=t&&n&&r,a=(t&&n?.withGradientBackground||this.config.mode===`gradient-arc`||this.config.mode===`flat-arc`)&&this.data.background,o=i&&[`basic`,`interpolation`].includes(n?.mode??``),s=i&&n.mode===`gradient`,c=i&&n.withGradientBackground&&!(n.fromCenter&&r.angle===90);return C`
      <svg
        version="1.1"
        xmlns="http://www.w3.org/2000/svg"
        xmlns:xlink="http://www.w3.org/1999/xlink"
        xmlns:xhtml="http://www.w3.org/1999/xhtml"
        id="main-gauge"
        viewBox="-50 -50 100 50"
        style=${k({filter:this.data.unavailable?`grayscale(1)`:void 0})}
      >
        <defs>
          <clipPath id="main-rounding" x="-50" y="-50" width="100" height="50">
            <path d=${this.roundMask} />
          </clipPath>

          <clipPath
            id="main-conic-gradient"
            x="-50"
            y="-50"
            width="100"
            height="50"
          >
            <path d=${this.roundMask??c7[e].masks.flat} />
          </clipPath>

          <clipPath
            id="main-severity-gradient-value"
            x="-50"
            y="-50"
            width="100"
            height="50"
          >
            <path d=${this.severityGradientValueClippath} />
          </clipPath>

          <clipPath
            id="main-severity-rounding"
            x="-50"
            y="-50"
            width="100"
            height="50"
          >
            <path
              d=${this.roundMask}
              transform="rotate(${this.severityRoundAngle} 0 0)"
            />
          </clipPath>
        </defs>

        ${t?w`
              <path
                class=${`main-background-${e}`}
                style=${k({stroke:n.withGradientBackground?`var(--main-base-color, #ffffff)`:`var(--main-base-color, var(--primary-background-color))`})}
                d=${c7[e].basePath}
                clip-path=${a7(this.isRounded?`url(#main-rounding)`:void 0)}
              ></path>`:T}
        ${a?u7(`main`,this.data.background):T}
        ${o?_7(`main`,r,n,e,this.isRounded,this.config.animation_speed,{dashArray:this.severityCenteredDashArray,dashOffset:this.severityCenteredDashOffset}):T}
        ${s?d7(`main`,this.isRounded,r.color):T}
        ${c?w`
              <g
                id="main-marker"
                class=${Q({"fast-transition":n.mode!==`gradient`&&this.config.animation_speed===`fast`,"normal-transition":n.mode!==`gradient`&&this.config.animation_speed===`normal`})}
                style=${k({transform:`rotate(${r.angle}deg)`,transformOrigin:`0px 0px`})}
              >
                <path
                  class="main-marker"
                  d=${n.fromCenter&&r.angle<90?this.markerShape?.negative:this.markerShape?.positive}
                ></path>
              </g>`:T}
        ${this.data.min_indicator?m7(`main`,e,`min`,this.isRounded,this.config.animation_speed,this.data.min_indicator):T}
        ${this.data.max_indicator?m7(`main`,e,`max`,this.isRounded,this.config.animation_speed,this.data.max_indicator):T}
      </svg>
    `}updateConfig(){let e=this.config.layout,t=this.config.round;if(this.isRounded=t!=null&&t!==`off`,!this.isRounded){this.roundMask=void 0,this.markerShape={negative:l7[e].negative.flat,positive:l7[e].positive.flat};return}let n=c7[e];t===`full`?(this.roundMask=n.masks.full,this.markerShape={negative:l7[e].negative.full,positive:l7[e].positive.full}):t===`medium`?(this.roundMask=n.masks.medium,this.markerShape={negative:l7[e].negative.medium,positive:l7[e].positive.medium}):(this.roundMask=n.masks.small,this.markerShape={negative:l7[e].negative.small,positive:l7[e].positive.small})}static get styles(){return[h7,y`
        :host {
          display: block;
          width: 100%;
          height: 100%;
          pointer-events: none;
        }

        .main-background-default {
          fill: none;
          stroke-width: 15;
        }

        .main-background-equal {
          fill: none;
          stroke-width: 8.5;
        }

        .main-severity-gauge-default {
          fill: none;
          stroke-width: 15;
        }

        .main-severity-gauge-equal {
          fill: none;
          stroke-width: 8.5;
        }

        .main-marker {
          fill: var(--main-severity-marker, var(--card-background-color));
        }

        .segment {
          fill: none;
          stroke-width: 15;
        }

        .label-text {
          font-size: 5px;
          font-weight: 600;
          direction: ltr;
          dominant-baseline: middle;
        }
      `]}};$([D({attribute:!1})],S7.prototype,`config`,void 0),$([D({attribute:!1})],S7.prototype,`data`,void 0),S7=$([rn(`gauge-card-pro-main-gauge`)],S7),E(),hn(),Cn(),v5();let C7=class extends y7{constructor(...e){super(...e),this.severityDividerCenteredDashArray=``,this.severityDividerCenteredDashOffset=0}get gaugeConfig(){return this.config}get gaugeData(){return this.data}willUpdate(e){if(super.willUpdate(e),this.severityCenteredDashArray){let e=this.data.severity.angle;this.severityDividerCenteredDashArray=e<90?`${90-(e-1.5)} ${360-(90-(e-1.5))}`:`${e+1.5-90} ${360-(e+1.5-90)}`,this.severityDividerCenteredDashOffset=e<90?90-(e-1.5):0}else this.severityDividerCenteredDashArray=``,this.severityDividerCenteredDashOffset=0}render(){let e=this.config.layout,t=this.config.mode===`severity`,n=this.config.severity,r=this.data.severity,i=t&&n&&r,a=(t&&n?.withGradientBackground||this.config.mode===`gradient-arc`||this.config.mode===`flat-arc`)&&this.data.background,o=i&&[`basic`,`interpolation`].includes(n?.mode??``),s=i&&n.mode===`gradient`;return C`
      <svg
        version="1.1"
        xmlns="http://www.w3.org/2000/svg"
        xmlns:xlink="http://www.w3.org/1999/xlink"
        xmlns:xhtml="http://www.w3.org/1999/xhtml"
        id="inner-gauge"
        viewBox="-50 -50 100 50"
        style=${k({filter:this.data.unavailable?`grayscale(1)`:void 0})}
      >
        <defs>
          <clipPath id="inner-rounding" x="-50" y="-50" width="100" height="50">
            <path d="${this.roundMask}" />
          </clipPath>

          <clipPath
            id="inner-divider-rounding"
            x="-50"
            y="-50"
            width="100"
            height="50"
          >
            <path d="${this.roundMaskDivider}" />
          </clipPath>

          <clipPath
            id="inner-conic-gradient"
            x="-50"
            y="-50"
            width="100"
            height="50"
          >
            <path
              d="${this.roundMask??_5[e].masks.gauge.flat}"
            />
          </clipPath>

          <clipPath
            id="inner-severity-gradient-value"
            x="-50"
            y="-50"
            width="100"
            height="50"
          >
            <path d="${this.severityGradientValueClippath}" />
          </clipPath>

          <clipPath
            id="inner-severity-rounding"
            x="-50"
            y="-50"
            width="100"
            height="50"
          >
            <path
              d="${this.roundMask}"
              transform="rotate(${this.severityRoundAngle} 0 0)"
            />
          </clipPath>

          <clipPath
            id="inner-severity-divider-rounding"
            x="-50"
            y="-50"
            width="100"
            height="50"
          >
            <path
              d="${this.roundMaskDivider}"
              transform="rotate(${this.severityRoundAngle} 0 0)"
            />
          </clipPath>
        </defs>

        ${([`flat-arc`,`gradient-arc`].includes(this.config.mode)||this.config.severity?.withGradientBackground)&&e==="default"?w`
              <path
                class="inner-gauge-divider-${e}"
                d=${_5[e].staticDividerPath}
                clip-path=${a7(this.isRounded?`url(#inner-divider-rounding)`:void 0)}
              ></path>`:T}
        ${n?.withGradientBackground?w`
              <path
                class="inner-base inner-base-${e}"
                d=${_5[e].basePath}
                clip-path=${a7(this.isRounded?`url(#inner-rounding)`:void 0)}
              ></path>`:T}
        ${a?u7(`inner`,this.data.background):T}
        ${t&&r?.angle?w`
              <g clip-path=${a7(this.isRounded?`url(#inner-divider-rounding)`:void 0)}>
                <g clip-path=${a7(this.isRounded&&t?`url(#inner-severity-divider-rounding)`:void 0)}>
                  ${n?.fromCenter?r.angle===90?T:w`
                          <g transform="rotate(-90)">
                            <circle
                              class=${Q({[`inner-gauge-divider-${e}`]:!0,"fast-transition":n.mode!==`gradient`&&this.config.animation_speed===`fast`,"normal-transition":n.mode!==`gradient`&&this.config.animation_speed===`normal`})}
                              r=${_5[e].severity.dividerRadius}
                              pathLength="360"
                              stroke-dasharray="${this.severityDividerCenteredDashArray}"
                              stroke-dashoffset="${this.severityDividerCenteredDashOffset}"
                            ></circle>
                          </g>`:r.angle>0?w`
                          <g
                            class=${Q({"fast-transition":n.mode!==`gradient`&&this.config.animation_speed===`fast`,"normal-transition":n.mode!==`gradient`&&this.config.animation_speed===`normal`})}
                            style=${k({transform:`rotate(${Math.min(r.angle+1.5,180)}deg)`,transformOrigin:`0px 0px`})}
                          >
                            <path
                              class="inner-gauge-divider-${e}"
                              d=${_5[e].severity.dividerPath}
                            ></path>
                          </g>`:T}
                </g>
              </g>`:T}
        ${o?_7(`inner`,r,n,this.config.layout,this.isRounded,this.config.animation_speed,{dashArray:this.severityCenteredDashArray,dashOffset:this.severityCenteredDashOffset}):T}
        ${s?d7(`inner`,this.isRounded,r.color):T}
        ${this.data.min_indicator?m7(`inner`,e,`min`,this.isRounded,this.config.animation_speed,this.data.min_indicator):T}
        ${this.data.max_indicator?m7(`inner`,e,`max`,this.isRounded,this.config.animation_speed,this.data.max_indicator):T}
      </svg>
    `}updateConfig(){let e=this.config.layout,t=this.config.round;if(this.isRounded=t!=null&&t!==`off`,!this.isRounded){this.roundMask=void 0,this.roundMaskDivider=void 0;return}let n=_5[e];this.roundMask=t===`full`?n.masks.gauge.full:n.masks.gauge.small;let r=this.config.mode===`severity`?n.masks.divider.severity:n.masks.divider.static;this.roundMaskDivider=t===`full`?r.full:r.small}static get styles(){return[h7,y`
        :host {
          display: block;
          width: 100%;
          height: 100%;
          pointer-events: none;
        }

        #inner-gauge {
          position: relative;
          top: 0;
        }

        .inner-base {
          fill: none;
          stroke: var(--inner-base-color, #ffffff);
        }

        .inner-base-default {
          stroke-width: 5;
        }

        .inner-base-equal {
          stroke-width: 8.5;
        }

        .inner-severity-gauge-default {
          fill: none;
          stroke-width: 5;
        }

        .inner-gauge-divider-default {
          fill: none;
          stroke-width: 6;
          stroke: var(--card-background-color);
        }

        .inner-severity-gauge-equal {
          fill: none;
          stroke-width: 8.5;
        }

        .inner-gauge-divider-equal {
          fill: none;
          stroke-width: 8.5;
          stroke: var(--card-background-color);
        }

        .segment {
          fill: none;
          stroke-width: 5;
        }

        .label-text {
          font-size: 5px;
          font-weight: 600;
          direction: ltr;
          dominant-baseline: middle;
        }
      `]}};$([D({attribute:!1})],C7.prototype,`config`,void 0),$([D({attribute:!1})],C7.prototype,`data`,void 0),C7=$([rn(`gauge-card-pro-inner-gauge`)],C7);const w7=/^\S+:\S+$/,T7=e=>typeof e==`string`&&w7.test(e.trim()),E7=e=>typeof e==`string`&&e.startsWith(`icon(`)&&e.endsWith(`)`),e9=e=>E7(e)?e.slice(5,-1):e;E(),hn(),Cn(),oo(),gs();const t9=(e,t)=>({stroke:t?`var(--${e}-needle-stroke-color, ${t.color})`:`var(--${e}-needle-stroke-color)`,"stroke-width":t?`var(--${e}-needle-stroke-width, ${t.width})`:`var(--${e}-needle-stroke-width)`,...t?.linejoin?{"stroke-linejoin":t.linejoin}:{}});let n9=class extends en{constructor(...e){super(...e),this._primaryValueText=``,this._secondaryValueText=``,this.primaryValueTextHasTapAction=!1,this.isPrimaryValueTextInteractive=!1,this.secondaryValueTextHasTapAction=!1,this.isSecondaryValueInteractive=!1}willUpdate(e){e.has(`config`)&&(this.primaryValueTextHasTapAction=ha(this.config.primaryValueText.tapAction),this.isPrimaryValueTextInteractive=this.primaryValueTextHasTapAction||ha(this.config.primaryValueText.holdAction)||ha(this.config.primaryValueText.doubleTapAction),this.secondaryValueTextHasTapAction=ha(this.config.secondaryValueText.tapAction),this.isSecondaryValueInteractive=this.secondaryValueTextHasTapAction||ha(this.config.secondaryValueText.holdAction)||ha(this.config.secondaryValueText.doubleTapAction))}render(){let e=a6[this.config.needle_style][this.config.layout],t=i6[this.config.needle_style][this.config.layout],n=this.data.mainSetpoint?.label?`setpointWithLabel`:`setpoint`,r=this.config.innerGaugeMode===`on_main`?`setpointOnMain`:`setpoint`,i=this.data.mainSetpoint?.customShape?void 0:t?.main?.[n],a=this.data.innerSetpoint?.customShape?void 0:t?.inner?.[r],o=`
      ${40-Math.min(Math.max(this.data.primaryValueText?.fontSizeReduction??0,0),15)}%`;return C`
      <svg id="pointers" viewBox="-50 -50 100 50">
        ${this.config.mainNeedle&&this.data.mainNeedle?w`
                <path
                  class=${Q({"fast-transition":this.config.animation_speed===`fast`,"normal-transition":this.config.animation_speed===`normal`})}
                  d=${this.data.mainNeedle.customShape??this.config.mainNeedle.svg}
                  style=${k({transform:`rotate(${this.data.mainNeedle.angle}deg)`,fill:this.data.mainNeedle.color??R.ui.needleColor,...t9(`main`,this.config.mainNeedle.stroke)})}
                ></path>`:T}
        ${this.data.mainSetpoint?w`
                ${this.data.mainSetpoint.label?w`
                      <g 
                        class="label-group"
                        id="main-setpoint-group">
                        <rect 
                          class="label-pill"
                          id="main-setpoint-pill"
                        ></rect>
                        <text
                          class="label-text normal-transition"
                          id="main-setpoint-label"
                          style=${k({fill:`var(--main-setpoint-text-color, ${this.data.mainSetpoint.customColor??R.ui.setpointNeedleColor})`,"text-anchor":`middle`})}
                          dominant-baseline="middle"
                        >
                          ${this.data.mainSetpoint.label.text}
                        </text>
                      </g>`:T}
                <path
                  class=${Q({"fast-transition":this.config.animation_speed===`fast`,"normal-transition":this.config.animation_speed===`normal`})}
                  d=${this.data.mainSetpoint.customShape??e.main[n]}
                  style=${k({transform:`rotate(${this.data.mainSetpoint.angle}deg)`,fill:this.data.mainSetpoint.customColor??R.ui.setpointNeedleColor,...t9(`main-setpoint`,i)})}
                ></path>`:T}
        ${this.config.innerNeedle&&this.data.innerNeedle?w`
                <path
                  class=${Q({"fast-transition":this.config.animation_speed===`fast`,"normal-transition":this.config.animation_speed===`normal`})}
                  d=${this.data.innerNeedle.customShape??this.config.innerNeedle.svg}
                  style=${k({transform:`rotate(${this.data.innerNeedle.angle}deg)`,fill:this.data.innerNeedle.color??R.ui.needleColor,...t9(`inner`,this.config.innerNeedle.stroke)})}
                ></path>`:T}
        ${this.data.innerSetpoint?w`
                <path
                  class=${Q({"fast-transition":this.config.animation_speed===`fast`,"normal-transition":this.config.animation_speed===`normal`})}
                  d=${this.data.innerSetpoint.customShape??e.inner[r]}
                  style=${k({transform:`rotate(${this.data.innerSetpoint.angle}deg)`,fill:this.data.innerSetpoint.customColor??R.ui.setpointNeedleColor,...t9(`inner-setpoint`,a)})}
                ></path>`:T}
      </svg>

      ${this.data.primaryValueText?E7(this.data.primaryValueText.text)?C` <div class="primary-value-icon">
                <ha-state-icon
                  .hass=${this.hass}
                  .icon=${e9(this.data.primaryValueText?.text)}
                  class="icon value-state-icon"
                  style=${k({color:this.data.primaryValueText.color??R.ui.valueTextColor})}
                ></ha-state-icon>
              </div>`:w`
              <svg
                id="primary-value-text-box"
                class="primary-value-text-box"
                style=${k({"max-height":o})}
                role=${a7(this.primaryValueTextHasTapAction?`button`:void 0)}
                tabindex=${a7(this.primaryValueTextHasTapAction?`0`:void 0)}
                @action=${e=>this.isPrimaryValueTextInteractive?this._handleValueTextAction(`primary`,e):T}
                .actionHandler=${this.isPrimaryValueTextInteractive?la({hasHold:ha(this.config.primaryValueText.holdAction),hasDoubleClick:ha(this.config.primaryValueText.doubleTapAction)}):T}
                @click=${e=>this.isPrimaryValueTextInteractive?e.stopPropagation():T}
                @touchend=${e=>this.isPrimaryValueTextInteractive?e.stopPropagation():T}
              >
                <text 
                  class="primary-value-text"
                  style=${k({fill:this.data.primaryValueText.color??R.ui.valueTextColor})}>
                  ${this.data.primaryValueText.text}
                </text>
              </svg>`:T}
      ${this.data.secondaryValueText?E7(this.data.secondaryValueText.text)?C` <div class="secondary-value-icon">
                <ha-state-icon
                  .hass=${this.hass}
                  .icon=${e9(this.data.secondaryValueText.text)}
                  class="icon value-state-icon"
                  style=${k({color:this.data.secondaryValueText.color??R.ui.valueTextColor})}
                ></ha-state-icon>
              </div>`:w`
                <svg 
                  id="secondary-value-text-box"
                  class="secondary-value-text-box"
                  role=${a7(this.secondaryValueTextHasTapAction?`button`:void 0)}
                  tabindex=${a7(this.secondaryValueTextHasTapAction?`0`:void 0)}
                  @action=${e=>this.isSecondaryValueInteractive?this._handleValueTextAction(`secondary`,e):T}
                  .actionHandler=${this.isSecondaryValueInteractive?la({hasHold:ha(this.config.secondaryValueText.holdAction),hasDoubleClick:ha(this.config.secondaryValueText.doubleTapAction)}):T}
                  @click=${e=>this.isSecondaryValueInteractive?e.stopPropagation():T}
                  @touchend=${e=>this.isSecondaryValueInteractive?e.stopPropagation():T}
                  >
                  <text 
                    class="secondary-value-text"
                    style=${k({fill:this.data.secondaryValueText.color??R.ui.valueTextColor})}>
                    ${this.data.secondaryValueText.text}
                  </text>
                </svg>`:T}
    `}connectedCallback(){super.connectedCallback(),this._resizeObserver??=new ResizeObserver(()=>{this.hasUpdated&&(this._rescaleSvgText(),this._updateMainSetpointLabel())}),this._resizeObserver.observe(this)}disconnectedCallback(){super.disconnectedCallback(),this._resizeObserver?.disconnect()}firstUpdated(e){super.firstUpdated(e),xi(()=>{this._rescaleSvgText(),this._updateMainSetpointLabel()})}updated(e){super.updated(e),e&&e.has(`data`)&&(this.data.primaryValueText?.text!==this._primaryValueText&&(this._primaryValueText=this.data.primaryValueText?.text,this._rescaleSvgText(`primary-value-text`)),this.data.secondaryValueText?.text!==this._secondaryValueText&&(this._secondaryValueText=this.data.secondaryValueText?.text,this._rescaleSvgText(`secondary-value-text`)),this.data.mainSetpoint?.angle!==this._setpointAngle&&(this._setpointAngle=this.data.mainSetpoint?.angle,this._updateMainSetpointLabel()))}_rescaleSvgText(e=`all`){let t=t=>e===`all`||e===t,n=e=>{let t=this.shadowRoot?.querySelector(e),n=t?.querySelector(`text`);if(!t||!n)return;let r=n.getBBox();r.width!==0&&r.height!==0&&t.setAttribute(`viewBox`,`${r.x-5} ${r.y} ${r.width+10} ${r.height}`)};t(`primary-value-text`)&&this.data.primaryValueText&&!E7(this.data.primaryValueText.text)&&n(`#primary-value-text-box`),t(`secondary-value-text`)&&this.data.secondaryValueText&&!E7(this.data.secondaryValueText.text)&&n(`#secondary-value-text-box`)}_updateMainSetpointLabel(){if(!this.data.mainSetpoint)return;let e=this.shadowRoot?.querySelector(`#main-setpoint-group`),t=this.shadowRoot?.querySelector(`#main-setpoint-pill`),n=this.shadowRoot?.querySelector(`#main-setpoint-label`);if(!e||!t||!n)return;let r=this.data.mainSetpoint.angle,i=n.getBBox();if(i.width===0||i.height===0)return;let a=44*Math.sin(r*Math.PI/180),o=i.width/2+2,s=Math.abs(o*Math.cos(r*Math.PI/180)),c=a-s,l=r-90;c<=0&&(l=r<90?Math.sinh(s/45)/Math.PI*180-90:90-Math.sinh(s/45)/Math.PI*180),e.setAttribute(`transform`,`translate(0 -45) rotate(${l} 0 45)`),t.setAttribute(`width`,String(i.width+4)),t.setAttribute(`height`,String(i.height+2)),t.setAttribute(`transform`,`translate(-${i.width/2+2} -${i.height/2+1})`);let u=i.height+2;t.setAttribute(`rx`,String(u/2)),t.setAttribute(`ry`,String(u/2))}_handleValueTextAction(e,t){t.stopPropagation();let n=e===`primary`?this.config.primaryValueText:this.config.secondaryValueText,r={entity:n?.actionEntity,tap_action:n?.tapAction,hold_action:n?.holdAction,double_tap_action:n?.doubleTapAction};pa(this,this.hass,r,t.detail.action)}static get styles(){return[h7,y`
        :host {
          display: block;
          width: 100%;
          height: 100%;
          pointer-events: none;
        }
        svg {
          position: absolute;
        }
        #pointers {
          inset: 0;
          width: 100%;
          height: 100%;
        }
        .indicators {
          position: absolute;
          inset: 0;
          width: 100%;
          height: 100%;
        }
        .primary-value-text-box {
          display: block;
          position: absolute;
          max-width: 55%;
          left: 50%;
          bottom: -7%;
          transform: translate(-50%, 0%);
        }

        .primary-value-text {
          font-size: 50px;
          text-anchor: middle;
          direction: ltr;
          pointer-events: auto;
        }

        .primary-value-icon {
          position: absolute;
          height: 40%;
          width: 100%;
          bottom: -3%;
        }

        .secondary-value-text-box {
          display: block;
          position: absolute;
          max-height: 22%;
          max-width: 30%;
          left: 50%;
          bottom: 27%;
          transform: translate(-50%, 0%);
        }

        .secondary-value-text {
          font-size: 50px;
          text-anchor: middle;
          direction: ltr;
          pointer-events: auto;
        }

        .secondary-value-icon {
          position: absolute;
          height: 22%;
          width: 100%;
          bottom: 32%;
        }

        .value-state-icon {
          width: 100%;
          --mdc-icon-size: 100%;
        }

        /* Labels are only implemented for main-gauge */
        .label-group {
          transition: all 1s ease 0s;
        }

        .label-pill {
          fill: var(
            --main-setpoint-bg-color,
            color-mix(in srgb, var(--card-background-color) 85%, transparent)
          );
          stroke: var(--divider-color);
          stroke-width: 0.5px;
          filter: drop-shadow(0 1px 2px rgba(0, 0, 0, 0.25));
        }

        .label-text {
          font-size: 5px;
          font-weight: 600;
          direction: ltr;
          dominant-baseline: middle;
        }
      `]}};$([D({attribute:!1})],n9.prototype,`hass`,void 0),$([D({attribute:!1})],n9.prototype,`config`,void 0),$([D({attribute:!1})],n9.prototype,`data`,void 0),$([O()],n9.prototype,`_primaryValueText`,void 0),$([O()],n9.prototype,`_secondaryValueText`,void 0),$([O()],n9.prototype,`_setpointAngle`,void 0),n9=$([rn(`gauge-card-pro-gauge-value-elements`)],n9),E(),hn(),Cn(),oo();let r9=class extends en{constructor(...e){super(...e),this._leftLabel=``,this._rightLabel=``,this.leftIconHasTapAction=!1,this.isLeftIconInteractive=!1,this.rightIconHasTapAction=!1,this.isRightIconInteractive=!1,this._updated=!1}willUpdate(e){super.willUpdate(e),e.has(`leftConfig`)&&(this.leftIconHasTapAction=ha(this.leftConfig?.tapAction),this.isLeftIconInteractive=this.leftIconHasTapAction||ha(this.leftConfig?.holdAction)||ha(this.leftConfig?.doubleTapAction)),e.has(`rightConfig`)&&(this.rightIconHasTapAction=ha(this.rightConfig?.tapAction),this.isRightIconInteractive=this.rightIconHasTapAction||ha(this.rightConfig?.holdAction)||ha(this.rightConfig?.doubleTapAction))}render(){if(!this.leftData&&!this.rightData)return T;let e=this.leftData?this._renderIcon(`left`,this.leftData,this.leftConfig,this.leftIconHasTapAction,this.isLeftIconInteractive):T,t=this.rightData?this._renderIcon(`right`,this.rightData,this.rightConfig,this.rightIconHasTapAction,this.isRightIconInteractive):T;return C` <div class="icons-container">${e} ${t}</div> `}_renderIcon(e,t,n,r,i){return C`
      <div class="icon-inner-container icon-${e}">
        ${T7(t.icon)?C` <ha-state-icon
                class="icon icon-${e}"
                .hass=${this.hass}
                .icon=${t.icon}
                role=${a7(r?`button`:void 0)}
                tabindex=${a7(r?`0`:void 0)}
                style=${k({color:t.color})}
                @action=${t=>i?this._handleIconAction(e,t):T}
                .actionHandler=${i?la({hasHold:ha(n?.holdAction),hasDoubleClick:ha(n?.doubleTapAction)}):T}
                @click=${e=>i?e.stopPropagation():T}
                @touchend=${e=>i?e.stopPropagation():T}
              ></ha-state-icon>`:C` ${t.icon} `}

        <svg class="icon-label-text" id="icon-${e}-label">
          <text
            class="value-text"
            style=${k({fill:t.labelColor??`var(--primary-text-color)`})}
          >
            ${t.label}
          </text>
        </svg>
      </div>
    `}connectedCallback(){super.connectedCallback(),this._resizeObserver??=new ResizeObserver(()=>{this._updated&&this._rescaleSvgText()}),this._resizeObserver.observe(this)}disconnectedCallback(){super.disconnectedCallback(),this._resizeObserver?.disconnect()}firstUpdated(e){super.firstUpdated(e),xi(()=>{this._updated=!0,this._rescaleSvgText()})}updated(e){super.updated(e),this.hass&&this._updated&&e&&(e.has(`leftData`)&&this.leftData?.label!==this._leftLabel&&(this._leftLabel=this.leftData?.label,this._rescaleSvgText(`icon-left-label`)),e.has(`rightData`)&&this.rightData?.label!==this._rightLabel&&(this._rightLabel=this.rightData?.label,this._rescaleSvgText(`icon-right-label`)))}_rescaleSvgText(e=`all`){let t=t=>e===`all`||e===t,n=e=>{let t=this.shadowRoot?.querySelector(e),n=t?.querySelector(`text`);if(!t||!n)return;let r=n.getBBox();r.width!==0&&r.height!==0&&t.setAttribute(`viewBox`,`${r.x} ${r.y} ${r.width} ${r.height}`)};t(`icon-left-label`)&&this.leftData?.label&&n(`#icon-left-label`),t(`icon-right-label`)&&this.rightData?.label&&n(`#icon-right-label`)}_handleIconAction(e,t){t.stopPropagation();let n=e===`left`?this.leftConfig:this.rightConfig,r={entity:n?.actionEntity,tap_action:n?.tapAction,hold_action:n?.holdAction,double_tap_action:n?.doubleTapAction};pa(this,this.hass,r,t.detail.action)}static get styles(){return y`
      :host {
        display: block;
        width: 100%;
        height: 100%;
        pointer-events: none;
      }

      svg {
        position: absolute;
        pointer-events: none;
      }

      .icon {
        position: absolute;
        bottom: 0%;
        text-align: center;
        line-height: 0;
        height: 100%;
        pointer-events: auto;
      }

      .icons-container {
        position: absolute;
        height: 17%;
        width: 100%;
        top: 0%;
        pointer-events: none;
      }

      .icon-inner-container {
        display: flex;
        height: 100%;
        width: 10%;
        justify-content: center;
        --mdc-icon-size: 100%;
        pointer-events: none;
      }

      .icon-left {
        margin-left: 0%;
        margin-right: auto;
        width: 10%;
        pointer-events: auto;
      }

      .icon-right {
        margin-left: auto;
        margin-right: 0%;
        width: 10%;
        pointer-events: auto;
      }

      .icon-label-text {
        position: absolute;
        max-height: 65%;
        width: 100%;
        top: 100%;
        min-height: 10px;
        pointer-events: none;
      }

      .value-text {
        font-size: 50px;
        text-anchor: middle;
        direction: ltr;
        pointer-events: auto;
      }
    `}};$([D({attribute:!1})],r9.prototype,`hass`,void 0),$([D({attribute:!1})],r9.prototype,`leftConfig`,void 0),$([D({attribute:!1})],r9.prototype,`rightConfig`,void 0),$([D({attribute:!1})],r9.prototype,`leftData`,void 0),$([D({attribute:!1})],r9.prototype,`rightData`,void 0),$([O()],r9.prototype,`_leftLabel`,void 0),$([O()],r9.prototype,`_rightLabel`,void 0),$([O()],r9.prototype,`_updated`,void 0),r9=$([rn(`gauge-card-pro-gauge-icons`)],r9),E(),oo();function i9(e){return C` <div
    class="gauge"
    @action=${e._handleCardAction}
    .actionHandler=${la({hasHold:ha(e._config.hold_action),hasDoubleClick:ha(e._config.double_tap_action)})}
    role=${a7(e.hasCardAction?`button`:void 0)}
    tabindex=${a7(e.hasCardAction?`0`:void 0)}
  >
    <gauge-card-pro-main-gauge
      .config=${e.mainGaugeConfig}
      .data=${e.mainGaugeData}
    >
    </gauge-card-pro-main-gauge>
    ${e.hasInnerGauge&&e.innerMode!==`on_main`?C` <gauge-card-pro-inner-gauge
            .config=${e.innerGaugeConfig}
            .data=${e.innerGaugeData}
          >
          </gauge-card-pro-inner-gauge>`:T}
    ${e.hasMainNeedle||e.mainSetpoint||e.primaryValueAndValueText?.valueText||e.secondaryValueAndValueText?.valueText||e.innerSetpoint||t6(e.innerMode)?C`<gauge-card-pro-gauge-value-elements
            .hass=${e.hass}
            .config=${e.valueElementsConfig}
            .data=${e.valueElementsData}
          ></gauge-card-pro-gauge-value-elements>`:T}
    ${e.leftIconData||e.rightIconData?C`<gauge-card-pro-gauge-icons
            .hass=${e.hass}
            .leftConfig=${e.leftIconConfig}
            .leftData=${e.leftIconData}
            .rightConfig=${e.rightIconConfig}
            .rightData=${e.rightIconData}
          ></gauge-card-pro-gauge-icons>`:T}
  </div>`}const a9=(e,t,n,r)=>{let[i,a,o]=e.split(`.`,3);return Number(i)>t||Number(i)===t&&(r===void 0?Number(a)>=n:Number(a)>n)||r!==void 0&&Number(i)===t&&Number(a)===n&&Number(o)>=r};E();const o9=y`
  ha-control-select-menu {
    display: block;
    width: 100%;
    line-height: var(--ha-line-height-condensed);
    --feature-height: 30px;
    --control-select-menu-height: var(--feature-height);
    --control-select-menu-border-radius: 7.5px;
    border-radius: 7.5px;
    box-sizing: border-box;
    border: 1px solid var(--divider-color);
  }
`,s9=y`
  ha-control-select-menu {
    --feature-height: 30px;
    --control-select-menu-background-color: rgba(
      var(--rgb-primary-text-color),
      0.05
    );
    --control-select-menu-background-opacity: 1;
    --control-select-menu-height: var(--feature-height);
    --control-select-menu-border-radius: var(
      --ha-card-features-border-radius,
      var(--ha-border-radius-lg)
    );
    --control-select-menu-focus-color: var(--feature-color);
    --ha-ripple-color: rgba(var(--rgb-primary-text-color), 0.05);
    box-sizing: border-box;
    border: 1px solid var(--divider-color);
    border-radius: var(
      --ha-card-features-border-radius,
      var(--ha-border-radius-lg)
    );
    line-height: var(--ha-line-height-condensed);
    display: block;
    width: 100%;
  }
`;E(),hn();let c9=class extends en{constructor(...e){super(...e),this.appearance=`circular`,this.actionable=!0,this.disabled=!1,this.pending=!1}render(){return C`
      <button
        type="button"
        class=${Q({button:!0,actionable:this.actionable,circular:this.appearance===`circular`,plain:this.appearance===`plain`,square:this.appearance===`square`,"bg-border":[`circular`,`square`].includes(this.appearance),pending:this.pending})}
        .disabled=${this.disabled}
      >
        <slot> </slot>
      </button>
    `}static get styles(){return y`
      :host {
        --icon-color: var(--primary-text-color);
        --icon-color-disabled: var(--disabled-color);
        --bg-color: rgba(var(--rgb-primary-text-color), 0.05);
        --bg-color-disabled: rgba(var(--disabled-color), 0.2);
        height: var(--control-height);
        width: calc(var(--control-height) * var(--control-button-ratio));
        flex: none;
      }
      .button {
        border: 0;
        padding: 0.25em;
        display: flex;
        align-items: center;
        justify-content: center;
        width: 100%;
        height: 100%;
        font-size: var(--control-height);
        margin: 0;
        box-sizing: border-box;
        line-height: 0;
      }
      .button ::slotted(*) {
        pointer-events: none;
      }
      .button:disabled {
        cursor: not-allowed;
      }
      .button:disabled ::slotted(*) {
        color: var(--disabled-color);
      }

      .actionable {
        cursor: pointer;
      }

      .bg-border {
        border: 1px solid var(--divider-color);
        background-color: var(--bg-color);
      }
      .bg-border:disabled {
        background-color: color-mix(
          in srgb,
          var(--disabled-color) 20%,
          transparent
        );
      }
      .bg-border ::slotted(*) {
        --mdc-icon-size: var(--control-icon-size);
        color: var(--icon-color);
      }
      .bg-border:disabled ::slotted(*) {
        color: var(--disabled-color);
      }

      .circular {
        border-radius: 100%;
      }

      .plain {
        background-color: transparent;
      }

      .square {
        border-radius: 25%;
      }

      .pending {
        animation: flash 1s linear infinite;
      }

      @keyframes flash {
        50% {
          opacity: 0;
        }
      }
    `}};$([D({type:String})],c9.prototype,`appearance`,void 0),$([D({type:Boolean})],c9.prototype,`actionable`,void 0),$([D({type:Boolean})],c9.prototype,`disabled`,void 0),$([D({type:Boolean})],c9.prototype,`pending`,void 0),c9=$([rn(`gcp-icon-button`)],c9),E(),hn(),Cn(),oo(),e5(),v8();let l9=class extends en{constructor(...e){super(...e),this.featureStyle=`icons`}connectedCallback(){super.connectedCallback(),this._applyDropdownStyles()}willUpdate(e){super.willUpdate(e),e.has(`entity`)&&this.entity&&(this._currentFanMode=this.entity.attributes.fan_mode)}async _valueChanged(e){let t=e.detail.item?.value??e.detail.value??e.target.value,n=this.entity.attributes.fan_mode;if(t&&n&&t!==n){this._currentFanMode=t;try{await this._setFanMode(t)}catch{this._currentFanMode=n}}}async _setFanMode(e){await this.callService(`climate`,`set_fan_mode`,{entity_id:this.entity.entity_id,fan_mode:e})}render(){let e=this.featureStyle===`dropdown`||this.modes.length>5;return C`
      <div
        class=${Q({content:!0,icons:!e})}
      >
        ${e?a9(this.version,2026,3)?C` <ha-control-select-menu
                  show-arrow
                  hide-label
                  fixedMenuPosition
                  naturalMenuWidth
                  .value=${this.entity.attributes.fan_mode}
                  .disabled=${this.entity.state===ea}
                  .options=${this.modes.map(e=>{let t=`features.fan_modes.${e.toLowerCase()}`,n=Z(this.language,t);n===t&&(n=e);let r=t5(e);return{label:n,value:e,icon:r}})}
                  @wa-select=${this._valueChanged}
                >
                </ha-control-select-menu>`:C` <ha-control-select-menu
                  .value=${this.entity.attributes.fan_mode}
                  .disabled=${this.entity.state===ea}
                  show-arrow
                  hide-label
                  fixedMenuPosition
                  naturalMenuWidth
                  @selected=${this._valueChanged}
                  @closed=${e=>e.stopPropagation()}
                >
                  ${this._currentFanMode?C` <ha-svg-icon
                          slot="icon"
                          .path=${d8[J.CLIMATE_FAN_MODES]}
                        ></ha-svg-icon>`:T}
                  ${this.modes.map(e=>{let t=`features.fan_modes.${e.toLowerCase()}`,n=Z(this.language,t);return n===t&&(n=e),C`
                      <ha-list-item .value=${e} graphic="icon">
                        <ha-svg-icon
                          slot="graphic"
                          .path=${n5(e)}
                        >
                        </ha-svg-icon>
                        ${n}
                      </ha-list-item>
                    `})}
                </ha-control-select-menu>`:C`${this.modes.map(e=>this.renderModeButton(e))}`}
      </div>
    `}renderModeButton(e){let t={},n=e===`off`?`var(--grey-color)`:f8[J.CLIMATE_FAN_MODES],r=this._currentFanMode===e&&this._currentFanMode!==this.entity.attributes.fan_mode,i=`features.fan_modes.${e.toLowerCase()}`,a=Z(this.language,i);return a===i&&(a=e),(e===this.entity.attributes.fan_mode||r)&&(t[`--icon-color`]=n,t[`--bg-color`]=`color-mix(in srgb, ${n} 20%, transparent)`),C`
      <gcp-icon-button
        style=${k(t)}
        appearance="circular"
        .value=${e}
        .disabled=${!Ei(this.entity)}
        .pending=${r}
        .title=${a}
        @click=${this._valueChanged}
      >
        <ha-icon .icon=${t5(e)}></ha-icon>
      </gcp-icon-button>
    `}static get styles(){return[y`
        .content {
          display: flex;
          width: 100%;
          justify-content: center;
        }
        .icons {
          gap: clamp(4px, 12px, 16px);
        }
      `]}_applyDropdownStyles(){let e=a9(this.version,2026,3)?o9:s9;if(this.shadowRoot){let t=e instanceof _?e.styleSheet:e;this.shadowRoot.adoptedStyleSheets=[...this.shadowRoot.adoptedStyleSheets,t]}}};$([D({attribute:!1})],l9.prototype,`language`,void 0),$([D({attribute:!1})],l9.prototype,`callService`,void 0),$([D({attribute:!1})],l9.prototype,`entity`,void 0),$([D({attribute:!1})],l9.prototype,`version`,void 0),$([D({attribute:!1})],l9.prototype,`modes`,void 0),$([D({attribute:!1})],l9.prototype,`featureStyle`,void 0),$([O()],l9.prototype,`_currentFanMode`,void 0),l9=$([rn(`gcp-climate-fan-modes-control`)],l9),E(),hn(),Cn(),oo(),e5(),v8();let u9=class extends en{constructor(...e){super(...e),this.featureStyle=`icons`}connectedCallback(){super.connectedCallback(),this._applyDropdownStyles()}willUpdate(e){super.willUpdate(e),e.has(`entity`)&&this.entity&&(this._currentHvacMode=this.entity.state)}async _valueChanged(e){let t=e.detail.item?.value??e.detail.value??e.target.value,n=this.entity.state;if(t&&n&&t!==n){this._currentHvacMode=t;try{await this._setHvacMode(t)}catch{this._currentHvacMode=n}}}async _setHvacMode(e){await this.callService(`climate`,`set_hvac_mode`,{entity_id:this.entity.entity_id,hvac_mode:e})}render(){let e=this.featureStyle===`dropdown`||this.modes.length>5;return C`
      <div
        class=${Q({content:!0,icons:!e})}
      >
        ${e?a9(this.version,2026,3)?C` <ha-control-select-menu
                  show-arrow
                  hide-label
                  fixedMenuPosition
                  naturalMenuWidth
                  .value=${this.entity.state}
                  .disabled=${this.entity.state===ea}
                  .options=${this.modes.map(e=>{let t=`features.hvac_modes.${e.toLowerCase()}`,n=Z(this.language,t);n===t&&(n=e);let r=i5(e);return{label:n,value:e,icon:r}})}
                  @wa-select=${this._valueChanged}
                >
                </ha-control-select-menu>`:C` <ha-control-select-menu
                  .value=${this.entity.state}
                  .disabled=${this.entity.state===ea}
                  show-arrow
                  hide-label
                  fixedMenuPosition
                  naturalMenuWidth
                  @selected=${this._valueChanged}
                  @closed=${e=>e.stopPropagation()}
                >
                  ${this._currentHvacMode?T:C` <ha-svg-icon
                          slot="icon"
                          .path=${d8[J.CLIMATE_HVAC_MODES]}
                        ></ha-svg-icon>`}
                  ${this.modes.map(e=>{let t=`features.hvac_modes.${e.toLowerCase()}`,n=Z(this.language,t);return n===t&&(n=e),C`
                      <ha-list-item .value=${e} graphic="icon">
                        <ha-svg-icon
                          slot="graphic"
                          .path=${a5(e)}
                        >
                        </ha-svg-icon>
                        ${n}
                      </ha-list-item>
                    `})}
                </ha-control-select-menu>`:C`${this.modes.map(e=>this.renderModeButton(e))}`}
      </div>
    `}renderModeButton(e){let t={},n=e===`off`?`var(--grey-color)`:r5(e),r=this._currentHvacMode===e&&this._currentHvacMode!==this.entity.state,i=`features.hvac_modes.${e.toLowerCase()}`,a=Z(this.language,i);return a===i&&(a=e),(e===this.entity.state||r)&&(t[`--icon-color`]=n,t[`--bg-color`]=`color-mix(in srgb, ${n} 20%, transparent)`),C`
      <gcp-icon-button
        style=${k(t)}
        appearance="circular"
        .value=${e}
        .disabled=${!Ei(this.entity)}
        .pending=${r}
        .title=${a}
        @click=${this._valueChanged}
      >
        <ha-icon .icon=${i5(e)}></ha-icon>
      </gcp-icon-button>
    `}static get styles(){return[y`
        .content {
          display: flex;
          width: 100%;
          justify-content: center;
        }
        .icons {
          gap: clamp(4px, 12px, 16px);
        }
      `]}_applyDropdownStyles(){let e=a9(this.version,2026,3)?o9:s9;if(this.shadowRoot){let t=e instanceof _?e.styleSheet:e;this.shadowRoot.adoptedStyleSheets=[...this.shadowRoot.adoptedStyleSheets,t]}}};$([D({attribute:!1})],u9.prototype,`language`,void 0),$([D({attribute:!1})],u9.prototype,`callService`,void 0),$([D({attribute:!1})],u9.prototype,`entity`,void 0),$([D({attribute:!1})],u9.prototype,`version`,void 0),$([D({attribute:!1})],u9.prototype,`modes`,void 0),$([D({attribute:!1})],u9.prototype,`featureStyle`,void 0),$([O()],u9.prototype,`_currentHvacMode`,void 0),u9=$([rn(`gcp-climate-hvac-modes-control`)],u9),E(),hn(),Cn(),oo(),e5(),v8();let d9=class extends en{constructor(...e){super(...e),this.featureStyle=`icons`}connectedCallback(){super.connectedCallback(),this._applyDropdownStyles()}willUpdate(e){super.willUpdate(e),e.has(`entity`)&&this.entity&&(this._currentPresetMode=this.entity.attributes.preset_mode)}async _valueChanged(e){let t=e.detail.item?.value??e.detail.value??e.target.value,n=this.entity.attributes.preset_mode;if(t&&n&&t!==n){this._currentPresetMode=t;try{await this._setPresetMode(t)}catch{this._currentPresetMode=n}}}async _setPresetMode(e){await this.callService(`climate`,`set_preset_mode`,{entity_id:this.entity.entity_id,preset_mode:e})}render(){let e=this.featureStyle===`dropdown`||this.modes.length>5;return C`
      <div
        class=${Q({content:!0,icons:!e})}
      >
        ${e?a9(this.version,2026,3)?C` <ha-control-select-menu
                  show-arrow
                  hide-label
                  fixedMenuPosition
                  naturalMenuWidth
                  .value=${this.entity.attributes.preset_mode}
                  .disabled=${this.entity.state===ea}
                  .options=${this.modes.map(e=>{let t=`features.preset_modes.${e.toLowerCase()}`,n=Z(this.language,t);n===t&&(n=e);let r=o5(e);return{label:n,value:e,icon:r}})}
                  @wa-select=${this._valueChanged}
                >
                </ha-control-select-menu>`:C` <ha-control-select-menu
                  .value=${this.entity.attributes.preset_mode}
                  .disabled=${this.entity.state===ea}
                  show-arrow
                  hide-label
                  fixedMenuPosition
                  naturalMenuWidth
                  @selected=${this._valueChanged}
                  @closed=${e=>e.stopPropagation()}
                >
                  ${this._currentPresetMode?C` <ha-svg-icon
                          slot="icon"
                          .path=${d8[J.CLIMATE_PRESET_MODES]}
                        ></ha-svg-icon>`:T}
                  ${this.modes.map(e=>{let t=`features.preset_modes.${e.toLowerCase()}`,n=Z(this.language,t);return n===t&&(n=e),C`
                      <ha-list-item .value=${e} graphic="icon">
                        <ha-svg-icon
                          slot="graphic"
                          .path=${s5(e)}
                        >
                        </ha-svg-icon>
                        ${n}
                      </ha-list-item>
                    `})}
                </ha-control-select-menu>`:C`${this.modes.map(e=>this.renderModeButton(e))}`}
      </div>
    `}renderModeButton(e){let t={},n=e===`off`?`var(--grey-color)`:f8[J.CLIMATE_PRESET_MODES],r=this._currentPresetMode===e&&this._currentPresetMode!==this.entity.attributes.preset_mode,i=`features.preset_modes.${e.toLowerCase()}`,a=Z(this.language,i);return a===i&&(a=e),(e===this.entity.attributes.preset_mode||r)&&(t[`--icon-color`]=n,t[`--bg-color`]=`color-mix(in srgb, ${n} 20%, transparent)`),C`
      <gcp-icon-button
        style=${k(t)}
        appearance="circular"
        .value=${e}
        .disabled=${!Ei(this.entity)}
        .pending=${r}
        .title=${a}
        @click=${this._valueChanged}
      >
        <ha-icon .icon=${o5(e)}></ha-icon>
      </gcp-icon-button>
    `}static get styles(){return[y`
        .content {
          display: flex;
          width: 100%;
          justify-content: center;
        }
        .icons {
          gap: clamp(4px, 12px, 16px);
        }
      `]}_applyDropdownStyles(){let e=a9(this.version,2026,3)?o9:s9;if(this.shadowRoot){let t=e instanceof _?e.styleSheet:e;this.shadowRoot.adoptedStyleSheets=[...this.shadowRoot.adoptedStyleSheets,t]}}};$([D({attribute:!1})],d9.prototype,`language`,void 0),$([D({attribute:!1})],d9.prototype,`callService`,void 0),$([D({attribute:!1})],d9.prototype,`entity`,void 0),$([D({attribute:!1})],d9.prototype,`version`,void 0),$([D({attribute:!1})],d9.prototype,`modes`,void 0),$([D({attribute:!1})],d9.prototype,`featureStyle`,void 0),$([O()],d9.prototype,`_currentPresetMode`,void 0),d9=$([rn(`gcp-climate-preset-modes-control`)],d9),E(),hn(),Cn(),oo(),e5(),v8();let f9=class extends en{constructor(...e){super(...e),this.featureStyle=`icons`}connectedCallback(){super.connectedCallback(),this._applyDropdownStyles()}willUpdate(e){super.willUpdate(e),e.has(`entity`)&&this.entity&&(this._currentSwingMode=this.entity.attributes.swing_mode)}async _valueChanged(e){let t=e.detail.item?.value??e.detail.value??e.target.value,n=this.entity.attributes.swing_mode;if(t&&n&&t!==n){this._currentSwingMode=t;try{await this._setMode(t)}catch{this._currentSwingMode=n}}}async _setMode(e){await this.callService(`climate`,`set_swing_mode`,{entity_id:this.entity.entity_id,swing_mode:e})}render(){let e=this.featureStyle===`dropdown`||this.modes.length>5;return C`
      <div
        class=${Q({content:!0,icons:!e})}
      >
        ${e?a9(this.version,2026,3)?C` <ha-control-select-menu
                  show-arrow
                  hide-label
                  fixedMenuPosition
                  naturalMenuWidth
                  .value=${this.entity.attributes.swing_mode}
                  .disabled=${this.entity.state===ea}
                  .options=${this.modes.map(e=>{let t=`features.swing_modes.${e.toLowerCase()}`,n=Z(this.language,t);n===t&&(n=e);let r=c5(e);return{label:n,value:e,icon:r}})}
                  @wa-select=${this._valueChanged}
                >
                </ha-control-select-menu>`:C` <ha-control-select-menu
                  .value=${this.entity.attributes.swing_mode}
                  .disabled=${this.entity.state===ea}
                  show-arrow
                  hide-label
                  fixedMenuPosition
                  naturalMenuWidth
                  @selected=${this._valueChanged}
                  @closed=${e=>e.stopPropagation()}
                >
                  ${this._currentSwingMode?C` <ha-svg-icon
                          slot="icon"
                          .path=${d8[J.CLIMATE_SWING_MODES]}
                        ></ha-svg-icon>`:T}
                  ${this.modes.map(e=>{let t=`features.swing_modes.${e.toLowerCase()}`,n=Z(this.language,t);return n===t&&(n=e),C`
                      <ha-list-item .value=${e} graphic="icon">
                        <ha-svg-icon
                          slot="graphic"
                          .path=${l5(e)}
                        >
                        </ha-svg-icon>
                        ${n}
                      </ha-list-item>
                    `})}
                </ha-control-select-menu>`:C`${this.modes.map(e=>this.renderModeButton(e))}`}
      </div>
    `}renderModeButton(e){let t={},n=e===`off`?`var(--grey-color)`:f8[J.CLIMATE_SWING_MODES],r=this._currentSwingMode===e&&this._currentSwingMode!==this.entity.attributes.swing_mode,i=`features.swing_modes.${e.toLowerCase()}`,a=Z(this.language,i);return a===i&&(a=e),(e===this.entity.attributes.swing_mode||r)&&(t[`--icon-color`]=n,t[`--bg-color`]=`color-mix(in srgb, ${n} 20%, transparent)`),C`
      <gcp-icon-button
        style=${k(t)}
        appearance="circular"
        .value=${e}
        .disabled=${!Ei(this.entity)}
        .pending=${r}
        .title=${a}
        @click=${this._valueChanged}
      >
        <ha-icon .icon=${c5(e)}></ha-icon>
      </gcp-icon-button>
    `}static get styles(){return[y`
        .content {
          display: flex;
          width: 100%;
          justify-content: center;
        }
        .icons {
          gap: clamp(4px, 12px, 16px);
        }
      `]}_applyDropdownStyles(){let e=a9(this.version,2026,3)?o9:s9;if(this.shadowRoot){let t=e instanceof _?e.styleSheet:e;this.shadowRoot.adoptedStyleSheets=[...this.shadowRoot.adoptedStyleSheets,t]}}};$([D({attribute:!1})],f9.prototype,`language`,void 0),$([D({attribute:!1})],f9.prototype,`callService`,void 0),$([D({attribute:!1})],f9.prototype,`entity`,void 0),$([D({attribute:!1})],f9.prototype,`version`,void 0),$([D({attribute:!1})],f9.prototype,`modes`,void 0),$([D({attribute:!1})],f9.prototype,`featureStyle`,void 0),$([O()],f9.prototype,`_currentSwingMode`,void 0),f9=$([rn(`gcp-climate-swing-modes-control`)],f9),E(),hn(),l8(),oo();let p9=class extends en{constructor(...e){super(...e),this._decrementValue=e=>this._changeTarget(e,`single`,`-`),this._incrementValue=e=>this._changeTarget(e,`single`,`+`),this._decrementLowValue=e=>this._changeTarget(e,`low`,`-`),this._incrementLowValue=e=>this._changeTarget(e,`low`,`+`),this._decrementHighValue=e=>this._changeTarget(e,`high`,`-`),this._incrementHighValue=e=>this._changeTarget(e,`high`,`+`)}willUpdate(e){if(super.willUpdate(e),!e.has(`entity`)||this.entity===void 0)return;let t=e.get(`entity`)?.attributes,n=this.entity.attributes;this.min=n.min_temp,this.max=n.max_temp,n.temperature!=null&&n.temperature!==t?.temperature&&(this.target=n.temperature),n.target_temp_low!=null&&n.target_temp_high!=null&&(n.target_temp_low!==t?.target_temp_low||n.target_temp_high!==t?.target_temp_high)&&(this.targetMin=n.target_temp_low,this.targetMax=n.target_temp_high)}get _stepSize(){return this.entity.attributes.target_temp_step?this.entity.attributes.target_temp_step:this.unitTemp===`°F`?1:.5}get _precision(){let e=this._stepSize;return Math.ceil(Math.log10(1/e))}_changeTarget(e,t,n){e.stopPropagation();let r;switch(t){case`single`:r=this.target;break;case`low`:r=this.targetMin;break;case`high`:r=this.targetMax}if(r==null)return;let i=pr(r+(n===`+`?1:-1)*this._stepSize,this._precision),a=ur(i,this.min,this.max);switch(t){case`single`:this.target!==a&&(this.target=a),this.callService(`climate`,`set_temperature`,{entity_id:this.entity.entity_id,temperature:a});break;case`low`:this.targetMin!==a&&(this.targetMin=a),this.callService(`climate`,`set_temperature`,{entity_id:this.entity.entity_id,target_temp_low:a,target_temp_high:this.targetMax});break;case`high`:this.targetMax!==a&&(this.targetMax=a),this.callService(`climate`,`set_temperature`,{entity_id:this.entity.entity_id,target_temp_low:this.targetMin,target_temp_high:a})}}render(){let e=Ei(this.entity);return C`
      <div class="button-group">
        ${this.entity.attributes.temperature==null?T:C`
                <gcp-icon-button
                  appearance="circular"
                  .disabled=${!e}
                  @click=${this._decrementValue}
                  id="temp-min-button"
                >
                  <ha-svg-icon .path=${pb}></ha-svg-icon>
                </gcp-icon-button>
                <div
                  class="temp-target single-temp-target"
                  class=${Q({"temp-target":!0,pending:this.entity.attributes.temperature!==this.target&&e})}
                  id="temp-value-text"
                >
                  ${this.target}
                </div>
                <gcp-icon-button
                  appearance="circular"
                  .disabled=${!e}
                  @click=${this._incrementValue}
                  id="temp-plus-button"
                >
                  <ha-svg-icon .path=${gb}></ha-svg-icon>
                </gcp-icon-button>
              `}
        ${this.entity.attributes.target_temp_low!=null&&this.entity.attributes.target_temp_high!=null?C`
                <div class="dubble-temp-group">
                  <gcp-icon-button
                    appearance="circular"
                    .disabled=${!e}
                    @click=${this._decrementLowValue}
                  >
                    <ha-svg-icon .path=${pb}></ha-svg-icon>
                  </gcp-icon-button>
                  <div
                    class="temp-target dubble-temp-target"
                    class=${Q({"temp-target":!0,pending:this.entity.attributes.target_temp_low!==this.targetMin&&e})}
                  >
                    ${this.targetMin}
                  </div>
                  <gcp-icon-button
                    appearance="circular"
                    .disabled=${!e}
                    @click=${this._incrementLowValue}
                  >
                    <ha-svg-icon .path=${gb}></ha-svg-icon>
                  </gcp-icon-button>
                </div>
                <div class="dubble-temp-group">
                  <gcp-icon-button
                    appearance="circular"
                    .disabled=${!e}
                    @click=${this._decrementHighValue}
                  >
                    <ha-svg-icon .path=${pb}></ha-svg-icon>
                  </gcp-icon-button>
                  <div
                    class="temp-target dubble-temp-target"
                    class=${Q({"temp-target":!0,pending:this.entity.attributes.target_temp_high!==this.targetMax&&e})}
                  >
                    ${this.targetMax}
                  </div>
                  <gcp-icon-button
                    appearance="circular"
                    .disabled=${!e}
                    @click=${this._incrementHighValue}
                  >
                    <ha-svg-icon .path=${gb}></ha-svg-icon>
                  </gcp-icon-button>
                </div>
              `:T}
      </div>
    `}static get styles(){return y`
      .button-group {
        display: flex;
        width: 100%;
        justify-content: center;
        gap: 24px;
      }

      .dubble-temp-group {
        display: flex;
        width: 100%;
        justify-content: space-between;
        gap: 8px;
      }

      .temp-target {
        text-align: center;
        align-content: center;
        color: var(--disabled-color);
      }

      .single-temp-target {
        width: 36px;
      }

      .dubble-temp-target {
        width: 32px;
      }

      .pending {
        color: var(--primary-text-color);
      }
    `}};$([D({attribute:!1})],p9.prototype,`callService`,void 0),$([D({attribute:!1})],p9.prototype,`entity`,void 0),$([D({attribute:!1})],p9.prototype,`unitTemp`,void 0),$([O()],p9.prototype,`target`,void 0),$([O()],p9.prototype,`targetMin`,void 0),$([O()],p9.prototype,`targetMax`,void 0),p9=$([rn(`gcp-climate-temperature-control`)],p9),cx();function m9(e,t){return X.isNumeric(e)&&X.isNumeric(t)?Number(e)===Number(t):String(e)===String(t)}function h9(e){return(t,n)=>X.isNumeric(t)&&X.isNumeric(n)?e(Number(t),Number(n)):!1}const g9=new Map(Object.entries({eq:`==`,ne:`!=`,gt:`>`,gte:`>=`,lt:`<`,lte:`<=`})),_9=/* @__PURE__ */ new Map([[`==`,m9],[`!=`,(e,t)=>!m9(e,t)],[`>`,h9((e,t)=>e>t)],[`>=`,h9((e,t)=>e>=t)],[`<`,h9((e,t)=>e<t)],[`<=`,h9((e,t)=>e<=t)]]);function v9(e,t,n=`==`){let r=_9.get(g9.get(n)??n);return r!==void 0&&r(e,t)}E(),hn(),Cn(),oo(),v8();let y9=class extends en{constructor(...e){super(...e),this.controls=[],this._pending=/* @__PURE__ */ new Set}willUpdate(e){if(super.willUpdate(e),!e.has(`hass`)||this._pending.size===0)return;let t=e.get(`hass`);if(!t)return;let n=new Set([...this._pending].filter(e=>{let n=this._entityId(this.controls[e]);return n?t.states[n]===this.hass.states[n]:!1}));n.size!==this._pending.size&&(this._pending=n)}_entityId(e){return e?.entity??this.defaultEntity}_actionParts(e){let t=e.action?.split(`.`)??[];if(t.length===2&&t[0]&&t[1])return{domain:t[0],action:t[1]}}async _performAction(e,t){e.stopPropagation();let n=this.controls[t],r=this._actionParts(n);if(!r)return;let i=this._entityId(n),a={...n.data??{}};i&&n.target===void 0&&!a.entity_id&&(a.entity_id=i),n.active_state!==void 0&&(this._pending=new Set(this._pending).add(t));try{await this.hass.callService(r.domain,r.action,a,n.target)}catch{this._removePending(t)}}_isActive(e,t){if(e.active_state===void 0||t===void 0)return!1;let n=e.attribute===void 0?t.state:t.attributes[e.attribute];return n!=null&&v9(n,e.active_state,e.active_operator)}_removePending(e){if(!this._pending.has(e))return;let t=new Set(this._pending);t.delete(e),this._pending=t}render(){return C`
      <div class="button-group">
        ${this.controls.map((e,t)=>this.renderControlButton(e,t))}
      </div>
    `}renderControlButton(e,t){let n=this._entityId(e),r=n?this.hass.states[n]:void 0,i=this._actionParts(e)!==void 0,a=this._pending.has(t),o=this._isActive(e,r),s={};if(o||a){let t=e.icon_color??f8[J.CUSTOM];s[`--icon-color`]=t,s[`--bg-color`]=`color-mix(in srgb, ${t} 20%, transparent)`}return C`
      <gcp-icon-button
        style=${k(s)}
        appearance="circular"
        .actionable=${i}
        .disabled=${r!==void 0&&!Ei(r)}
        .pending=${a}
        @click=${i?e=>this._performAction(e,t):void 0}
      >
        <ha-icon .icon=${e.icon}></ha-icon>
      </gcp-icon-button>
    `}static get styles(){return y`
      .button-group {
        display: flex;
        width: 100%;
        justify-content: center;
        gap: clamp(4px, 12px, 16px);
      }
    `}};$([D({attribute:!1})],y9.prototype,`hass`,void 0),$([D({attribute:!1})],y9.prototype,`controls`,void 0),$([D({attribute:!1})],y9.prototype,`defaultEntity`,void 0),$([O()],y9.prototype,`_pending`,void 0),y9=$([rn(`gcp-custom-control`)],y9),E(),hn(),Cn(),oo(),e5(),v8();let b9=class extends en{willUpdate(e){super.willUpdate(e),e.has(`hass`)&&this.entity&&e.get(`hass`)?.states[this.entity.entity_id]!==this.entity&&(this._currentTemperature=this.entity.attributes.temperature,this._currentHvacMode=this.entity.state,this._currentFanMode=this.entity.attributes.fan_mode,this._currentSwingMode=this.entity.attributes.swing_mode,this._currentPresetMode=this.entity.attributes.preset_mode)}render(){let e,t,n={},r,i,a,o=this.hass.locale.language;if(this.hasAdjustTemperatureFeature&&this._currentTemperature){let t=Z(o,`features.overview.temperature`),n=this.hass.config.unit_system.temperature;e=`${t}: ${this._currentTemperature} ${n}`}if(this.hasClimateHvacModesFeature&&this._currentHvacMode){let e=Z(o,`features.overview.hvac_mode`),r=`features.hvac_modes.${this._currentHvacMode.toLowerCase()}`;if((t=Z(o,r))===r&&(t=this._currentHvacMode),t=`${e}: ${t}`,this._currentHvacMode!==`off`){let e=r5(this._currentHvacMode);n[`--icon-color`]=e,n[`--bg-color`]=`color-mix(in srgb, ${e} 20%, transparent)`}}if(this.hasClimateFanModesFeature&&this._currentFanMode){let e=Z(o,`features.overview.fan_mode`),t=`features.fan_modes.${this._currentFanMode.toLowerCase()}`;(r=Z(o,t))===t&&(r=this._currentFanMode),r=`${e}: ${r}`}if(this.hasClimateSwingModesFeature&&this._currentSwingMode){let e=Z(o,`features.overview.swing_mode`),t=`features.swing_modes.${this._currentSwingMode.toLowerCase()}`;(i=Z(o,t))===t&&(i=this._currentSwingMode),i=`${e}: ${i}`}if(this.hasClimatePresetModesFeature&&this._currentPresetMode){let e=Z(o,`features.overview.preset_mode`),t=`features.preset_modes.${this._currentPresetMode.toLowerCase()}`;(a=Z(o,t))===t&&(a=this._currentPresetMode),a=`${e}: ${a}`}let s={};return this.customPageIconColor&&(s[`--icon-color`]=this.customPageIconColor,s[`--bg-color`]=`color-mix(in srgb, ${this.customPageIconColor} 20%, transparent)`),C`
      <div class="button-group">
        ${this.hasAdjustTemperatureFeature?C`<gcp-icon-button
                appearance="circular"
                .disabled=${!Ei(this.entity)}
                .title=${e}
                @click=${e=>this.setPage(e,J.ADJUST_TEMPERATURE)}
              >
                <ha-icon icon="mdi:thermometer"></ha-icon>
              </gcp-icon-button>`:T}
        ${this.hasClimateHvacModesFeature&&this._currentHvacMode?C` <gcp-icon-button
                style=${k(n)}
                appearance="circular"
                .disabled=${!Ei(this.entity)}
                .title=${t}
                @click=${e=>this.setPage(e,J.CLIMATE_HVAC_MODES)}
              >
                <ha-icon
                  .icon=${i5(this._currentHvacMode)}
                ></ha-icon>
              </gcp-icon-button>`:T}
        ${this.hasClimateFanModesFeature&&this._currentFanMode?C` <gcp-icon-button
                appearance="circular"
                .disabled=${!Ei(this.entity)}
                .title=${r}
                @click=${e=>this.setPage(e,J.CLIMATE_FAN_MODES)}
              >
                <ha-icon
                  .icon=${t5(this._currentFanMode)}
                ></ha-icon>
              </gcp-icon-button>`:T}
        ${this.hasClimateSwingModesFeature&&this._currentSwingMode?C` <gcp-icon-button
                appearance="circular"
                .disabled=${!Ei(this.entity)}
                .title=${i}
                @click=${e=>this.setPage(e,J.CLIMATE_SWING_MODES)}
              >
                <ha-icon
                  .icon=${c5(this._currentSwingMode)}
                ></ha-icon>
              </gcp-icon-button>`:T}
        ${this.hasClimatePresetModesFeature&&this._currentPresetMode?C` <gcp-icon-button
                appearance="circular"
                .disabled=${!Ei(this.entity)}
                .title=${a}
                @click=${e=>this.setPage(e,J.CLIMATE_PRESET_MODES)}
              >
                <ha-icon
                  .icon=${o5(this._currentPresetMode)}
                ></ha-icon>
              </gcp-icon-button>`:T}
        ${this.hasCustomFeature?C` <gcp-icon-button
                style=${k(s)}
                appearance="circular"
                @click=${e=>this.setPage(e,J.CUSTOM)}
              >
                ${this.customPageIcon?C`<ha-icon .icon=${this.customPageIcon}></ha-icon>`:C`<ha-svg-icon
                        .path=${d8[J.CUSTOM]}
                      ></ha-svg-icon>`}
              </gcp-icon-button>`:T}
      </div>
    `}static get styles(){return y`
      .button-group {
        display: flex;
        width: 100%;
        justify-content: center;
        gap: clamp(4px, 12px, 16px);
      }
    `}};$([D({attribute:!1})],b9.prototype,`hass`,void 0),$([D({attribute:!1})],b9.prototype,`entity`,void 0),$([D({attribute:!1})],b9.prototype,`hasAdjustTemperatureFeature`,void 0),$([D({attribute:!1})],b9.prototype,`hasClimateHvacModesFeature`,void 0),$([D({attribute:!1})],b9.prototype,`hasClimateFanModesFeature`,void 0),$([D({attribute:!1})],b9.prototype,`hasClimateSwingModesFeature`,void 0),$([D({attribute:!1})],b9.prototype,`hasClimatePresetModesFeature`,void 0),$([D({attribute:!1})],b9.prototype,`hasCustomFeature`,void 0),$([D({attribute:!1})],b9.prototype,`customPageIcon`,void 0),$([D({attribute:!1})],b9.prototype,`customPageIconColor`,void 0),$([D({attribute:!1})],b9.prototype,`setPage`,void 0),$([O()],b9.prototype,`_currentTemperature`,void 0),$([O()],b9.prototype,`_currentHvacMode`,void 0),$([O()],b9.prototype,`_currentFanMode`,void 0),$([O()],b9.prototype,`_currentSwingMode`,void 0),$([O()],b9.prototype,`_currentPresetMode`,void 0),b9=$([rn(`gcp-overview`)],b9),Tt();
/**
* @license
* Copyright 2020 Google LLC
* SPDX-License-Identifier: BSD-3-Clause
*/
const x9=Symbol.for(``),S9=e=>{if(e?.r===x9)return e?._$litStatic$},C9=e=>({_$litStatic$:e,r:x9}),w9=/* @__PURE__ */ new Map,T9=(e=>(t,...n)=>{let r=n.length,i,a,o=[],s=[],c,l=0,u=!1;for(;l<r;){for(c=t[l];l<r&&(a=n[l],(i=S9(a))!==void 0);)c+=i+t[++l],u=!0;l!==r&&s.push(a),o.push(c),l++}if(l===r&&o.push(t[r]),u){let e=o.join(`$$lit$$`);(t=w9.get(e))===void 0&&(o.raw=o,w9.set(e,t=o)),n=s}return e(t,...n)})(C);Cn();function E9(e,t,n,r,i,a){let o=`climate-${t}-modes`,s=C9(`gcp-${o}-control`);return T9` <${s}
        style=${k({display:a===o?void 0:`none`})}
        .language=${e.language}
        .callService=${e.callService}
        .version=${e.connection.haVersion}
        .entity=${n}
        .modes=${r}
        .featureStyle=${i}
      >
      </${s}>`}E(),Cn(),l8(),oo(),w8(),v8();function eS(e){let t=nS(e),{featureEntityObj:n,hasOverviewFeature:r,hasAdjustTemperatureFeature:i,hvac:a,fan:o,swing:s,preset:c}=t,l=sS(e),u=(e.scrollableFeaturePages?.length??0)>1,d=tS(e,t,l),f=n!==void 0,p=b8(e._config,J.CUSTOM),m=b8(e._config,e._activeFeaturePage),h=x8(e._config,e._activeFeaturePage);return C` ${f&&r&&e.hasSeparatedOverviewControls?C` <div
          class="controls-row"
          style=${k({"max-width":`208px`})}
        >
          <gcp-overview
            .hass=${e.hass}
            .entity=${n}
            .hasAdjustTemperatureFeature=${i}
            .hasClimateHvacModesFeature=${a.enabled}
            .hasClimateFanModesFeature=${o.enabled}
            .hasClimateSwingModesFeature=${s.enabled}
            .hasClimatePresetModesFeature=${c.enabled}
            .hasCustomFeature=${l.enabled}
            .customPageIcon=${`icon`in p?p.icon:void 0}
            .customPageIconColor=${x8(e._config,J.CUSTOM)}
            .setPage=${(t,n)=>e.setFeaturePage(t,n)}
          >
          </gcp-overview>
        </div>`:T}
  ${f&&(r&&!e.hasSeparatedOverviewControls||i||a.enabled||o.enabled||s.enabled||c.enabled)||l.enabled?C` <div
          class="controls-row"
          style=${k({"grid-template-columns":u?`36px auto 36px`:void 0,"max-width":u&&d?`300px`:u?`250px`:`208px`})}
        >
          ${u?C` <div style="display: flex; justify-self: start;">
                  <gcp-icon-button
                    appearance="square"
                    title="Back to first page"
                    @click=${t=>e.setFirstFeaturePage(t)}
                    style=${k({"--icon-color":h,"--bg-color":`color-mix(in srgb, ${h} 20%, transparent)`})}
                  >
                    ${`icon`in m?C`<ha-icon .icon=${m.icon}></ha-icon>`:C`<ha-svg-icon
                            .path=${m.path}
                          ></ha-svg-icon>`}
                  </gcp-icon-button>
                </div>`:T}
          ${f&&r&&!e.hasSeparatedOverviewControls?C` <gcp-overview
                  style=${k({display:e._activeFeaturePage===J.OVERVIEW?void 0:`none`})}
                  .hass=${e.hass}
                  .entity=${n}
                  .hasAdjustTemperatureFeature=${i}
                  .hasClimateHvacModesFeature=${a.enabled}
                  .hasClimateFanModesFeature=${o.enabled}
                  .hasClimateSwingModesFeature=${s.enabled}
                  .hasClimatePresetModesFeature=${c.enabled}
                  .hasCustomFeature=${l.enabled}
                  .customPageIcon=${`icon`in p?p.icon:void 0}
                  .customPageIconColor=${x8(e._config,J.CUSTOM)}
                  .setPage=${(t,n)=>e.setFeaturePage(t,n)}
                >
                </gcp-overview>`:T}
          ${f&&i?C` <gcp-climate-temperature-control
                  style=${k({display:e._activeFeaturePage===J.ADJUST_TEMPERATURE?void 0:`none`})}
                  .callService=${e.hass.callService}
                  .entity=${n}
                  .unitTemp=${e.hass.config.unit_system.temperature}
                >
                </gcp-climate-temperature-control>`:T}
          ${f&&a.enabled?E9(e.hass,`hvac`,n,a.modes,a.style,e._activeFeaturePage):T}
          ${f&&o.enabled?E9(e.hass,`fan`,n,o.modes,o.style,e._activeFeaturePage):T}
          ${f&&s.enabled?E9(e.hass,`swing`,n,s.modes,s.style,e._activeFeaturePage):T}
          ${f&&c.enabled?E9(e.hass,`preset`,n,c.modes,c.style,e._activeFeaturePage):T}
          ${l.enabled?C` <gcp-custom-control
                  style=${k({display:e._activeFeaturePage===J.CUSTOM?void 0:`none`})}
                  .hass=${e.hass}
                  .controls=${l.controls}
                  .defaultEntity=${e.featureEntity??e._config.entity}
                >
                </gcp-custom-control>`:T}
          ${u?C` <div style="display: flex; justify-self: end;">
                  <gcp-icon-button
                    appearance="plain"
                    @click=${t=>e.nextFeaturePage(t)}
                  >
                    <ha-svg-icon .path=${b6}></ha-svg-icon>
                  </gcp-icon-button>
                </div>`:T}
        </div>`:T}`}function tS(e,t,n){let{hvac:r,fan:i,swing:a,preset:o}=t,s=t.hasOverviewFeature&&!e.hasSeparatedOverviewControls?[t.hasAdjustTemperatureFeature,r.enabled,i.enabled,a.enabled,o.enabled,n.enabled].filter(Boolean).length:0,c=e=>e.enabled&&e.style!==`dropdown`&&e.modes.length>=5;return s>=5||n.controls.length>=5||c(r)||c(i)||c(a)||c(o)}function nS(e){let t={enabled:!1,modes:void 0,style:void 0},n={featureEntityObj:void 0,hasOverviewFeature:!1,hasAdjustTemperatureFeature:!1,hvac:t,fan:t,swing:t,preset:t};if(!e.featureEntity||!e.enabledFeaturePages?.length)return n;let r=e.enabledFeaturePages,i=r.includes(J.OVERVIEW),a=r.includes(J.ADJUST_TEMPERATURE),o=r.includes(J.CLIMATE_HVAC_MODES),s=r.includes(J.CLIMATE_FAN_MODES),c=r.includes(J.CLIMATE_SWING_MODES),l=r.includes(J.CLIMATE_PRESET_MODES);if(!(i||a||o||s||c||l))return n;let u=or(e.featureEntity)===`climate`?e.hass.states[e.featureEntity]:void 0;return u?{featureEntityObj:u,hasOverviewFeature:i,hasAdjustTemperatureFeature:a,hvac:rS(e,u,o),fan:iS(e,u,s),swing:aS(e,u,c),preset:oS(e,u,l)}:{...n,hasOverviewFeature:i,hasAdjustTemperatureFeature:a}}function rS(e,t,n){if(!n)return{enabled:!1,modes:void 0,style:void 0};let r=Y(e._config,J.CLIMATE_HVAC_MODES),i=r?.hvac_modes??t.attributes.hvac_modes??[],a=t.attributes.hvac_modes.filter(e=>i.includes(e)).sort(wi);return a.length?{enabled:!0,modes:a,style:r?.style}:{enabled:!1,modes:void 0,style:void 0}}function iS(e,t,n){if(!n)return{enabled:!1,modes:void 0,style:void 0};let r=Y(e._config,J.CLIMATE_FAN_MODES),i=r?.fan_modes??t.attributes.fan_modes??[],a=(t.attributes.fan_modes??[]).filter(e=>i.includes(e));return a.length?{enabled:!0,modes:a,style:r?.style}:{enabled:!1,modes:void 0,style:void 0}}function aS(e,t,n){if(!n)return{enabled:!1,modes:void 0,style:void 0};let r=Y(e._config,J.CLIMATE_SWING_MODES),i=r?.swing_modes??t.attributes.swing_modes??[],a=(t.attributes.swing_modes??[]).filter(e=>i.includes(e));return a.length?{enabled:!0,modes:a,style:r?.style}:{enabled:!1,modes:void 0,style:void 0}}function oS(e,t,n){if(!n)return{enabled:!1,modes:void 0,style:void 0};let r=Y(e._config,J.CLIMATE_PRESET_MODES),i=r?.preset_modes??t.attributes.preset_modes??[],a=(t.attributes.preset_modes??[]).filter(e=>i.includes(e));return a.length?{enabled:!0,modes:a,style:r?.style}:{enabled:!1,modes:void 0,style:void 0}}function sS(e){if(!e.enabledFeaturePages?.includes(J.CUSTOM))return{enabled:!1,controls:[]};let t=Y(e._config,J.CUSTOM)?.controls??[];return{enabled:t.length>0,controls:t}}cx();var cS,lS,uS,dS,fS,pS,mS,hS,gS,_S,vS,yS,bS,xS,SS,CS,wS,TS,ES,eC,tC,nC,rC,iC,aC,oC,sC=o((()=>{hi(),oo(),cS=ui([`default`,`equal`]),lS=ui([`default`,`ha`]),uS=ui([`auto`]),dS=ui([`basic`,`interpolation`,`gradient`]),fS=ui([`off`,`full`,`medium`,`small`]),pS=ui([`off`,`full`,`small`]),mS=ui([`severity`,`static`,`needle`,`on_main`]),hS=ui([`battery`,`fan-mode`,`hvac-mode`,`preset-mode`,`swing-mode`,`template`]),gS=ui([`attribute`,`entity`,`number`,`template`]),_S=ui([`normal`,`fast`,`off`]),vS=j({light_mode:N(),dark_mode:N()}),yS=j({from:P([A(),N()]),color:N()}),bS=j({pos:P([A(),N()]),color:N()}),xS=j({color:M(P([N(),vS])),type:gS,value:M(P([A(),N()])),attribute:M(N()),opacity:M(A()),label:M(li()),label_color:M(P([N(),vS])),precision:M(A())}),SS=j({color:M(P([N(),vS])),type:gS,value:M(P([A(),N()])),attribute:M(N()),opacity:M(A()),label:M(li()),label_color:M(P([N(),vS])),precision:M(A())}),CS=j({type:hS,value:M(N()),state:M(N()),threshold:M(A()),hide_label:M(li()),label_color:M(P([N(),vS])),tap_action:M(Ta),hold_action:M(Ta),double_tap_action:M(Ta)}),wS=j({left:M(CS),right:M(CS)}),TS=j({color:M(P([N(),vS])),type:gS,value:M(P([A(),N()])),attribute:M(N()),label:M(li()),precision:M(A())}),ES=j({color:M(P([N(),vS])),type:gS,value:M(P([A(),N()])),attribute:M(N())}),eC=j({value:M(N()),color:M(N()),font_size:M(N())}),tC=j({primary:M(eC),secondary:M(eC)}),nC=j({value:M(N()),color:M(N()),unit_of_measurement:M(N()),unit_before_value:M(li()),font_size_reduction:M(P([A(),N()])),tap_action:M(Ta),hold_action:M(Ta),double_tap_action:M(Ta)}),rC=j({primary:M(nC),secondary:M(nC)}),iC=j({main_needle:M(N()),main_min_indicator:M(N()),main_max_indicator:M(N()),main_setpoint_needle:M(N()),inner_needle:M(N()),inner_min_indicator:M(N()),inner_max_indicator:M(N()),inner_setpoint_needle:M(N())}),aC=j({attribute:M(N()),gradient:M(li()),gradient_background:M(li()),gradient_background_opacity:M(A()),gradient_resolution:M(P([uS,A()])),min:M(P([A(),N()])),max:M(P([A(),N()])),min_indicator:M(SS),max_indicator:M(SS),mode:M(mS),needle_color:M(P([N(),vS])),segments:M(P([N(),ci(yS),ci(bS)])),setpoint:M(ES),severity_centered:M(li()),severity_color_mode:M(dS),value:M(N()),round:M(pS)}),oC=ii(eo,j({header:M(N()),entity:M(N()),attribute:M(N()),entity2:M(N()),layout:M(cS),needle_style:M(lS),gradient:M(li()),gradient_background:M(li()),gradient_background_opacity:M(A()),gradient_resolution:M(P([uS,A()])),hide_background:M(li()),inner:M(aC),min:M(P([A(),N()])),max:M(P([A(),N()])),min_indicator:M(xS),max_indicator:M(xS),needle:M(li()),needle_color:M(P([N(),vS])),segments:M(P([N(),ci(yS),ci(bS)])),setpoint:M(TS),severity_centered:M(li()),severity_color_mode:M(dS),round:M(fS),titles:M(tC),icons:M(wS),value:M(N()),value_texts:M(rC),shapes:M(iC),entity_id:M(P([N(),ci(N())])),tap_action:M(Ta),hold_action:M(Ta),double_tap_action:M(Ta),feature_entity:M(N()),features:M(ci(si())),log_debug:M(li()),animation_speed:M(_S),card_mod:M(si()),uix:M(si())}))}));function cC(e,t){if(e.length!==t.length)return!1;for(let n=0;n<e.length;n++)if(!Object.is(e[n],t[n]))return!1;return!0}function lC(e,t=cC){let n=null;function r(...r){if(n&&Object.is(n.lastThis,this)&&t(r,n.lastArgs))return n.lastResult;let i=e.apply(this,r);return n={lastResult:i,lastArgs:r,lastThis:this},i}return r.clear=function(){n=null},r}var uC=o((()=>{})),dC,fC,pC,mC,hC,gC,_C,vC,yC,bC,xC,SC,CC,wC,TC,EC,ew,tw,nw,rw=o((()=>{uC(),l8(),oo(),e5(),dC=[{name:`header`,type:`string`}],fC=[{name:`entities`,iconPath:rb,type:`expandable`,expanded:!0,flatten:!0,schema:[{name:`entity`,selector:{entity:{}}},{name:`entity2`,selector:{entity:{}}}]}],pC=e=>[{value:`default`,label:Z(e,`default`)},{value:`equal`,label:Z(e,`equal`)}],mC=e=>[{value:`default`,label:Z(e,`default`)},{value:`ha`,label:Z(e,`ha`)}],hC=e=>[{name:`styling`,iconPath:hb,type:`expandable`,expanded:!0,flatten:!0,schema:[{name:`layout`,selector:{select:{mode:`dropdown`,options:pC(e)}}},{name:`needle_style`,selector:{select:{mode:`dropdown`,options:mC(e)}}}]}],gC=[{name:`titles`,iconPath:u6,type:`expandable`,flatten:!1,schema:[{name:`primary`,iconPath:ub,type:`expandable`,flatten:!1,expanded:!0,schema:[{name:`value`,selector:{template:{}}},{name:`color`,selector:{template:{}}},{name:`font_size`,selector:{template:{}}}]},{name:`secondary`,iconPath:db,type:`expandable`,flatten:!1,schema:[{name:`value`,selector:{template:{}}},{name:`color`,selector:{template:{}}},{name:`font_size`,selector:{template:{}}}]}]}],_C=[{name:`value_texts`,iconPath:mb,type:`expandable`,flatten:!1,schema:[{type:`constant`,name:`value_texts_note1`},{type:`constant`,name:`value_texts_note2`,value:`secondary: ""`},{type:`constant`,name:`value_texts_note3`},{name:`primary`,iconPath:ub,type:`expandable`,flatten:!1,expanded:!0,schema:[{name:`value`,selector:{template:{}}},{name:`color`,selector:{template:{}}},{name:`unit_of_measurement`,selector:{template:{}}},{name:`unit_before_value`,selector:{boolean:{}}},{name:`font_size_reduction`,selector:{number:{mode:`slider`,step:.5,max:15,min:0}}}]},{name:`secondary`,iconPath:db,type:`expandable`,flatten:!1,schema:[{name:`value`,selector:{template:{}}},{name:`color`,selector:{template:{}}},{name:`unit_of_measurement`,selector:{template:{}}},{name:`unit_before_value`,selector:{boolean:{}}}]}]}],vC=e=>[{value:`battery`,label:Z(e,`battery`)},{value:`fan-mode`,label:Z(e,`fan_mode`)},{value:`hvac-mode`,label:Z(e,`hvac_mode`)},{value:`preset-mode`,label:Z(e,`preset_mode`)},{value:`swing-mode`,label:Z(e,`swing_mode`)},{value:`template`,label:Z(e,`template`)}],yC=(e,t,n,r)=>{let i=t===`left`?C6:w6,a={name:`type`,selector:{select:{mode:`dropdown`,options:vC(e)}}},o=[{name:`value`,selector:{entity:{domain:[`sensor`]}}},{name:`state`,selector:{entity:{domain:[`sensor`]}}},{type:`grid`,schema:[{name:`threshold`,selector:{number:{mode:`box`,step:`any`,min:0,max:100}}},{name:`hide_label`,selector:{boolean:{}}}]},...r?[]:[{name:`label_color`,selector:{template:{}}}]],s=[{name:`value`,selector:{entity:{domain:[`climate`]}}},{name:`hide_label`,selector:{boolean:{}}},...r?[]:[{name:`label_color`,selector:{template:{}}}]];return{name:t,iconPath:i,type:`expandable`,flatten:!1,expanded:!1,schema:[a,...n===`battery`?o:n===`fan-mode`||n===`hvac-mode`||n===`preset-mode`||n===`swing-mode`?s:n===`template`?[{name:`value`,selector:{template:{}}}]:[]]}},bC=lC((e,t,n,r,i)=>[{name:`icons`,iconPath:Sb,type:`expandable`,flatten:!1,schema:[yC(e,`left`,t,n),yC(e,`right`,r,i)]}]),xC=[{name:`interactions`,type:`expandable`,flatten:!0,iconPath:ob,schema:[{name:`tap_action`,selector:{ui_action:{default_action:`more-info`}}},{name:`primary_value_text_tap_action`,selector:{ui_action:{default_action:`none`}}},{name:`secondary_value_text_tap_action`,selector:{ui_action:{default_action:`none`}}},{name:``,type:`optional_actions`,flatten:!0,schema:[`hold_action`,`double_tap_action`,`primary_value_text_hold_action`,`primary_value_text_double_tap_action`,`secondary_value_text_hold_action`,`secondary_value_text_double_tap_action`,`icon_left_tap_action`,`icon_left_hold_action`,`icon_left_double_tap_action`,`icon_right_tap_action`,`icon_right_hold_action`,`icon_right_double_tap_action`].map(e=>({name:e,selector:{ui_action:{default_action:`none`}}}))}]}],SC=[{type:`constant`,name:`features_max_icons`},{name:`feature_entity`,selector:{entity:{domain:[`climate`]}}}],CC=lC(()=>[{type:`constant`,name:`adjust_temperature_text`}]),wC=lC((e,t,n)=>[{name:`fan_style`,selector:{select:{multiple:!1,mode:`list`,options:[`dropdown`,`icons`].map(t=>({value:t,label:Z(e,t)}))}}},{name:`customise_fan_modes`,selector:{boolean:{}}},...n?[{name:`fan_modes`,selector:{select:{reorder:!0,multiple:!0,options:(t?.attributes.fan_modes||[]).concat().map(t=>({value:t,label:Z(e,`features.fan_modes.${t.toLowerCase()}`)}))}}}]:[]]),TC=lC((e,t,n)=>[{name:`hvac_style`,selector:{select:{multiple:!1,mode:`list`,options:[`dropdown`,`icons`].map(t=>({value:t,label:Z(e,t)}))}}},{name:`customise_hvac_modes`,selector:{boolean:{}}},...n?[{name:`hvac_modes`,selector:{select:{reorder:!0,multiple:!0,options:(t?.attributes.hvac_modes||[]).concat().sort(wi).map(t=>({value:t,label:Z(e,`features.hvac_modes.${t.toLowerCase()}`)}))}}}]:[]]),EC=lC((e,t,n)=>[{name:`preset_style`,selector:{select:{multiple:!1,mode:`list`,options:[`dropdown`,`icons`].map(t=>({value:t,label:Z(e,t)}))}}},{name:`customise_preset_modes`,selector:{boolean:{}}},...n?[{name:`preset_modes`,selector:{select:{reorder:!0,multiple:!0,options:(t?.attributes.preset_modes||[]).concat().map(t=>({value:t,label:Z(e,`features.preset_modes.${t.toLowerCase()}`)}))}}}]:[]]),ew=lC((e,t,n)=>[{name:`swing_style`,selector:{select:{multiple:!1,mode:`list`,options:[`dropdown`,`icons`].map(t=>({value:t,label:Z(e,t)}))}}},{name:`customise_swing_modes`,selector:{boolean:{}}},...n?[{name:`swing_modes`,selector:{select:{reorder:!0,multiple:!0,options:(t?.attributes.swing_modes||[]).concat().map(t=>({value:t,label:Z(e,`features.swing_modes.${t.toLowerCase()}`)}))}}}]:[]]),tw=lC(()=>[{type:`constant`,name:`custom_text`},{name:`page_icon`,selector:{icon:{}}},{name:`page_icon_color`,selector:{text:{}}}]),nw=lC(()=>[{name:`separated_overview`,selector:{boolean:{}}}])}));function iw(e,t){let n=e.hass,r=n.locale.language,i=hC(r),a=t.icons?.left?.type??void 0,o=t.icons?.left?.hide_label??void 0,s=t.icons?.right?.type??void 0,c=t.icons?.right?.hide_label??void 0,l=bC(r,a,o,s,c),u=t.feature_entity===void 0?t?.entity?.startsWith(`climate`)?t.entity:void 0:t.feature_entity,d={adjust_temperature:y8(t,J.ADJUST_TEMPERATURE),climate_fan_modes:y8(t,J.CLIMATE_FAN_MODES),climate_hvac_modes:y8(t,J.CLIMATE_HVAC_MODES),climate_preset_modes:y8(t,J.CLIMATE_PRESET_MODES),climate_swing_modes:y8(t,J.CLIMATE_SWING_MODES),custom:y8(t,J.CUSTOM),overview:y8(t,J.OVERVIEW)},f=u?n.states[u]:void 0,p=f!==void 0,m=nw(),h=tw(),g=CC(),_=d.climate_fan_modes?Y(t,J.CLIMATE_FAN_MODES)?.fan_modes!==void 0:!1,v=wC(r,f,_),y=d.climate_hvac_modes?Y(t,J.CLIMATE_HVAC_MODES)?.hvac_modes!==void 0:!1,b=TC(r,f,y),ee=d.climate_swing_modes?Y(t,J.CLIMATE_SWING_MODES)?.swing_modes!==void 0:!1,te=ew(r,f,ee),ne=d.climate_preset_modes?Y(t,J.CLIMATE_PRESET_MODES)?.preset_modes!==void 0:!1,re=EC(r,f,ne),ie=[...dC,...fC,...i,...gC,..._C,...l,...xC];return C` ${e.createHAForm(t,ie,!0)}
    <ha-expansion-panel
      class="expansion-panel"
      outlined
      .header="${Z(r,`features`)}"
    >
      <ha-icon slot="leading-icon" icon="mdi:list-box"></ha-icon>
      <div class="content">
        ${e.createHAForm(t,SC,!0)}
        ${p&&d.overview?C` <ha-expansion-panel
                class="expansion-panel"
                outlined
                expanded
                .header="${Z(r,`overview`)}"
              >
                <ha-icon slot="leading-icon" icon="mdi:glasses"></ha-icon>
                <div class="content">
                  ${e.createHAForm(t,m)}
                </div>
                <div class="button-bottom">
                  ${e.createButton(Z(r,`delete_feature`),()=>e.deleteFeature(J.OVERVIEW),`mdi:trash-can`,`small`,`danger`,`plain`)}
                </div>
              </ha-expansion-panel>`:T}
        ${p&&d.adjust_temperature?C` <ha-expansion-panel
                class="expansion-panel"
                outlined
                expanded
                .header="${Z(r,`adjust_temperature`)}"
              >
                <ha-icon slot="leading-icon" icon="mdi:thermometer"></ha-icon>
                <div class="content">
                  ${e.createHAForm(t,g)}
                </div>
                <div class="button-bottom">
                  ${e.createButton(Z(r,`delete_feature`),()=>e.deleteFeature(J.ADJUST_TEMPERATURE),`mdi:trash-can`,`small`,`danger`,`plain`)}
                </div>
              </ha-expansion-panel>`:T}
        ${p&&d.climate_hvac_modes?C` <ha-expansion-panel
                class="expansion-panel"
                outlined
                expanded
                .header="${Z(r,`climate_hvac_modes`)}"
              >
                <ha-icon slot="leading-icon" icon="mdi:hvac"></ha-icon>
                <div class="content">
                  ${e.createHAForm(t,b)}
                </div>
                <div class="button-bottom">
                  ${e.createButton(Z(r,`delete_feature`),()=>e.deleteFeature(J.CLIMATE_HVAC_MODES),`mdi:trash-can`,`small`,`danger`,`plain`)}
                </div>
              </ha-expansion-panel>`:T}
        ${p&&d.climate_fan_modes?C` <ha-expansion-panel
                class="expansion-panel"
                outlined
                expanded
                .header="${Z(r,`climate_fan_modes`)}"
              >
                <ha-icon slot="leading-icon" icon="mdi:fan"></ha-icon>
                <div class="content">
                  ${e.createHAForm(t,v)}
                </div>
                <div class="button-bottom">
                  ${e.createButton(Z(r,`delete_feature`),()=>e.deleteFeature(J.CLIMATE_FAN_MODES),`mdi:trash-can`,`small`,`danger`,`plain`)}
                </div>
              </ha-expansion-panel>`:T}
        ${p&&d.climate_swing_modes?C` <ha-expansion-panel
                class="expansion-panel"
                outlined
                expanded
                .header="${Z(r,`climate_swing_modes`)}"
              >
                <ha-icon
                  slot="leading-icon"
                  icon="mdi:arrow-oscillating"
                ></ha-icon>
                <div class="content">
                  ${e.createHAForm(t,te)}
                </div>
                <div class="button-bottom">
                  ${e.createButton(Z(r,`delete_feature`),()=>e.deleteFeature(J.CLIMATE_SWING_MODES),`mdi:trash-can`,`small`,`danger`,`plain`)}
                </div>
              </ha-expansion-panel>`:T}
        ${p&&d.climate_preset_modes?C` <ha-expansion-panel
                class="expansion-panel"
                outlined
                expanded
                .header="${Z(r,`climate_preset_modes`)}"
              >
                <ha-icon
                  slot="leading-icon"
                  icon="mdi:play-circle-outline"
                ></ha-icon>
                <div class="content">
                  ${e.createHAForm(t,re)}
                </div>
                <div class="button-bottom">
                  ${e.createButton(Z(r,`delete_feature`),()=>e.deleteFeature(J.CLIMATE_PRESET_MODES),`mdi:trash-can`,`small`,`danger`,`plain`)}
                </div>
              </ha-expansion-panel>`:T}
        ${d.custom?C` <ha-expansion-panel
                class="expansion-panel"
                outlined
                expanded
                .header="${Z(r,`custom`)}"
              >
                <ha-icon slot="leading-icon" icon="mdi:tune"></ha-icon>
                <div class="content">
                  ${e.createHAForm(t,h)}
                </div>
                <div class="button-bottom">
                  ${e.createButton(Z(r,`delete_feature`),()=>e.deleteFeature(J.CUSTOM),`mdi:trash-can`,`small`,`danger`,`plain`)}
                </div>
              </ha-expansion-panel>`:T}
        <ha-dropdown @wa-select=${e.addFeature}>
          <ha-button
            size="small"
            variant="brand"
            appearance="filled"
            slot="trigger"
          >
            <ha-icon
              icon="mdi:plus"
              slot="start"
              style="color: inherit"
            ></ha-icon>
            ${Z(r,`add_feature`)}
          </ha-button>
          ${aw(d,p,r)}
        </ha-dropdown>
      </div>
    </ha-expansion-panel>`}function aw(e,t,n){let r=e.overview&&e.adjust_temperature&&e.climate_hvac_modes&&e.climate_fan_modes&&e.climate_swing_modes&&e.climate_preset_modes;return C`
    ${(!t||r)&&e.custom?C` <ha-dropdown-item>
            <ha-icon icon="mdi:minus-box-outline" slot="icon"></ha-icon>
            ${Z(n,`no_items_available`)}
          </ha-dropdown-item>`:T}
    ${t&&!e.overview?C` <ha-dropdown-item .value=${J.OVERVIEW}>
            <ha-icon icon="mdi:glasses" slot="icon"></ha-icon>
            ${Z(n,`overview`)}
          </ha-dropdown-item>`:T}
    ${t&&!e.adjust_temperature?C` <ha-dropdown-item .value=${J.ADJUST_TEMPERATURE}>
            <ha-icon icon="mdi:thermometer" slot="icon"></ha-icon>
            ${Z(n,`adjust_temperature`)}
          </ha-dropdown-item>`:T}
    ${t&&!e.climate_hvac_modes?C` <ha-dropdown-item .value=${J.CLIMATE_HVAC_MODES}>
            <ha-icon icon="mdi:hvac" slot="icon"></ha-icon>
            ${Z(n,`climate_hvac_modes`)}
          </ha-dropdown-item>`:T}
    ${t&&!e.climate_fan_modes?C` <ha-dropdown-item .value=${J.CLIMATE_FAN_MODES}>
            <ha-icon icon="mdi:fan" slot="icon"></ha-icon>
            ${Z(n,`climate_fan_modes`)}
          </ha-dropdown-item>`:T}
    ${t&&!e.climate_swing_modes?C` <ha-dropdown-item .value=${J.CLIMATE_SWING_MODES}>
            <ha-icon icon="mdi:arrow-oscillating" slot="icon"></ha-icon>
            ${Z(n,`climate_swing_modes`)}
          </ha-dropdown-item>`:T}
    ${t&&!e.climate_preset_modes?C` <ha-dropdown-item .value=${J.CLIMATE_PRESET_MODES}>
            <ha-icon icon="mdi:format-list-bulleted" slot="icon"></ha-icon>
            ${Z(n,`climate_preset_modes`)}
          </ha-dropdown-item>`:T}
    ${e.custom?T:C` <ha-dropdown-item .value=${J.CUSTOM}>
            <ha-icon icon="mdi:tune" slot="icon"></ha-icon>
            ${Z(n,`custom`)}
          </ha-dropdown-item>`}
  `}var ow=o((()=>{E(),w8(),rw(),e5(),v8()}));function sw(e,t){let n=t===`from`?`from`:t===`pos`?`pos`:null;if(!n)return!1;for(let t=0;t<e.length-1;t++)if(e[t]?.[n]>e[t+1]?.[n])return!1;return!0}var cw,lw=o((()=>{uC(),l8(),e5(),cw=lC((e,t,n,r,i,a,o,s,c,l,u,d,f,p)=>[{name:`attribute`,selector:{attribute:{entity_id:t}}},...n||r?[{type:`grid`,name:``,schema:[...n?[{name:`min`,selector:{number:{mode:`box`,step:`any`}}}]:[],...r?[{name:`max`,selector:{number:{mode:`box`,step:`any`}}}]:[]]}]:[],{type:`grid`,name:``,schema:[{name:`needle`,selector:{boolean:{}}},...s&&i?[{type:`grid`,name:``,schema:[{name:`gradient`,selector:{boolean:{}}},{type:`constant`,name:`spacer`}]}]:[{type:`constant`,name:`spacer`}]]},...a?[{type:`grid`,name:``,schema:[{name:`severity_color_mode`,selector:{select:{mode:`dropdown`,options:[{value:`basic`,label:Z(e,`basic`)},{value:`interpolation`,label:Z(e,`interpolation`)},{value:`gradient`,label:Z(e,`gradient`)}]}}},{name:`severity_centered`,selector:{boolean:{}}}]},{type:`grid`,name:``,schema:[{name:`gradient_background`,selector:{boolean:{}}},{type:`constant`,name:`spacer`}]}]:[],...s&&!i?[{type:`constant`,name:`configure_segments`}]:[],...o?[{type:`grid`,name:``,schema:[{name:`gradient_background_opacity`,selector:{number:{mode:`slider`,min:0,max:1,step:.01}}}]}]:[],{name:`round`,selector:{select:{mode:`dropdown`,options:[{value:`off`,label:Z(e,`round_off`)},{value:`full`,label:Z(e,`round_full`)},{value:`medium`,label:Z(e,`round_medium`)},{value:`small`,label:Z(e,`round_small`)}]}}},{name:`min_indicator`,iconPath:ib,type:`expandable`,expanded:c!==void 0,flatten:!1,schema:[{name:`type`,selector:{select:{mode:`dropdown`,options:[...t===void 0?[{}]:[{value:`attribute`,label:Z(e,`attribute_main`)}],{value:`entity`,label:Z(e,`setpoint_entity`)},{value:`number`,label:Z(e,`number`)},{value:`template`,label:Z(e,`template`)}]}}},...c===`attribute`?[{name:`value`,selector:{attribute:{entity_id:t}}}]:[],...c===`entity`?[{name:`value`,selector:{entity:{domain:[`counter`,`input_number`,`number`,`sensor`]}}}]:[],...c===`number`?[{name:`value`,selector:{number:{mode:`box`}}}]:[],...c===`template`?[{name:`value`,selector:{template:{}}}]:[],...c===void 0?[]:[{name:`color`,selector:{template:{}}},{name:`opacity`,selector:{number:{mode:`slider`,min:0,max:1,step:.01}}},{name:`label`,selector:{boolean:{}}},...l?[{name:`label_color`,selector:{template:{}}},{name:`precision`,selector:{number:{mode:`slider`,step:1,min:0,max:3}}}]:[]]]},{name:`max_indicator`,iconPath:ab,type:`expandable`,expanded:u!==void 0,flatten:!1,schema:[{name:`type`,selector:{select:{mode:`dropdown`,options:[...t===void 0?[{}]:[{value:`attribute`,label:Z(e,`attribute_main`)}],{value:`entity`,label:Z(e,`setpoint_entity`)},{value:`number`,label:Z(e,`number`)},{value:`template`,label:Z(e,`template`)}]}}},...u===`attribute`?[{name:`value`,selector:{attribute:{entity_id:t}}}]:[],...u===`entity`?[{name:`value`,selector:{entity:{domain:[`counter`,`input_number`,`number`,`sensor`]}}}]:[],...u===`number`?[{name:`value`,selector:{number:{mode:`box`}}}]:[],...u===`template`?[{name:`value`,selector:{template:{}}}]:[],...u===void 0?[]:[{name:`color`,selector:{template:{}}},{name:`opacity`,selector:{number:{mode:`slider`,min:0,max:1,step:.01}}},{name:`label`,selector:{boolean:{}}},...d?[{name:`label_color`,selector:{template:{}}},{name:`precision`,selector:{number:{mode:`slider`,step:1,min:0,max:3}}}]:[]]]},{name:`setpoint`,iconPath:v6,type:`expandable`,expanded:f!==void 0,flatten:!1,schema:[{name:`type`,selector:{select:{mode:`dropdown`,options:[...t===void 0?[{}]:[{value:`attribute`,label:Z(e,`attribute_main`)}],{value:`entity`,label:Z(e,`setpoint_entity`)},{value:`number`,label:Z(e,`number`)},{value:`template`,label:Z(e,`template`)}]}}},...f===`attribute`?[{name:`value`,selector:{attribute:{entity_id:t}}}]:[],...f===`entity`?[{name:`value`,selector:{entity:{domain:[`counter`,`input_number`,`number`,`sensor`]}}}]:[],...f===`number`?[{name:`value`,selector:{number:{mode:`box`}}}]:[],...f===`template`?[{name:`value`,selector:{template:{}}}]:[],{name:`color`,selector:{template:{}}},{name:`label`,selector:{boolean:{}}},...p?[{name:`precision`,selector:{number:{mode:`slider`,step:1,min:0,max:3}}}]:[]]}])}));function uw(e,t){let n=e.hass.locale.language,r=t.needle!==!0,i=t.segments,a=i!=null,o=i2(u3).safeParse(i),s=i2(d3).safeParse(i),c=o.success?`from`:s.success?`pos`:a&&typeof i==`string`?`template`:`none`,l=c!==`template`,u=Array.isArray(i)&&i.length>1&&!sw(i,c),d=t.gradient||t.needle!==!0&&t.gradient_background,f=(c===`from`||c===`pos`)&&d,p=t.needle!==!0,m=(t.needle!==!0&&t.gradient_background)??!1,h=t.needle===!0,g=t.min_indicator?.type??void 0,_=t.min_indicator?.label??!1,v=t.max_indicator?.type??void 0,y=t.max_indicator?.label??!1,b=t.setpoint?.type??void 0,ee=t.setpoint?.label??!1,te=cw(n,t.entity,!lo(t.min),!lo(t.max),a,p,m,h,g,_,v,y,b,ee);return C` <div class="content">
    ${l?C`<ha-expansion-panel
            class="expansion-panel"
            outlined
            expanded
            .header="${Z(n,`segments`)}"
          >
            <ha-icon slot="leading-icon" icon="mdi:segment"></ha-icon>
            <div class="content">
              ${f?e.createConvertSegmentsAlert(`main`,r,c):T}
              ${c===`from`?o.data.map((t,n)=>e.createSegmentPanel(`main`,`from`,t,n)):c===`pos`?s.data.map((t,n)=>e.createSegmentPanel(`main`,`pos`,t,n)):T}
              ${e.createButton(Z(n,`add_segment`),()=>e.addSegment(`main`),`mdi:plus`,`small`,`brand`,`filled`)}
              ${u?e.createButton(Z(n,`sort`),()=>e.sortSegments(`main`),`mdi:sort`,`small`,`neutral`,`plain`):T}
            </div>
          </ha-expansion-panel>`:T}
    ${e.createHAForm(t,te,!0,`main`)}
  </div>`}var dw=o((()=>{E(),f3(),lw(),e5(),c3()})),fw,pw,mw=o((()=>{uC(),l8(),e5(),fw=[{name:`enable_inner`,selector:{boolean:{}}}],pw=lC((e,t,n,r,i,a,o,s,c,l,u,d,f,p)=>[{type:`grid`,name:`inner`,flatten:!1,column_min_width:`100%`,schema:[{name:`attribute`,selector:{attribute:{entity_id:t}}},...n||r?[{type:`grid`,column_min_width:`100px`,schema:[...n?[{name:`min`,selector:{number:{mode:`box`,step:`any`}}}]:[],...r?[{name:`max`,selector:{number:{mode:`box`,step:`any`}}}]:[]]}]:[],{type:`grid`,name:``,column_min_width:`100px`,schema:[{name:`mode`,selector:{select:{mode:`dropdown`,options:[{value:`severity`,label:Z(e,`inner_mode_options.severity`)},{value:`static`,label:Z(e,`inner_mode_options.static`)},{value:`needle`,label:Z(e,`inner_mode_options.needle`)},{value:`on_main`,label:Z(e,`inner_mode_options.on_main`)}]}}},...s&&i?[{type:`grid`,name:``,schema:[{name:`gradient`,selector:{boolean:{}}},{type:`constant`,name:`spacer`}]}]:[{type:`constant`,name:`spacer`}]]},...a?[{type:`grid`,name:``,column_min_width:`100px`,schema:[{name:`severity_color_mode`,selector:{select:{mode:`dropdown`,options:[{value:`basic`,label:Z(e,`basic`)},{value:`interpolation`,label:Z(e,`interpolation`)},{value:`gradient`,label:Z(e,`gradient`)}]}}},{name:`severity_centered`,selector:{boolean:{}}}]},{type:`grid`,name:``,column_min_width:`100px`,schema:[{name:`gradient_background`,selector:{boolean:{}}},{type:`constant`,name:`spacer`}]}]:[],...s&&!i?[{type:`constant`,name:`configure_segments`}]:[],...o?[{type:`grid`,name:``,schema:[{name:`gradient_background_opacity`,selector:{number:{mode:`slider`,min:0,max:1,step:.01}}}]}]:[],{name:`round`,selector:{select:{mode:`dropdown`,options:[{value:`off`,label:Z(e,`round_off`)},{value:`full`,label:Z(e,`round_full`)},{value:`small`,label:Z(e,`round_small`)}]}}},{name:`min_indicator`,iconPath:ib,type:`expandable`,expanded:c!==void 0,flatten:!1,schema:[{name:`type`,selector:{select:{mode:`dropdown`,options:[...t===void 0?[{}]:[{value:`attribute`,label:Z(e,`attribute_inner`)}],{value:`entity`,label:Z(e,`setpoint_entity`)},{value:`number`,label:Z(e,`number`)},{value:`template`,label:Z(e,`template`)}]}}},...c===`attribute`?[{name:`value`,selector:{attribute:{entity_id:t}}}]:[],...c===`entity`?[{name:`value`,selector:{entity:{domain:[`counter`,`input_number`,`number`,`sensor`]}}}]:[],...c===`number`?[{name:`value`,selector:{number:{mode:`box`,step:`any`}}}]:[],...c===`template`?[{name:`value`,selector:{template:{}}}]:[],...c===void 0?[]:[{name:`color`,selector:{template:{}}},{name:`opacity`,selector:{number:{mode:`slider`,min:0,max:1,step:.01}}},...p?[{name:`label`,selector:{boolean:{}}},...l?[{name:`label_color`,selector:{template:{}}},{name:`precision`,selector:{number:{mode:`slider`,step:1,min:0,max:3}}}]:[]]:[]]]},{name:`max_indicator`,iconPath:ab,type:`expandable`,expanded:u!==void 0,flatten:!1,schema:[{name:`type`,selector:{select:{mode:`dropdown`,options:[...t===void 0?[{}]:[{value:`attribute`,label:Z(e,`attribute_inner`)}],{value:`entity`,label:Z(e,`setpoint_entity`)},{value:`number`,label:Z(e,`number`)},{value:`template`,label:Z(e,`template`)}]}}},...u===`attribute`?[{name:`value`,selector:{attribute:{entity_id:t}}}]:[],...u===`entity`?[{name:`value`,selector:{entity:{domain:[`counter`,`input_number`,`number`,`sensor`]}}}]:[],...u===`number`?[{name:`value`,selector:{number:{mode:`box`,step:`any`}}}]:[],...u===`template`?[{name:`value`,selector:{template:{}}}]:[],...u===void 0?[]:[{name:`color`,selector:{template:{}}},{name:`opacity`,selector:{number:{mode:`slider`,min:0,max:1,step:.01}}},...p?[{name:`label`,selector:{boolean:{}}},...d?[{name:`label_color`,selector:{template:{}}},{name:`precision`,selector:{number:{mode:`slider`,step:1,min:0,max:3}}}]:[]]:[]]]},{name:`setpoint`,iconPath:v6,type:`expandable`,flatten:!1,schema:[{name:`type`,selector:{select:{mode:`dropdown`,options:[...t===void 0?[{}]:[{value:`attribute`,label:Z(e,`attribute_inner`)}],{value:`entity`,label:Z(e,`setpoint_entity`)},{value:`number`,label:Z(e,`number`)},{value:`template`,label:Z(e,`template`)}]}}},...f===`attribute`?[{name:`value`,selector:{attribute:{entity_id:t}}}]:[],...f===`entity`?[{name:`value`,selector:{entity:{domain:[`counter`,`input_number`,`number`,`sensor`]}}}]:[],...f===`number`?[{name:`value`,selector:{number:{mode:`box`,step:`any`}}}]:[],...f===`template`?[{name:`value`,selector:{template:{}}}]:[],{name:`color`,selector:{template:{}}}]}]}])}));function hw(e,t){let n=e.hass.locale.language,r=t.inner!==void 0,i,a,o,s,c,l,u,d,f;if(r){let e=t.inner.segments,r=e!=null;a=i2(u3).safeParse(e),o=i2(d3).safeParse(e),s=a.success?`from`:o.success?`pos`:r&&typeof e==`string`?`template`:`none`,c=s!==`template`,l=Array.isArray(e)&&e.length>1&&!sw(e,s),u=t.inner.gradient||t.inner?.mode===`severity`&&t.inner?.gradient_background,d=s!==`none`&&u===!0;let p=t.inner?.mode??R.inner.mode;i=p===`severity`;let m=i,h=(i&&t.inner?.gradient_background)??!1,g=[`static`,`needle`].includes(p),_=t.inner?.min_indicator?.type??void 0,v=t.inner?.min_indicator?.label??!1,y=t.inner?.max_indicator?.type??void 0,b=t.inner?.max_indicator?.label??!1,ee=t.inner?.setpoint?.type??void 0,te=t.layout??R.ui.layout,ne=_5[te].minMax.labelTextPath!==void 0;f=pw(n,t.entity2,!lo(t.inner?.min),!lo(t.inner?.max),r,m,h,g,_,v,y,b,ee,ne)}return C`
    ${e.createHAForm(t,fw)}
    ${r?C` <div class="content">
            ${c?C` <ha-expansion-panel
                    class="expansion-panel"
                    outlined
                    expanded
                    .header="${Z(n,`segments`)}"
                  >
                    <ha-icon slot="leading-icon" icon="mdi:segment"></ha-icon>
                    <div class="content">
                      ${d?e.createConvertSegmentsAlert(`inner`,i,s):T}
                      ${s===`from`?C`${a.data.map((t,n)=>e.createSegmentPanel(`inner`,`from`,t,n))}`:s===`pos`?C`${o.data.map((t,n)=>e.createSegmentPanel(`inner`,`pos`,t,n))}`:T}
                      ${e.createButton(Z(n,`add_segment`),()=>e.addSegment(`inner`),`mdi:plus`,`small`,`brand`,`filled`)}
                      ${l?e.createButton(Z(n,`sort`),()=>e.sortSegments(`inner`),`mdi:sort`,`small`,`neutral`,`plain`):T}
                    </div>
                  </ha-expansion-panel>`:T}
            ${e.createHAForm(t,f,!0,`inner`)}
          </div>`:T}
  `}var gw=o((()=>{c3(),f3(),v5(),mw(),gs(),uo(),E(),e5()})),_w,vw=o((()=>{uC(),l8(),e5(),gs(),ox(),_w=lC((e,t,n,r,i,a)=>[{name:`main_gauge`,iconPath:y6,type:`expandable`,flatten:!0,expanded:!0,schema:[{name:`gradient_resolution_mode`,disabled:!t,selector:{select:{multiple:!1,mode:`list`,options:[`auto`,`numerical`].map(t=>({value:t,label:Z(e,t)}))}}},...n===`numerical`?[{name:`gradient_resolution`,disabled:!t,selector:{number:{mode:`box`,step:1,min:R.gradient.numericalResolutionMin,max:R.gradient.numericalResolutionMax}}}]:[]]},...r?[{name:`inner`,iconPath:S6,type:`expandable`,flatten:!1,expanded:!0,schema:[{name:`gradient_resolution_mode`,disabled:!i,selector:{select:{multiple:!1,mode:`list`,options:[`auto`,`numerical`].map(t=>({value:t,label:Z(e,t)}))}}},...a===`numerical`?[{name:`gradient_resolution`,disabled:!t,selector:{number:{mode:`box`,step:1,min:R.gradient.numericalResolutionMin,max:R.gradient.numericalResolutionMax}}}]:[]]}]:[],{name:`ui`,iconPath:hb,type:`expandable`,expanded:!0,flatten:!0,schema:[{name:`animation_speed`,selector:{select:{mode:`dropdown`,options:ax.map(t=>({value:t,label:Z(e,t)}))}}}]},{name:`shapes`,iconPath:xb,type:`expandable`,flatten:!1,schema:[{name:`main_needle`,selector:{template:{}}},{name:`main_min_indicator`,selector:{template:{}}},{name:`main_max_indicator`,selector:{template:{}}},{name:`main_setpoint_needle`,selector:{template:{}}},{name:`inner_needle`,selector:{template:{}}},{name:`inner_min_indicator`,selector:{template:{}}},{name:`inner_max_indicator`,selector:{template:{}}},{name:`inner_setpoint_needle`,selector:{template:{}}}]}])}));function yw(e,t){let n=e.hass.locale.language,r=(t.segments!=null&&(t.needle&&t.gradient||t.gradient_background))??!1,i=X.isNumeric(t.gradient_resolution)?`numerical`:`auto`,a=t.inner!==void 0,o,s;if(a){let e=t.inner.segments,n=t.inner.mode??R.inner.mode;o=(e!=null&&([`static`,`needle`].includes(n)&&t.inner.gradient||t.inner.gradient_background))??!1,s=X.isNumeric(t.inner.gradient_resolution)?`numerical`:`auto`}let c=_w(n,r,i,a,o,s);return C` ${e.createHAForm(t,c,!0)}`}var bw=o((()=>{E(),gs(),cx(),vw()})),xw=/* @__PURE__ */ c({GaugeCardProEditor:()=>Cw}),Sw,Cw,ww=o((()=>{E(),hn(),hi(),Cn(),c3(),oo(),bo(),w8(),sC(),f3(),gs(),wo(),e5(),cx(),ow(),dw(),gw(),bw(),v8(),rs(),Sw=[`general`,`main_gauge`,`inner_gauge`,`advanced`],Cw=class extends en{constructor(...e){super(...e),this._currTab=`general`,this._computeLabel=(e,t=`none`)=>Z(this.hass.locale.language,e.name,t)}connectedCallback(){super.connectedCallback(),vo()}setConfig(e){e=is(e),Er(e,oC),this._config=e,Tn(this,`config-changed`,{config:e})}get _editorContext(){return{hass:this.hass,createHAForm:this.createHAForm.bind(this),createButton:this.createButton.bind(this),createConvertSegmentsAlert:this.createConvertSegmentsAlert.bind(this),createSegmentPanel:this.createSegmentPanel.bind(this),addSegment:this._addSegment.bind(this),sortSegments:this._sortSegments.bind(this),deleteFeature:this._deleteFeature.bind(this),addFeature:this._addFeature.bind(this)}}createHAForm(e,t,n=!1,r=`none`){return C` <ha-form
      class="editor-form${n?`-large`:``}"
      .hass=${this.hass}
      .data=${e}
      .schema=${t}
      .computeLabel=${e=>this._computeLabel(e,r)}
      @value-changed=${this._valueChanged}
    ></ha-form>`}createButton(e,t,n,r,i,a){return C` <ha-button
      size="${r??`small`}"
      variant=${i===void 0?T:`${i}`}
      appearance=${a===void 0?T:`${a}`}
      @click=${t}
    >
      ${n===void 0?T:C`<ha-icon
              icon="${n}"
              slot="start"
              style="color: inherit"
            ></ha-icon>`}
      ${e}
    </ha-button>`}createConvertSegmentsAlert(e,t,n){return C` <ha-alert
      alert-type="info"
      .title=${Z(this._lang,t?`segments_alert.title_severity`:`segments_alert.title_gradient`)}
    >
      <div>
        ${Z(this._lang,`segments_alert.description.`+n)}
      </div>

      <div class="actions">
        ${n===`from`?this.createButton(Z(this._lang,`segments_alert.convert_to_pos`),()=>this._convertSegments(e)):n===`pos`?this.createButton(Z(this._lang,`segments_alert.convert_to_from`),()=>this._convertSegments(e)):T}
      </div>
    </ha-alert>`}createSegmentPanel(e,t,n,r){return C` <ha-expansion-panel
      class="segment-expansion-panel"
      outlined
      .header=${t===`from`?`From: ${n.from}`:`Position: ${n.pos}`}
    >
      <ha-icon
        slot="leading-icon"
        icon="mdi:square"
        style=${k({"--icon-primary-color":n.color})}
      ></ha-icon>

      <div class="content">
        <ha-input
          class="segment-textfield"
          name="${e===`main`?``:`inner.`}segments.${r}.${t}"
          label="${t===`from`?`From`:`Pos`}"
          type="number"
          .value="${t===`from`?n.from:n.pos}"
          step="0.01"
          @keyup="${this._valueChanged}"
          @change="${this._valueChanged}"
        ></ha-input>

        <ha-input
          class="segment-textfield"
          name="${e===`main`?``:`inner.`}segments.${r}.color"
          label="Color"
          type="text"
          .value="${n.color}"
          @keyup="${this._valueChanged}"
          @change="${this._valueChanged}"
        ></ha-input>
      </div>

      <div class="button-bottom">
        ${this.createButton(Z(this._lang,`delete_segment`),()=>this._deleteSegment(e,r),`mdi:trash-can`,`small`,`danger`,`plain`)}
      </div>
    </ha-expansion-panel>`}removeFeature(e,t){return e.filter(e=>e.type!==t)}willUpdate(e){e.has(`hass`)&&(this._lang=this.hass?.locale.language)}render(){if(!this.hass||!this._config)return T;let e={enable_inner:this._config.inner!==void 0,primary_value_text_tap_action:this._config?.value_texts?.primary?.tap_action,primary_value_text_hold_action:this._config?.value_texts?.primary?.hold_action,primary_value_text_double_tap_action:this._config?.value_texts?.primary?.double_tap_action,secondary_value_text_tap_action:this._config?.value_texts?.secondary?.tap_action,secondary_value_text_hold_action:this._config?.value_texts?.secondary?.hold_action,secondary_value_text_double_tap_action:this._config?.value_texts?.secondary?.double_tap_action,icon_left_tap_action:this._config?.icons?.left?.tap_action,icon_left_hold_action:this._config?.icons?.left?.hold_action,icon_left_double_tap_action:this._config?.icons?.left?.double_tap_action,icon_right_tap_action:this._config?.icons?.right?.tap_action,icon_right_hold_action:this._config?.icons?.right?.hold_action,icon_right_double_tap_action:this._config?.icons?.right?.double_tap_action,separated_overview:y8(this._config,J.OVERVIEW)?Y(this._config,J.OVERVIEW)?.separate??!1:void 0,page_icon:Y(this._config,J.CUSTOM)?.page_icon,page_icon_color:Y(this._config,J.CUSTOM)?.page_icon_color,hvac_style:y8(this._config,J.CLIMATE_HVAC_MODES)?Y(this._config,J.CLIMATE_HVAC_MODES)?.style??`icons`:void 0,customise_hvac_modes:Y(this._config,J.CLIMATE_HVAC_MODES)?.hvac_modes!==void 0,hvac_modes:Y(this._config,J.CLIMATE_HVAC_MODES)?.hvac_modes,fan_style:y8(this._config,J.CLIMATE_FAN_MODES)?Y(this._config,J.CLIMATE_FAN_MODES)?.style??`icons`:void 0,customise_fan_modes:Y(this._config,J.CLIMATE_FAN_MODES)?.fan_modes!==void 0,fan_modes:Y(this._config,J.CLIMATE_FAN_MODES)?.fan_modes,swing_style:y8(this._config,J.CLIMATE_SWING_MODES)?Y(this._config,J.CLIMATE_SWING_MODES)?.style??`icons`:void 0,customise_swing_modes:Y(this._config,J.CLIMATE_SWING_MODES)?.swing_modes!==void 0,swing_modes:Y(this._config,J.CLIMATE_SWING_MODES)?.swing_modes,preset_style:y8(this._config,J.CLIMATE_PRESET_MODES)?Y(this._config,J.CLIMATE_PRESET_MODES)?.style??`icons`:void 0,customise_preset_modes:Y(this._config,J.CLIMATE_PRESET_MODES)?.preset_modes!==void 0,preset_modes:Y(this._config,J.CLIMATE_PRESET_MODES)?.preset_modes,gradient_resolution_mode:X.isNumeric(this._config.gradient_resolution)?`numerical`:`auto`,...this._config};return e.enable_inner&&(e=I(e,`inner.gradient_resolution_mode`,X.isNumeric(this._config.inner?.gradient_resolution)?`numerical`:`auto`,!0).result),C` <ha-tab-group @wa-tab-show=${this._handleTabChanged}>
        ${Sw.map(e=>C`
            <ha-tab-group-tab
              slot="nav"
              .active=${this._currTab===e}
              panel=${e}
            >
              ${Z(this._lang,e)}
            </ha-tab-group-tab>
          `)}
      </ha-tab-group>
      ${this._currTab===`general`?iw(this._editorContext,e):T}
      ${this._currTab===`main_gauge`?uw(this._editorContext,e):T}
      ${this._currTab===`inner_gauge`?hw(this._editorContext,e):T}
      ${this._currTab===`advanced`?yw(this._editorContext,e):T}
      <ha-form-constant
        .label=${`${Z(this._lang,`thanks_for_using_gcp`)} (v${xo})`}
        .schema=${{value:void 0}}
        style="text-align: center; margin-bottom: 16px;"
      >
      </ha-form-constant>`}_valueChanged(e){if(e.type===`change`){let t=e.target,n=t?.getAttribute(`name`),r;if(!n||!e.target)return;if(!(n.startsWith(`segments.`)||n.startsWith(`inner.segments.`))){Tn(this,`config-changed`,{config:this._config});return}r=n.endsWith(`.color`)?t.value:n.endsWith(`.from`)||n.endsWith(`.pos`)?Number.parseFloat(t.value):void 0;let i=I(this._config,n,r,!1,!0).result;Tn(this,`config-changed`,{config:i})}else if(e.type===`value-changed`){let t=e.detail.value;t=F(t,`use_new_from_segments_style`).result,t.needle===!0&&(t=F(t,`marker`).result),t=t.gradient||t.gradient_background?I(t,`gradient_resolution`,R.gradient.resolution).result:F(t,`gradient_resolution`).result,t=t.enable_inner?I(t,`inner`,{mode:R.inner.mode},!0).result:F(t,`inner`).result,t=F(t,`enable_inner`).result,t=t.inner?.gradient||t.inner?.gradient_background?I(t,`inner.gradient_resolution`,R.gradient.resolution).result:F(t,`inner.gradient_resolution`).result,t.inner?.min_indicator?.type!==this._config?.inner?.min_indicator?.type&&(t=F(t,`inner.min_indicator.value`).result),t.inner?.min_indicator?.type===void 0&&(t=F(t,`inner.min_indicator`).result),t.inner?.max_indicator?.type!==this._config?.inner?.max_indicator?.type&&(t=F(t,`inner.max_indicator.value`).result),t.inner?.max_indicator?.type===void 0&&(t=F(t,`inner.max_indicator`).result),t.inner?.setpoint?.type!==this._config?.inner?.setpoint?.type&&(t=F(t,`inner.setpoint.value`).result),(t.inner?.setpoint?.type===void 0||JSON.stringify(t.inner?.setpoint)===`{}`)&&(t=F(t,`inner.setpoint`).result),t.titles?.primary===``&&(t=F(t,`titles.primary`).result),t.titles?.secondary===``&&(t=F(t,`titles.secondary`).result),t.titles?.primary_color===``&&(t=F(t,`titles.primary_color`).result),t.titles?.secondary_color===``&&(t=F(t,`titles.secondary_color`).result),t.titles?.primary_font_size===``&&(t=F(t,`titles.primary_font_size`).result),t.titles?.secondary_font_size===``&&(t=F(t,`titles.secondary_font_size`).result),JSON.stringify(t.titles)===`{}`&&(t=F(t,`titles`).result),t.value_texts?.primary_color===``&&(t=F(t,`value_texts.primary_color`).result),t.value_texts?.primary_unit_before_value===!1&&(t=F(t,`value_texts.primary_unit_before_value`).result),t.value_texts?.secondary_color===``&&(t=F(t,`value_texts.secondary_color`).result),t.value_texts?.secondary_unit_before_value===!1&&(t=F(t,`value_texts.secondary_unit_before_value`).result),JSON.stringify(t.value_texts)===`{}`&&(t=F(t,`value_texts`).result),t.min_indicator?.type!==this._config?.min_indicator?.type&&(t=F(t,`min_indicator.value`).result),t.min_indicator?.type===void 0&&(t=F(t,`min_indicator`).result),t.max_indicator?.type!==this._config?.max_indicator?.type&&(t=F(t,`max_indicator.value`).result),t.max_indicator?.type===void 0&&(t=F(t,`max_indicator`).result),t.setpoint?.type!==this._config?.setpoint?.type&&(t=F(t,`setpoint.value`).result),(t.setpoint?.type===void 0||JSON.stringify(t.setpoint)===`{}`)&&(t=F(t,`setpoint`).result),t.icons?.left?.type===void 0&&(t=F(t,`icons.left`).result),t.icons?.left?.type!==this._config?.icons?.left?.type&&(t=F(t,`icons.left.value`).result),t.icons?.left?.type!==`battery`&&(t=F(t,`icons.left.state`).result,t=F(t,`icons.left.threshold`).result),[`battery`,`hvac-mode`].includes(t.icons?.left?.type)||(t=F(t,`icons.left.hide_label`).result,t=F(t,`icons.left.label_color`).result),t.icons?.left?.hide_label===!0&&(t=F(t,`icons.left.label_color`).result),t.icons?.right?.type===void 0&&(t=F(t,`icons.right`).result),t.icons?.right?.type!==this._config?.icons?.right?.type&&(t=F(t,`icons.right.value`).result),t.icons?.right?.type!==`battery`&&(t=F(t,`icons.right.state`).result,t=F(t,`icons.right.threshold`).result),[`battery`,`hvac-mode`].includes(t.icons?.right?.type)||(t=F(t,`icons.right.hide_label`).result,t=F(t,`icons.right.label_color`).result),t.icons?.right?.hide_label===!0&&(t=F(t,`icons.right.label_color`).result),t.primary_value_text_tap_action!==void 0&&(t=L(t,`primary_value_text_tap_action`,`value_texts.primary.tap_action`,!0)),t.primary_value_text_hold_action!==void 0&&(t=L(t,`primary_value_text_hold_action`,`value_texts.primary.hold_action`,!0)),t.primary_value_text_double_tap_action!==void 0&&(t=L(t,`primary_value_text_double_tap_action`,`value_texts.primary.double_tap_action`,!0)),t.secondary_value_text_tap_action!==void 0&&(t=L(t,`secondary_value_text_tap_action`,`value_texts.secondary.tap_action`,!0)),t.secondary_value_text_hold_action!==void 0&&(t=L(t,`secondary_value_text_hold_action`,`value_texts.secondary.hold_action`,!0)),t.secondary_value_text_double_tap_action!==void 0&&(t=L(t,`secondary_value_text_double_tap_action`,`value_texts.secondary.double_tap_action`,!0)),t.icon_left_tap_action!==void 0&&(t=L(t,`icon_left_tap_action`,`icons.left.tap_action`,!0)),t.icon_left_hold_action!==void 0&&(t=L(t,`icon_left_hold_action`,`icons.left.hold_action`,!0)),t.icon_left_double_tap_action!==void 0&&(t=L(t,`icon_left_double_tap_action`,`icons.left.double_tap_action`,!0)),t.icon_right_tap_action!==void 0&&(t=L(t,`icon_right_tap_action`,`icons.right.tap_action`,!0)),t.icon_right_hold_action!==void 0&&(t=L(t,`icon_right_hold_action`,`icons.right.hold_action`,!0)),t.icon_right_double_tap_action!==void 0&&(t=L(t,`icon_right_double_tap_action`,`icons.right.double_tap_action`,!0)),JSON.stringify(t.features)===`[]`&&(t=F(t,`features`).result),Y(t,J.OVERVIEW)&&(t.separated_overview!==void 0&&(t=S8(t,J.OVERVIEW,`separate`,t.separated_overview)),t=F(t,`separated_overview`).result);let n=Y(t,J.CUSTOM);if(n)for(let e of[`page_icon`,`page_icon_color`])t[e]?t=S8(t,J.CUSTOM,e,t[e]):n[e]!==void 0&&(t=C8(t,J.CUSTOM,e));t=F(t,`page_icon`).result,t=F(t,`page_icon_color`).result;let r=Y(t,J.CLIMATE_HVAC_MODES);if(r){if(t.hvac_style!==void 0&&(t=S8(t,J.CLIMATE_HVAC_MODES,`style`,t.hvac_style),t=F(t,`hvac_style`).result),t.customise_hvac_modes!==!0)t=C8(t,J.CLIMATE_HVAC_MODES,`hvac_modes`),t=F(t,`customise_hvac_modes`).result,t=F(t,`hvac_modes`).result;else if(t.customise_hvac_modes===!0&&!r.hvac_modes){let e=((t.feature_entity?this.hass.states[t.feature_entity]:t.entity?this.hass.states[t.entity]:void 0)?.attributes.hvac_modes||[]).concat().sort(wi);t=S8(t,J.CLIMATE_HVAC_MODES,`hvac_modes`,e)}else t.hvac_modes!==void 0&&(t=S8(t,J.CLIMATE_HVAC_MODES,`hvac_modes`,t.hvac_modes))}t=F(t,`customise_hvac_modes`).result,t=F(t,`hvac_modes`).result;let i=Y(t,J.CLIMATE_FAN_MODES);if(i){if(t.fan_style!==void 0&&(t=S8(t,J.CLIMATE_FAN_MODES,`style`,t.fan_style),t=F(t,`fan_style`).result),t.customise_fan_modes!==!0)t=C8(t,J.CLIMATE_FAN_MODES,`fan_modes`),t=F(t,`customise_fan_modes`).result,t=F(t,`fan_modes`).result;else if(t.customise_fan_modes===!0&&!i.fan_modes){let e=((t.feature_entity?this.hass.states[t.feature_entity]:t.entity?this.hass.states[t.entity]:void 0)?.attributes.fan_modes||[]).concat();t=S8(t,J.CLIMATE_FAN_MODES,`fan_modes`,e)}else t.fan_modes!==void 0&&(t=S8(t,J.CLIMATE_FAN_MODES,`fan_modes`,t.fan_modes))}t=F(t,`customise_fan_modes`).result,t=F(t,`fan_modes`).result;let a=Y(t,J.CLIMATE_SWING_MODES);if(a){if(t.swing_style!==void 0&&(t=S8(t,J.CLIMATE_SWING_MODES,`style`,t.swing_style),t=F(t,`swing_style`).result),t.customise_swing_modes!==!0)t=C8(t,J.CLIMATE_SWING_MODES,`swing_modes`),t=F(t,`customise_swing_modes`).result,t=F(t,`swing_modes`).result;else if(t.customise_swing_modes===!0&&!a.swing_modes){let e=((t.feature_entity?this.hass.states[t.feature_entity]:t.entity?this.hass.states[t.entity]:void 0)?.attributes.swing_modes||[]).concat();t=S8(t,J.CLIMATE_SWING_MODES,`swing_modes`,e)}else t.swing_modes!==void 0&&(t=S8(t,J.CLIMATE_SWING_MODES,`swing_modes`,t.swing_modes))}t=F(t,`customise_swing_modes`).result,t=F(t,`swing_modes`).result;let o=Y(t,J.CLIMATE_PRESET_MODES);if(o){if(t.preset_style!==void 0&&(t=S8(t,J.CLIMATE_PRESET_MODES,`style`,t.preset_style),t=F(t,`preset_style`).result),t.customise_preset_modes!==!0)t=C8(t,J.CLIMATE_PRESET_MODES,`preset_modes`),t=F(t,`customise_preset_modes`).result,t=F(t,`preset_modes`).result;else if(t.customise_preset_modes===!0&&!o.preset_modes){let e=((t.feature_entity?this.hass.states[t.feature_entity]:t.entity?this.hass.states[t.entity]:void 0)?.attributes.preset_modes||[]).concat();t=S8(t,J.CLIMATE_PRESET_MODES,`preset_modes`,e)}else t.preset_modes!==void 0&&(t=S8(t,J.CLIMATE_PRESET_MODES,`preset_modes`,t.preset_modes))}t=F(t,`customise_preset_modes`).result,t=F(t,`preset_modes`).result;let s=t.gradient_resolution_mode,c=X.isNumeric(t.gradient_resolution);s===`auto`&&c?t=I(t,`gradient_resolution`,R.gradient.resolution,!0,!0).result:s===`numerical`&&!c&&(t=I(t,`gradient_resolution`,R.gradient.numericalResolution,!0,!0).result),t=F(t,`gradient_resolution_mode`).result;let l=t.inner?.gradient_resolution_mode,u=X.isNumeric(t.inner?.gradient_resolution);l===`auto`&&u?t=I(t,`inner.gradient_resolution`,R.gradient.resolution,!0,!0).result:l===`numerical`&&!u&&(t=I(t,`inner.gradient_resolution`,R.gradient.numericalResolution,!0,!0).result),t=F(t,`inner.gradient_resolution_mode`).result,Tn(this,`config-changed`,{config:t})}}_handleTabChanged(e){let t=e.detail.name;t!==this._currTab&&(this._currTab=t)}_convertSegments(e){let t=this._config,n=e===`main`?``:`inner.`,r=e===`main`?t.segments:t.inner.segments,i=i2(u3).safeParse(r);if(i.success){let e=i.data.map(({from:e,color:t})=>({pos:e,color:t}));t=I(t,n+`segments`,e,!1,!0).result,Tn(this,`config-changed`,{config:t})}else{let e=i2(d3).safeParse(r);if(e.success){let r=e.data.map(({pos:e,color:t})=>({from:e,color:t}));t=I(t,n+`segments`,r,!1,!0).result,Tn(this,`config-changed`,{config:t})}}}_addSegment(e){let t=JSON.parse(JSON.stringify(this._config)),n=e===`main`?t.segments:t.inner.segments;if(n){let e=`#000000`.replaceAll(`0`,function(){return Math.trunc(Math.random()*16).toString(16)});if(i2(u3).safeParse(n).success){let t=n.length>=1?n.at(-1).from:100;n.push({from:t,color:e})}else if(i2(d3).safeParse(n).success){let t=n.length>=1?n.at(-1).pos:100;n.push({pos:t,color:e})}}else t=I(t,`${e===`main`?``:`inner.`}segments`,[{pos:100,color:`var(--info-color)`}],!0).result;Tn(this,`config-changed`,{config:t})}_deleteSegment(e,t){let n=JSON.parse(JSON.stringify(this._config)),r=e===`main`?n.segments:n.inner.segments;r.length===1?n=F(n,e===`main`?`segments`:`inner.segments`).result:r.splice(t,1),Tn(this,`config-changed`,{config:n})}_sortSegments(e){let t=JSON.parse(JSON.stringify(this._config)),n=e===`main`?t.segments:t.inner.segments;i2(u3).safeParse(n).success?n.sort((e,t)=>e.from-t.from):i2(d3).safeParse(n).success&&n.sort((e,t)=>e.pos-t.pos),Tn(this,`config-changed`,{config:t})}_addFeature(e){let t=e.detail.item.value;if(!t)return;let n=JSON.parse(JSON.stringify(this._config)),r=n.features??[],i=t===J.CUSTOM?{type:t,controls:[]}:{type:t};n=I(n,`features`,[...r,i],!0,!0).result,Tn(this,`config-changed`,{config:n})}_deleteFeature(e){let t=JSON.parse(JSON.stringify(this._config)),n=t.features??[];t.features=this.removeFeature(n,e),Tn(this,`config-changed`,{config:t})}static get styles(){return[y`
        ha-tab-group {
          margin-bottom: 16px;
        }
        ha-tab-group-tab {
          flex: 1;
        }
        ha-tab-group-tab::part(base) {
          width: 100%;
          justify-content: center;
        }
        .editor-form {
          margin-bottom: 8px;
        }
        .editor-form-large {
          margin-bottom: 24px;
        }
        .expansion-panel {
          margin-bottom: 24px;
        }
        .segment-expansion-panel {
          margin-bottom: 12px;
        }
        .segment-textfield {
          width: 100%;
          margin-top: 12px;
        }

        .button-bottom {
          padding-left: 12px;
          padding-right: 12px;
          padding-bottom: 12px;
        }
        .constant {
          font-weight: var(--ha-font-weight-medium);
        }
        ha-form {
          display: block;
          margin-bottom: 24px;
        }
        ha-expansion-panel {
          display: block;
          --expansion-panel-content-padding: 0;
          border-radius: 6px;
          --ha-card-border-radius: 6px;
        }
        ha-expansion-panel .content {
          padding: 12px;
        }
        ha-expansion-panel > *[slot="header"] {
          margin: 0;
          font-size: inherit;
          font-weight: inherit;
        }
        ha-expansion-panel ha-icon {
          color: var(--secondary-text-color);
        }
        ha-alert {
          margin-bottom: 16px;
          display: block;
        }
        ha-alert a {
          color: var(--primary-color);
        }
        ha-alert .actions {
          display: flex;
          width: 100%;
          flex: 1;
          align-items: flex-end;
          flex-direction: row;
          justify-content: flex-end;
          gap: 8px;
          margin-top: 8px;
          border-radius: 8px;
        }
      `]}},$([D({attribute:!1})],Cw.prototype,`hass`,void 0),$([O()],Cw.prototype,`_config`,void 0),$([O()],Cw.prototype,`_currTab`,void 0),Cw=$([rn(`gauge-card-pro-editor`)],Cw)}));E(),hn(),Cn(),oo(),uo(),bo(),as(),gs(),wo(),function(e){let t=window;t.customCards=t.customCards||[],t.customCards.push({type:e.type,name:e.name,description:e.description,preview:!0,documentationURL:`${So.url}/blob/main/README.md`,getEntitySuggestion:e.getEntitySuggestion})}({type:`gauge-card-pro`,name:`Gauge Card Pro`,description:`Build beautiful Gauge cards using gradients and templates`,getEntitySuggestion:function(e,t){return!e.states[t]||!X.isNumeric(e.states[t].state)?null:{config:T3(t)}}});let Tw=class extends en{constructor(){super(),this.log=ns(),this.gaugeLayout=R.ui.layout,this.needleStyle=R.ui.needleStyle,this.hideBackground=!1,this.mainAngle=0,this.mainMinIndicatorAngle=0,this.mainMaxIndicatorAngle=0,this.mainSetpointAngle=0,this.innerAngle=0,this.innerMinIndicatorAngle=0,this.innerMaxIndicatorAngle=0,this.innerSetpointAngle=0,this.mainValue=0,this.mainMin=R.values.min,this.mainMax=R.values.max,this.hasMainNeedle=!1,this.hasInnerGauge=!1,this.hasCardAction=!1,this._templatedKeys=/* @__PURE__ */ new Set,this._nonTemplatedTemplateKeysCache=/* @__PURE__ */ new Map,this._unsubRenderTemplates=/* @__PURE__ */ new Map,this._initializedAnimatedElements=/* @__PURE__ */ new Set,this._pendingAnimationInit=!1,this.getValueBound=(e=>this.getValue(e)),this.getLightDarkModeColorBound=(e=>this.getLightDarkModeColor(e)),ts(xo)}getCardSize(){return 4}static async getConfigElement(){return await Promise.resolve().then(()=>(ww(),xw)),document.createElement(`gauge-card-pro-editor`)}static async getStubConfig(e){return T3(Object.keys(e.states).find(e=>[`counter`,`input_number`,`number`,`sensor`].includes(e.split(`.`)[0])))}setConfig(e){e.log_debug===!0?this.log.setLogLevel(3):this.log.setLogLevel(Co.DEFAULT_LOG_LEVEL),e=is(e),e=E3(e),T8(this,e),this._templatedKeys=/* @__PURE__ */ new Set,this._nonTemplatedTemplateKeysCache=/* @__PURE__ */ new Map,_s.forEach(t=>{let n=os(this._config,t),r=os(e,t);(r!==n||this._config?.entity!=e.entity||this._config?.entity2!=e.entity2)&&this._tryDisconnectKey(t),r!==void 0&&(co(String(r))?this._templatedKeys.add(t):this._nonTemplatedTemplateKeysCache.set(t,r))}),this._config=e,this.log.debug(`(setConfig) Config:`,e),this.log.debug(`(setConfig) Detected Templates:`,this._templatedKeys),this.log.debug(`(setConfig) Non-Templated:`,this._nonTemplatedTemplateKeysCache)}connectedCallback(){super.connectedCallback(),this._tryConnect()}disconnectedCallback(){if(super.disconnectedCallback(),this._tryDisconnect(),this._config&&this._templateResults){let e=this._computeCacheKey();vs.set(e,this._templateResults)}}willUpdate(e){if(super.willUpdate(e),!this._config||!this.hass)return;if(!this._templateResults){let e=this._computeCacheKey();this._templateResults=vs.has(e)?vs.get(e):{}}let t=e.has(`_config`),n=e.has(`hass`),r=e.has(`_templateResults`),i=this._pendingAnimationInit;(t||n||r||i)&&(this._pendingAnimationInit=!1,C5(this))}render(){if(!this._config||!this.hass)return T;if(this.log.getLogLevelName()===`debug`){let e=JSON.stringify(this._templateResults);e!==this._lastLoggedTemplateResults&&(this._lastLoggedTemplateResults=e,this.log.debug(`(render) TemplateResults: `,this._templateResults))}return C`
      <ha-card
        style=${k(this.hideBackground?{background:`none`,border:`none`,"box-shadow":`none`}:{})}
      >
        ${this.renderHeader()}
        ${i9(this)}
        ${eS(this)}
        ${i7(`primary`,this.getValueBound,this.getLightDarkModeColorBound)}
        ${i7(`secondary`,this.getValueBound,this.getLightDarkModeColorBound)}
      </ha-card>
    `}renderHeader(){return this.header?C`<h1 class="card-header">${this.header}</h1>`:T}updated(e){super.updated(e),this._config&&this.hass&&this._tryConnect()}_handleCardAction(e){pa(this,this.hass,this._config,e.detail.action)}setFirstFeaturePage(e){e.stopPropagation(),this.scrollableFeaturePages&&(this._activeFeaturePage=this.scrollableFeaturePages[0])}setFeaturePage(e,t){e.stopPropagation(),this.enabledFeaturePages&&(this._activeFeaturePage=t)}nextFeaturePage(e){if(e.stopPropagation(),!this.scrollableFeaturePages)return;let t=this.scrollableFeaturePages.indexOf(this._activeFeaturePage);this._activeFeaturePage=this.scrollableFeaturePages[(t+1)%this.scrollableFeaturePages.length]}_tryConnect(){this._templatedKeys.forEach(e=>{this._tryConnectKey(e)})}async _tryConnectKey(e){if(this._unsubRenderTemplates.get(e)!==void 0||!this.hass||!this._config||!this.isTemplate(e))return;let t=os(this._config,e);try{let n=ia(this.hass.connection,t=>{this._templateResults={...this._templateResults,[e]:t}},{template:String(t),entity_ids:this._config.entity_id,variables:{config:this._config,user:this.hass.user.name,entity:this._config.entity,entity2:this._config.entity2},strict:!0});this._unsubRenderTemplates.set(e,n),await n}catch{let n={result:t??``,listeners:{all:!1,domains:[],entities:[],time:!1}};this._templateResults={...this._templateResults,[e]:n},this._unsubRenderTemplates.delete(e)}}_tryDisconnect(){Array.from(this._unsubRenderTemplates.keys()).forEach(e=>{this._tryDisconnectKey(e)})}async _tryDisconnectKey(e){let t=this._unsubRenderTemplates.get(e);if(t){this._unsubRenderTemplates.delete(e);try{await(await t)()}catch(e){if(e.code!==`not_found`&&e.code!==`template_error`)throw e}}}isTemplate(e){return e===void 0?!1:this._templatedKeys?.size?this._templatedKeys.has(e):co(String(os(this._config,e)))}getValue(e){let t=this._nonTemplatedTemplateKeysCache?.get(e);return t===void 0?t=this.isTemplate(e)?this._templateResults?.[e]?.result:os(this._config,e):t}getLightDarkModeColor(e){let t=this.getValue(e);if(typeof t==`object`&&t&&`light_mode`in t&&`dark_mode`in t)return ho(this.hass)?t.dark_mode:t.light_mode;if(typeof t==`string`)return t}_computeCacheKey(){return(0,fo.default)(this._config)}computeSeverity(e,t,n,r){let i=(e===`main`?this.mainSeverityColorMode:this.innerSeverityColorMode)??R.severity.colorMode,a=(e===`main`?this.mainSeverityCentered:this.innerSeverityCentered)??!1;return S3(this.log,this.getValueBound,i,e,t,n,r,a)}usesGradientBackground(e){if(e===`main`)return(this.hasMainNeedle?this.hasMainGradient:this.hasMainGradientBackground)??!1;switch(this.innerMode){case`static`:case`needle`:return this.hasInnerGradient??!1;case`severity`:return this.hasInnerGradientBackground??!1;default:return!1}}getConicGradientString(e,t,n,r=R.gradient.resolution,i){return x3(this.log,this.getValueBound,e,t,n,r,i,!0)}getFlatArcConicGradientString(e,t,n){return w3(this.log,this.getValueBound,e,t,n)}getValidatedSvgPath(e){let t=this.getValue(e);return t===``||po(t)?t:void 0}static get styles(){return ys}};$([D({attribute:!1})],Tw.prototype,`hass`,void 0),$([O()],Tw.prototype,`_config`,void 0),$([O()],Tw.prototype,`_activeFeaturePage`,void 0),$([O()],Tw.prototype,`_templateResults`,void 0),$([O()],Tw.prototype,`_unsubRenderTemplates`,void 0),Tw=$([rn(`gauge-card-pro`)],Tw);export{Tw as GaugeCardProCard};