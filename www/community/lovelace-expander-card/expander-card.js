var m = 2048, j = 4096, fu = 1 << 25, hu = 1 << 19, i = 1 << 28, a = 1 << 23, o = 1 << 26, s = Symbol("$state"), c = Symbol("component"), l = Symbol("legacy props"), u = Symbol("attributes"), d = Symbol("class"), f = Symbol("style"), p = Symbol("text"), e = !!globalThis.document?.contentType && /* @__PURE__ */ globalThis.document.contentType.includes("xml"), 
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/constants.js
h = {}, g = Symbol("uninitialized"), _ = "http://www.w3.org/2000/svg", v = "http://www.w3.org/1998/Math/MathML";
function y(e) {
	console.warn("https://svelte.dev/e/hydration_mismatch");
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/client/dom/hydration.js
var b = !1;
function x(e) {
	b = e;
}
var S = !1;
function C(e) {
	S = e;
}
var w;
function T(e) {
	if (e === null) throw y(), h;
	return w = e;
}
function E() {
	return T(/* @__PURE__ */ gc(w));
}
function D(e) {
	if (b) {
		if (/* @__PURE__ */ gc(w) !== null) throw y(), h;
		w = e;
	}
}
function ee(e = !0) {
	for (var t = 0, n = w;;) {
		if (ul(n) === 8) {
			var r = _l(n) ?? "";
			if (r === "]") {
				if (t === 0) return n;
				--t;
			} else (r === "[" || r === "[!" || r.startsWith("[?") || r[0] === "[" && !isNaN(Number(r.slice(1)))) && (t += 1);
		}
		var i = /* @__PURE__ */ gc(n);
		e && gl(n), n = i;
	}
}
function te(e) {
	if (!e || ul(e) !== 8) throw y(), h;
	return _l(e) ?? "";
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/shared/utils.js
var O = Array.isArray, ne = Array.prototype.indexOf, re = Array.prototype.includes, ie = Array.from, k = Object.keys, ae = Object.defineProperty, A = Object.getOwnPropertyDescriptor, oe = Object.getOwnPropertyDescriptors, se = Object.prototype, ce = Array.prototype, le = Object.getPrototypeOf, ue = Object.isExtensible, de = Object.prototype.hasOwnProperty, fe = () => {};
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/client/error-handling.js
function pe(e) {
	var t = U;
	if (t === null) return e;
	if (!(t.f & 32768) && !(t.f & 4)) throw e;
	me(e, t);
}
function me(e, t) {
	if (e === h) throw e;
	if (!(t !== null && t.f & 16384)) {
		for (; t !== null;) {
			if (t.f & 128 && !(t.f & 33570816)) {
				if (!(t.f & 32768)) throw e;
				try {
					t.b.error(e);
					return;
				} catch (t) {
					e = t;
				}
			}
			t = t.parent;
		}
		throw e;
	}
}
function he(e) {
	throw Error("https://svelte.dev/e/effect_update_depth_exceeded");
}
function ge(e) {
	throw Error("https://svelte.dev/e/hydration_failed");
}
function t(e) {
	throw Error("https://svelte.dev/e/invalid_bundler_config");
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/client/context.js
var M = null;
function _e(e) {
	M = e;
}
function et(e, t = !1, n) {
	M = {
		p: M,
		i: !1,
		c: null,
		e: null,
		s: e,
		x: null,
		r: U,
		l: null
	};
}
function tt(e) {
	var t = M, n = t.e;
	if (n !== null) {
		t.e = null;
		for (var r of n) fi(r);
	}
	return e !== void 0 && (t.x = e), t.i = !0, M = t.p, nt(e);
}
function nt(e = {}) {
	return ae(e, c, { value: !0 }), e;
}
function rt() {
	return !0;
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/client/dom/task.js
var it = [];
function at() {
	var e = it;
	it = [], function(e) {
		for (var t = 0; t < e.length; t++) e[t]();
	}(e);
}
function ot(e) {
	if (it.length === 0 && !rr) {
		var t = it;
		queueMicrotask(() => {
			t === it && at();
		});
	}
	it.push(e);
}
function st() {
	for (; it.length > 0;) at();
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/client/reactivity/equality.js
function ct(e) {
	return e === this.v;
}
function lt(e) {
	return !function(e, t) {
		return e == e ? e !== t || typeof e == "object" && !!e || typeof e == "function" : t == t;
	}(e, this.v);
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/client/custom-renderer/state.js
var ut = null;
function dt(e) {
	for (; e.merged !== null;) e = e.merged;
	return e;
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/client/reactivity/status.js
var ft = ~(m | j);
function N(e, t) {
	e.f = e.f & ft | t;
}
function pt(e) {
	e.f & 512 || e.edges === null ? N(e, 0) : N(e, j);
}
/*#__NO_SIDE_EFFECTS__*/
function mt(e) {
	var t = 2 | m;
	return U !== null && (U.f |= hu), {
		ctx: M,
		deps: null,
		dv: null,
		edges: null,
		effects: null,
		equals: ct,
		f: t,
		fn: e,
		reactions: null,
		mv: 0,
		rv: 0,
		v: g,
		wv: 0,
		parent: U,
		ac: null
	};
}
/*#__NO_SIDE_EFFECTS__*/
function ht(e) {
	let t = /* @__PURE__ */ mt(e);
	return io(t), t;
}
/*#__NO_SIDE_EFFECTS__*/
function gt(e) {
	let t = /* @__PURE__ */ mt(e);
	return t.equals = lt, t;
}
function _t(e) {
	var t = e.effects;
	if (t !== null) {
		e.effects = null;
		for (var n = 0; n < t.length; n += 1) V(t[n]);
	}
}
function en(e) {
	var t = U, n = e.parent;
	if (!pa && n !== null && e.v !== g && n.f & 24576) return console.warn("https://svelte.dev/e/derived_inert"), pt(e), e.v;
	no(n);
	try {
		return _t(e), ps(e);
	} finally {
		no(t);
	}
}
function tn(e) {
	if (us(e)) {
		var t = z?.records, n = t?.get(e), r = n === void 0 ? null : cs(e);
		if (n !== void 0 && as(n.deps, n.dv, r)) {
			if (ls(r)) return;
			t.delete(e), ec(e, n);
		} else en(e);
	}
}
function nn(e) {
	return e;
}
function rn(e) {
	if (e.effects !== null) for (let t of e.effects) t.teardown && t.fn !== null && oc(t);
}
function an(e, t) {
	return {
		f: 0,
		v: e,
		reactions: null,
		equals: ct,
		rv: 0,
		wv: 0
	};
}
/*#__NO_SIDE_EFFECTS__*/
function P(e, t) {
	let n = an(e, t);
	return io(n), n;
}
/*#__NO_SIDE_EFFECTS__*/
function on(e, t = !1, n = !0) {
	let r = an(e);
	return t || (r.equals = lt), r;
}
function sn(e) {
	if (H !== null) {
		var t = oi && H === oi ? 131072 : H.f;
		(t & 131072 || !eo && t & 4194322) && rt() && (ro === null || !ro.has(e)) && function(e) {
			throw Error("https://svelte.dev/e/state_unsafe_mutation");
		}();
	}
}
function F(e, t, n = !1) {
	return sn(e), cn(e, t, n);
}
function cn(e, t, n = !1) {
	return ln(e, n ? J(t) : t, ar);
}
function ln(e, t, n = null) {
	var r = e.equals(t) && !(e.f & 8388608), i = R?.get(e);
	if (!r || i !== void 0 && (i.e || !e.equals.call(i, t))) {
		var a = mr.ensure();
		(e.f & 67110914) == 2050 && en(e), a.capture(e, t, r, !1, n), rt() && U !== null && !(U.f & 6240) && function(e) {
			_a !== null && (oo ??= []).push(e);
		}(e);
	} else pa && _n(e);
	return t;
}
function un(e) {
	{
		let t = e.v + 1;
		sn(e), ln(e, t, ar);
	}
}
function dn(e) {
	cn(e, e.v + 1);
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/client/reactivity/batch.js
var fn = null, pn = null, I = null, mn = null, L = null;
function hn(e) {
	L = e;
}
function gn(e) {
	var t = L = {
		reverted_values: new Map(L?.reverted_values),
		derived_cache: null,
		parent: L
	};
	for (let [n, r] of e ?? []) t.reverted_values.set(n, r);
	return t;
}
function _n(e, t) {
	for (var n = L; n !== null; n = n.parent) {
		var r = n.reverted_values;
		if (t !== void 0) {
			var i = r.get(e);
			if (i === void 0 || i.v === er(e)) continue;
			r.set(t, {
				v: t.v,
				wv: rs(),
				e: !1,
				assigned: !1
			});
		}
		r.delete(e), n.derived_cache?.clear();
	}
}
var R = null;
function er(e) {
	return (R?.get(e) ?? e).v;
}
var tr = null, z = null, nr = null, rr = !1, ir = null, ar = null, or = 0, sr = 0;
function cr() {
	return ++sr;
}
var lr = 1, ur = null, dr = 0, fr = [], pr = [], mr = class e {
	id = lr++;
	started = !1;
	linked = !0;
	prev = null;
	next = null;
	async_deriveds = null;
	current = /* @__PURE__ */ new Map();
	previous = /* @__PURE__ */ new Map();
	records = null;
	folded = [];
	#e = null;
	#t = null;
	#n = null;
	#r = [];
	#i = null;
	#a = null;
	#o = [];
	#s = null;
	#c = null;
	is_fork = !1;
	merged = null;
	merge_requests = null;
	constructor() {
		pn === null ? fn = pn = this : (pn.next = this, this.prev = pn), pn = this;
	}
	#l() {
		return !1;
	}
	#u(e) {
		if (this.#s?.has(e)) return !0;
		if (this.#c?.has(e)) return !1;
		if (e.f & 268435456) return !0;
		for (var t = this.folded.length - 1; t >= 0; t--) {
			var n = this.folded[t];
			if (n.#s?.has(e)) return !0;
			if (n.#c?.has(e)) return !1;
		}
		return !1;
	}
	is_skipped(e) {
		for (var t = e; t !== null; t = t.parent) if (this.#u(t)) return !0;
		return !1;
	}
	is_blocked_by(e, t = null) {
		return !1;
	}
	is_boundary_ready(e) {
		return !0;
	}
	skip_effect(e) {
		(this.#s ??= /* @__PURE__ */ new Set()).add(e), this.#c?.delete(e);
	}
	unskip_effect(e) {
		(this.#s?.delete(e) || !this.#c?.has(e) && e.f & 268435456) && this.revalidate_branch(e), (this.#c ??= /* @__PURE__ */ new Set()).add(e);
	}
	get has_skipped_branches() {
		return this.#s !== null && this.#s.size > 0;
	}
	unskip_new_effect(e) {
		(this.#c ??= /* @__PURE__ */ new Set()).add(e);
	}
	revalidate_branch(e) {
		for (var t = e.first; t !== null; t = t.next) {
			var n = t.f;
			!(n & 24576) && !this.#u(t) && (!(n & 131168) && t.fn !== null && this.schedule(t, j), this.revalidate_branch(t));
		}
	}
	#d(e) {
		var t = [];
		for (let i of this.#o) if (!(i.f & 24576 || !(i.f & 6144))) {
			for (var n = i, r = !1; n.parent !== null;) if ((n = n.parent).f & 96) {
				if (n.wv === e) {
					r = !0;
					break;
				}
				n.wv = e;
			}
			r || t.push(n);
		}
		return this.#o = [], t;
	}
	#f() {
		for (var e = this; e !== null;) e = e.#p();
	}
	#p() {
		if (I = mn = this, this.#n !== null && this.#r.length > 0) {
			for (let e of this.#r) {
				var t = this.#n.get(e) ?? 0;
				t <= 1 ? this.#n.delete(e) : this.#n.set(e, t - 1);
			}
			this.#r.length = 0;
		}
		if (L?.derived_cache?.clear(), this.started = !0, ur = this.id, this.#a !== null) {
			for (let [e, t] of this.#a) this.#x(e, t);
			this.#a.clear();
		}
		this.activate();
		var n = ir = [], r = [], i = ar = [];
		for (dr + 1; this.#o.length > 0;) {
			or++ > 1e3 && (this.#C(), gr());
			var a = ++dr, o = this.#d(a);
			fr.push(o), pr.push(a);
			try {
				for (let e = 0; e < o.length; e++) {
					var s = o[e];
					s.f & 16384 || this.#m(s, n, r, a);
				}
			} catch (e) {
				let t = this.#l();
				if (t) this.#y(r), this.#y(n), this.#y(this.#o), this.#y(i);
				else {
					for (let e of this.#o) N(e, 0);
					for (let e of i) N(e, 0);
				}
				this.#o = [];
				for (let e of o) li(e, 0);
				throw t || this.discard(), e;
			} finally {
				fr.pop(), pr.pop();
			}
			if (this.#o.length > 0) {
				for (let e of r) this.#o.push(e);
				for (let e of n) this.#o.push(e);
				r.length = 0, n.length = 0;
			}
		}
		if (I = null, i.length > 0) {
			var c = e.ensure();
			for (let e of i) e.f & 6144 && c.schedule(e, j);
		}
		if (ar = ir = null, this.merge_requests !== null && this.merge_requests.size > 0) {
			let e = Array.from(this.merge_requests, dt).filter((e) => e !== this && e.linked && !e.is_fork).sort((e, t) => e.id - t.id);
			if (this.merge_requests.clear(), e.length > 0) {
				this.#y(r), this.#y(n);
				for (var l = this, u = e.length; u--;) {
					var d = e[u];
					d !== l && (d.#_(l), l = d);
				}
				return l;
			}
		}
		let f = this.#h();
		if (f) return this.#y(r), this.#y(n), f.#_(this), f;
		this.#S(!0), this.#b(this.#e);
		var p = _r, m = ei;
		try {
			_r = !0, ii(n, ii(r));
		} finally {
			_r = p, ei = m;
		}
		this.#i?.resolve();
		var h = I;
		if (this.#n?.size || this.#o.length !== 0 && h === null || this.#C(), h !== null && L !== null) for (let [e, t] of L.reverted_values) h.previous.get(e)?.wv !== t.wv && L.reverted_values.delete(e);
		return h;
	}
	#m(e, t, n, r) {
		e.wv = r - 1;
		for (var i = e.first; i !== null;) {
			var a = i.f, o = !!(a & 96);
			if (!(o && i.wv < r || a & 139264 || this.#u(i)) && i.fn !== null) {
				o ? a & 64 && (i.wv = r - 1) : a & 4 ? t.push(i) : a & 1048576 ? n.push(i) : us(i) && oc(i);
				var s = i.first;
				if (s !== null) {
					i = s;
					continue;
				}
			}
			for (; i !== null;) {
				var c = i.next;
				if (c !== null) {
					i = c;
					break;
				}
				i = i.parent;
			}
		}
	}
	#h() {
		for (var e = this.prev; e !== null; e = e.prev) if (!e.is_fork && this.#g(e)) return e;
		return null;
	}
	#g(e) {
		for (let t of this.current.keys()) if (e.current.has(t)) return !0;
		return !1;
	}
	#_(e) {
		if (e.merge_requests !== null) {
			for (let t of e.merge_requests) (this.merge_requests ??= /* @__PURE__ */ new Set()).add(t);
			e.merge_requests.clear();
		}
		for (let [t, n] of e.current) {
			if (!this.previous.has(t)) {
				let n = e.previous.get(t);
				n && this.previous.set(t, n);
			}
			this.current.set(t, n);
		}
		for (let [t, n] of e.records ?? []) t.f & 16 || (this.records?.get(t), (this.records ??= /* @__PURE__ */ new Map()).set(t, n), e.records?.delete(t));
		if (e.#r.length > 0) {
			for (let t of e.#r) this.#r.push(t);
			e.#r.length = 0;
		}
		if (e.#a !== null) {
			for (let [t, n] of e.#a) this.#v(t, n);
			e.#a.clear();
		}
		let t = () => e.discard();
		this.oncommit(t), this.ondiscard(t), e.merged = this, e.#C();
	}
	#v(e, t) {
		(t === 2048 || this.#a?.get(e) !== 2048) && (this.#a ??= /* @__PURE__ */ new Map()).set(e, t);
	}
	#y(e) {
		for (var t = 0; t < e.length; t += 1) {
			var n = e[t], r = n.f & (m | j);
			r !== 0 && (this.#v(n, n.dv === null ? j : r), N(n, 0));
		}
	}
	capture(e, t, n, r = !1, i = null) {
		var s = this.previous.get(e), c = function(e, t) {
			for (var n = e.next; n !== null && (n.is_fork || !n.current.has(t));) n = n.next;
			return n;
		}(this, e);
		s === void 0 && ((s = c?.previous.get(e)) !== void 0 || e.v === g && e.f & 4194306 || (s = {
			v: e.v,
			wv: e.wv,
			e: !!(e.f & a),
			assigned: !!(e.f & o)
		}), s !== void 0 && this.previous.set(e, s)), pa ? _n(e) : s !== void 0 && (L?.reverted_values.set(e, s), L?.derived_cache?.clear());
		var l = {
			v: t,
			wv: n ? e.wv : rs(),
			e: r,
			assigned: !!(e.f & 2),
			async: !!(e.f & 4194304)
		};
		this.current.set(e, l), _r && (ei ??= /* @__PURE__ */ new Set()).add(e), R?.set(e, l), n && ts(), tr?.delete(e), !this.is_fork && c !== null && c.previous.set(e, l), !this.is_fork && !n && c === null && function(e, t) {
			ts(), e.v = t.v, e.wv = t.wv, e.f = t.e ? e.f | a : e.f & ~a, e.f & 2 && (e.f |= o, pt(e));
		}(e, l), n || (sr++, this.mark(e, m, i));
	}
	deactivate() {
		I = mn = z = null;
	}
	flush() {
		var e = gn(this.previous);
		try {
			this.#f();
		} finally {
			or = 0, ar = ir = nr = null, L = e.parent, this.deactivate();
		}
	}
	discard() {
		this.#b(this.#t), this.#C(), this.#i?.resolve();
	}
	commit_writes() {}
	increment(e) {}
	decrement(e) {}
	oncommit(e) {
		(this.#e ??= /* @__PURE__ */ new Map()).set(e, ni?.size ? ni : null);
	}
	ondiscard(e) {
		(this.#t ??= /* @__PURE__ */ new Map()).set(e, ni?.size ? ni : null);
	}
	#b(e) {
		e !== null && e.size !== 0 && (q(() => {
			for (let [n, r] of e) if (r === null) n(this);
			else {
				var t = gn();
				for (let [e, n] of r) t.reverted_values.has(e) && t.reverted_values.set(e, n);
				try {
					n(this);
				} finally {
					L = t.parent;
				}
			}
		}), e.clear());
	}
	settled() {
		return (this.#i ??= function() {
			var e, t;
			return {
				promise: new Promise((n, r) => {
					e = n, t = r;
				}),
				resolve: e,
				reject: t
			};
		}()).promise;
	}
	static ensure() {
		if (I === null) {
			let t = I = new e();
			mn === null && !rr && ot(() => {
				t.started || t.flush();
			});
		}
		return I;
	}
	activate() {
		I = this, z = this, ur !== this.id && (ur = null);
	}
	with_view(e) {
		return z === this ? e() : function(e) {
			var t = z;
			z = null;
			try {
				return e();
			} finally {
				z = t;
			}
		}(() => (this.activate(), e()));
	}
	get_record(e) {
		return this.records?.get(e);
	}
	mark(e, t, n = null) {
		var r = e.reactions;
		if (r !== null) for (var i = rt(), a = r.length, o = 0; o < a; o++) {
			var s = r[o], c = s.f;
			if (i || s !== U) {
				var l = !(c & m);
				if (pi && c & 131072) {
					if (!this.is_fork) {
						l && N(s, t);
						var u = s;
						ai.size === 0 && ot(si), ai.set(u, this);
					}
				} else if (c & 2) {
					l && N(s, t);
					var d = s;
					tr?.delete(d), d.mv !== sr && (d.mv = sr, this.mark(d, j, n));
				} else if (l) {
					var f = s;
					c & 16 && ti !== null && (N(f, t), ti.add(f)), n === null ? this.schedule(f, t) : (N(f, t), n.push(f));
				}
			}
		}
	}
	schedule(e, t) {
		nr = e, mn === this || !this.started && !this.is_fork && e === H || !this.started && !this.is_fork && this.prev === null && this.next === null && z === null ? this.#x(e, t) : (e.f & 2097152 || (t = j), this.#v(e, t));
	}
	#x(e, t) {
		e.f & 2048 || N(e, t), this.#o.push(e);
	}
	#S(e = !1) {
		var t = this.records;
		if (t !== null) {
			this.records = null;
			for (let [n, r] of t) n.f & 16386 || (e && ec(n, r), nc(n));
		}
	}
	#C() {
		if (this.linked) {
			var e = this.prev, t = this.next;
			e === null ? fn = t : e.next = t, t === null ? pn = e : t.prev = e, this.linked = !1, this.#S();
		}
	}
};
function B(e) {
	return hr(e);
}
function hr(e) {
	var t = rr, n = z === I ? null : z;
	rr = !0;
	try {
		var r;
		for (e && (hr(), r = e());;) {
			if (st(), I === null) return r;
			I.flush();
		}
	} finally {
		rr = t, z = n;
	}
}
function gr() {
	try {
		he();
	} catch (e) {
		me(e, nr);
	}
}
var _r = !1, ei = null, ti = null, ni = null;
function ri(e) {
	if ((e.f & 32772) != 4) return !1;
	for (var t = e.b; t !== null; t = t.parent) if (t.is_pending) return t.defer_effect(e), !0;
	return !1;
}
function ii(e, t = null) {
	var n = e.length;
	if (n === 0) return t;
	for (var r = 0; r < n;) {
		var i = e[r++];
		if (!(i.f & 24576) && !I?.is_skipped(i) && !ri(i) && us(i)) {
			ti = /* @__PURE__ */ new Set();
			var a = so;
			if (oc(i), i.edges === null && i.first === null && i.nodes === null && i.teardown === null && i.ac === null && oa(i), ti?.size > 0) {
				var o = L;
				t !== null && gn(t);
				var s = ni;
				ni = new Map(t);
				try {
					for (let e of ti) {
						if (e.f & 24576 || I?.is_skipped(e)) continue;
						let t = [e], n = e.parent;
						for (; n !== null;) ti.has(n) && (ti.delete(n), t.push(n)), n = n.parent;
						for (let e = t.length - 1; e >= 0; e--) {
							let n = t[e];
							n.f & 24576 || I?.is_skipped(n) || oc(n);
						}
					}
				} finally {
					ni = s, ti?.clear(), L = o;
				}
			}
			if (so !== a && I !== null && ei !== null) for (let e of ei) {
				var c = I.current.get(e);
				c !== void 0 && c.wv > a && (t ??= /* @__PURE__ */ new Map()).set(e, c);
			}
		}
		ei?.clear();
	}
	return ti = null, t;
}
var ai = /* @__PURE__ */ new Map(), oi = null;
function si() {
	B(() => {
		let e = ai;
		ai = /* @__PURE__ */ new Map();
		for (let [t, n] of e) {
			let e = ci.get(t);
			t.f & 16384 || !(t.f & 10240) && (t.f & 4096 || N(t, j), us(t) === !1) || un(e);
		}
	});
}
var ci = /* @__PURE__ */ new WeakMap();
function li(e, t) {
	if (!(t !== 0 && e.f & 32 && e.wv < t)) {
		N(e, 0);
		for (var n = e.first; n !== null;) li(n, t), n = n.next;
	}
}
function ui(e, t) {
	var n = U;
	n !== null && n.f & 8192 && (e |= 8192);
	var r = {
		ctx: M,
		deps: null,
		dv: null,
		edges: null,
		nodes: null,
		f: e | m | 512,
		first: null,
		fn: t,
		last: null,
		next: null,
		parent: n,
		b: n && n.b,
		prev: null,
		teardown: null,
		wv: 0,
		ac: null,
		r: ut
	}, i = r;
	if (e & 4) ir === null ? mr.ensure().schedule(r, m) : ir.push(r);
	else if (t !== null) {
		try {
			oc(r);
		} catch (e) {
			throw V(r), e;
		}
		i.edges === null && i.teardown === null && i.nodes === null && i.first === i.last && !(i.f & 524288) && (i = i.first, e & 16 && e & 65536 && i !== null && (i.f |= 65536));
	}
	if (i !== null && (i.parent = n, n !== null && function(e, t) {
		var n = t.last;
		n === null ? t.last = t.first = e : (n.next = e, e.prev = n, t.last = e);
	}(i, n), H !== null && H.f & 2 && !(e & 64))) {
		var a = H;
		(a.effects ??= []).push(i);
	}
	return r;
}
function di(e) {
	{
		let e = "$effect";
		U === null && (H === null && function(e) {
			throw Error("https://svelte.dev/e/effect_orphan");
		}({ rune: e }), function(e) {
			throw Error("https://svelte.dev/e/effect_in_unowned_derived");
		}()), pa && function(e) {
			throw Error("https://svelte.dev/e/effect_in_teardown");
		}({ rune: e });
	}
	var t = U.f;
	if (!H && t & 32 && M !== null && !M.i) {
		var n = M;
		(n.e ??= []).push(e);
	} else return fi(e);
}
function fi(e) {
	return ui(4, e);
}
var pi = !1;
function mi(e) {
	return ui(4, e);
}
function hi(e, t = 0) {
	return ui(t, e);
}
function gi(e, t = [], n = [], r = []) {
	(
	// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/client/reactivity/async.js
	function(e, t, n, r) {
		r(t.map(rt() ? mt : gt));
	})(r, t, n, (t) => {
		ui(0, () => {
			e(...t.map(K));
		});
	});
}
function _i(e, t = 0) {
	return ui(16 | t, e);
}
function ea(e) {
	return ui(32 | hu, e);
}
function ta(e) {
	var t = e.teardown;
	if (t !== null) {
		e.teardown = null;
		let n = pa, r = ma, i = L, a = H;
		ha(!0), to(null);
		try {
			t.call(null);
		} catch (t) {
			me(t, e.parent);
		} finally {
			ha(n, r), hn(i), to(a);
		}
	}
}
function na(e, t = !1, n = null) {
	var r = n === null ? e.first : n.next;
	for (n === null && (e.first = e.last = null); r !== null;) {
		var i = r.next;
		r.f & 64 ? (n !== null && oa(r), ia(r)) : V(r, t), r = i;
	}
}
function ra(e) {
	for (var t = e.first; t !== null;) {
		var n = t.next;
		t.f & 64 ? (oa(t), ia(t)) : t.f & 32 || V(t), t = n;
	}
}
function ia(e) {
	e.parent = e.prev = e.next = null, function(e) {
		for (let t = pr.length - 1; t >= 0; t--) e.wv >= pr[t] && fr[t].push(e);
	}(e);
}
function V(e, t = !0) {
	var n = !1;
	t && e.nodes !== null && e.nodes.end !== null && (aa(e.nodes.start, e.nodes.end), n = !0), e.f |= fu, na(e, t && !n), ac(e);
	var r = e.nodes && e.nodes.t;
	if (r !== null) for (let e of r) e.stop();
	ta(e), e.f ^= fu, e.f |= 16384;
	var i = e.parent;
	i !== null && i.first !== null && oa(e), e.next = e.prev = e.teardown = e.ctx = e.deps = e.dv = e.edges = e.fn = e.nodes = e.ac = e.b = e.r = null;
}
function aa(e, t) {
	for (; e !== null;) {
		var n = e === t ? null : /* @__PURE__ */ gc(e);
		gl(e), e = n;
	}
}
function oa(e) {
	var t = e.parent, n = e.prev, r = e.next;
	n !== null && (n.next = r), r !== null && (r.prev = n), t !== null && (t.first === e && (t.first = r), t.last === e && (t.last = n));
}
function sa(e, t, n = !0) {
	var r = [];
	e.f |= 256, ca(e, r, !0);
	var i = () => {
		n && V(e), t && t();
	}, a = r.length;
	if (a > 0) {
		var o = L, s = () => {
			if (!--a) {
				var e = L;
				try {
					o && (o.derived_cache?.clear(), hn(o)), i();
				} finally {
					o && hn(e);
				}
			}
		};
		for (var c of r) c.out(s);
	} else i();
}
function ca(e, t, n) {
	if (!(e.f & 8192)) {
		e.f ^= 8192;
		var r = e.nodes && e.nodes.t;
		if (r !== null) for (let e of r) (e.is_global || n) && t.push(e);
		for (var i = e.first; i !== null;) {
			var a = i.next;
			if (!(i.f & 268435520)) {
				var o = !!(i.f & 65536) || !!(i.f & 32) && !!(e.f & 16);
				ca(i, t, o ? n : !1);
			}
			i = a;
		}
	}
}
function la(e) {
	if (e.f & 8448) {
		var t = !(e.f & i);
		t && (e.f &= -257), ua(e, !0, t);
	}
}
function ua(e, t, n) {
	e.f &= -8193, e.f & 6144 && mr.ensure().schedule(e, j);
	for (var r = e.first; r !== null;) {
		var i = r.next, a = !!(r.f & 65536) || !!(r.f & 32);
		r.f & 268435776 || ua(r, a ? t : !1, n), r = i;
	}
	var o = e.nodes && e.nodes.t;
	if (n && o !== null) for (let e of o) (e.is_global || t) && e.in();
}
function da(e, t) {
	if (e.nodes) for (var n = e.nodes.start, r = e.nodes.end; n !== null;) {
		var i = n === r ? null : /* @__PURE__ */ gc(n);
		ml(t, n), n = i;
	}
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/client/legacy.js
var fa = null, 
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/client/runtime.js
pa = !1, ma = 0;
function ha(e, t = so) {
	pa = e, ma = t;
}
var ga = {
	v: void 0,
	wv: 0,
	e: !1,
	assigned: !1
}, H = null, _a = null, eo = !1;
function to(e) {
	H = e;
}
var U = null;
function no(e) {
	U = e;
}
var ro = null;
function io(e) {
	H !== null && (H.f & 2097152 || H.f & 2) && (ro ??= /* @__PURE__ */ new Set()).add(e);
}
var W = null, ao = null, oo = null, so = 1, co = [], G = 1, lo = 1;
function uo() {
	return lo - G - (W === null ? 0 : W.length);
}
var fo = 0, po = 0;
function mo(e) {
	po = e;
}
var ho = 0, go = null, _o = 0, es = 0;
function ts() {
	(ho !== 0 || R !== null) && (go?.clear(), es++, _o = cr());
}
function ns() {
	ho = 0, go = null;
}
function rs(e = !1) {
	return e || ts(), ++so;
}
function is(e) {
	return R === null ? (tn(e), e.wv) : e.f & 2 ? nn(e).wv : (R.get(e) ?? e).wv;
}
function as(e, t, n = null) {
	if (e !== null) {
		ho !== 0 && R !== null && (ho += t.length) > 1e5 && (go ??= /* @__PURE__ */ new Map());
		for (var r = 0; r < t.length; r++) {
			var i = is(e[r]);
			if (ls(n)) return !0;
			if (i !== t[r]) return !1;
		}
	}
	return !0;
}
function os(e, t, n = null, r = null) {
	if (e !== null) for (var i = 0; i < e.length; i++) {
		if (ls(n)) return !1;
		var a = e[i];
		if (a.f & 2) {
			var o = a;
			if (R === null ? tn(a) : o = nn(a), ls(n)) return !1;
			if (o.wv > t) {
				if (o === a ? a.f & 67108864 : !("dv" in o)) return !0;
				if (r === null) r = /* @__PURE__ */ new Set();
				else if (r.has(o)) continue;
				if (os(o.deps, t, n, r)) return !0;
				r.add(o);
			}
		} else if (is(a) > t) return !0;
	}
	return !1;
}
function ss(e) {
	return !!(e.f & 4194320) && z?.get_record(e) || e;
}
function cs(e) {
	var t = e.f & 2 ? e.parent : e;
	return ls(t) ? null : t;
}
function ls(e) {
	return e !== null && !!(e.f & 16384);
}
function us(e) {
	var t = e.f;
	if (!(t & 6144)) return !1;
	if ((t & 67110912) == 2048) return !0;
	var n = cs(e);
	if (t & 67108864) {
		if (os(e.deps, e.wv, n)) return !0;
	} else {
		var r = ss(e), i = r.deps, a = r.dv;
		if (a === null) return !0;
		if (ho !== 0 && (t & 514) == 2 && R === null) {
			var o = e, s = _o;
			if (o.mv === s) return !1;
			if (!as(i, a, n)) return !0;
			s === _o && !ls(n) && (o.mv = s);
		} else if (!as(i, a, n)) return !0;
	}
	return ls(n) || t & 512 && N(e, 0), !1;
}
function ds(e, t, n, r = m) {
	var i = e.reactions;
	if (i !== null && !(ro !== null && ro.has(e))) for (var a = 0; a < i.length; a++) {
		var o = i[a];
		if (o.f & 2) {
			var s = o;
			if (s.mv === n) continue;
			s.mv = n, ds(s, t, n, j);
		} else t === o && mr.ensure().schedule(t, r);
	}
}
var fs = null;
function ps(e) {
	var t = W, n = G, r = ao, i = oo, a = H, o = _a, s = ro, c = M, l = eo, u = po, d = e.f, f = e.deps;
	G = lo, oo = ao = W = null, H = d & 96 ? null : e, ro = null, _a = e, _e(e.ctx), eo = !1, po = ++fo;
	var p = fs;
	fs = null;
	try {
		e.f |= 2097152;
		var m = (0, e.fn)();
		if (e.f |= 32768, hs(e, d, m, !1), oo !== null && rt() && !eo && lo > G && !(e.f & 6146)) for (var h = cr(), g = 0; g < oo.length; g++) ds(oo[g], e, h);
		return oo !== null && a !== null && a === o && a !== e && (i === null ? i = oo : i.push(...oo)), m;
	} catch (t) {
		var _ = t;
		try {
			_ = pe(t);
		} finally {
			hs(e, d, _, _ === t);
		}
		return _;
	} finally {
		fs?.signal, W !== null && ms(W, W.length), f !== null && ms(f, uo()), e.f ^= 2097152, lo = G, G = n, W = t, ao = r, oo = i, H = a, _a = o, ro = s, _e(c), eo = l, po = u, fs = p;
	}
}
function ms(e, t) {
	if (G === 1) for (let n = 0; n < t; n++) e[n].rv = 0;
	else for (let n = t - 1; n >= 0; n--) e[n].rv = co.pop();
}
function hs(e, t, n, r) {
	var i = e.deps, a = lo - G, s = e.dv;
	if (!(e.f & 16384)) {
		if (t & 2 && pa) (function(e, t, n, r, i) {
			for (var a = 0, s = uo(), c = 0; c < t; c++) {
				var l = c < s ? e[c] : W[c - s];
				a = Math.max(a, lc(l));
			}
			ga = {
				v: r,
				wv: a,
				e: i,
				assigned: !!(n & o)
			};
		})(i, a, t, n, r);
		else if (t & 2 && R === null && fn !== null && fn.next !== null && _s(e, t), W === null && R === null && s !== null && a === i?.length && e.edges === i && !(t & 4194320)) {
			for (var c = 0; c < a; c++) s[c] = i[c].wv;
			s.length !== a && (s.length = a), t & 2 && gs(e, n, r);
		} else (function(e, t, n, r, i) {
			var a = !(t & 4194304) && (t & 32784) != 32784 ? !1 : z !== null && z === I, o = e.deps, s = o, c = uo();
			(W !== null || c !== o?.length) && (s = c === 0 ? W : o.slice(0, c).concat(W ?? []));
			var l = (!a && R === null ? e.dv : ao) ?? [];
			if (R === null) for (var u = 0; u < n; u++) l[u] = s[u].wv;
			else for (u = 0; u < n; u++) {
				var d = s[u];
				d.f & 2 ? l[u] ??= -1 : l[u] = (R.get(d) ?? d).wv;
			}
			if (R !== null && t & 2) {
				var f = e, p = R.get(f);
				for (a = p !== void 0 && p.wv !== f.wv, u = 0; !a && u < n; u++) d = s[u], a = l[u] !== d.wv || !!(d.f & 6144);
				a || _s(f, t);
			}
			l.length !== n && (l.length = n);
			var m = a || tc(e), h = H !== null && !eo && !!(e.f & 512), g = e.edges;
			if (a && g !== null) {
				if (W !== null) {
					e.edges = g = g.slice();
					for (d of W) re.call(g, d) || (g.push(d), h && (d.reactions ??= []).push(e));
				}
			} else if (!m && g === o) {
				if (g !== null) for (u = c; u < g.length; u++) ic(e, g[u]);
				if (h && W !== null) for (d of W) (d.reactions ??= []).push(e);
				e.edges = s;
			} else {
				var _ = new Set(s);
				if (m) for (var v = fn; v !== null; v = v.next) for (d of v.records?.get(e)?.deps ?? []) _.add(d);
				var y = m ? Array.from(_) : s;
				for (d of g ?? []) _.delete(d) || ic(e, d);
				if (h) for (d of _) (d.reactions ??= []).push(e);
				e.edges = y;
			}
			if (a) {
				var b = z;
				(b.records ??= /* @__PURE__ */ new Map()).set(e, t & 2 ? {
					deps: s,
					dv: l,
					v: r,
					e: i,
					wv: function(e, t, n, r) {
						return e.wv;
					}(e, b, r, i),
					ac: fs
				} : {
					deps: s,
					dv: l,
					ac: fs
				});
			} else e.deps = s, e.dv = l, t & 2 && (gs(e, r, i), z?.records?.delete(e));
		})(e, t, a, n, r);
	}
}
function gs(e, t, n) {
	var r = e.f & ~o;
	(n || r & 8388608 || !e.equals(t)) && (e.v = t, e.wv = rs(!0), r = n ? r | a : r & ~a), e.f = r, pt(e);
}
function _s(e, t) {
	var n = e.dv;
	if (!(n === null || n.length === 0 || t & 67108864)) for (var r, i = fn; i !== null; i = i.next) i !== z && !i.records?.has(e) && (r ??= {
		deps: e.deps,
		dv: n.slice(),
		v: e.v,
		wv: e.wv,
		e: !!(t & a)
	}, (i.records ??= /* @__PURE__ */ new Map()).set(e, r));
}
function ec(e, t) {
	if (e.deps = t.deps, e.dv = e.f & 2 ? t.dv.slice() : t.dv, e.f & 2) {
		var n = e;
		n.v = t.v, n.wv = t.wv, n.f = (t.e ? n.f | a : n.f & ~a) & ~o, pt(n);
	}
	e.ac = t.ac ?? null, t.ac = null;
}
function tc(e) {
	for (var t = fn; t !== null; t = t.next) if (t.records?.has(e)) return !0;
	return !1;
}
function nc(e) {
	var t = e.edges, n = e.deps;
	if (!(t === n || tc(e))) {
		for (var r of t) n !== null && re.call(n, r) || ic(e, r);
		e.edges = n;
	}
}
function rc(e, t) {
	var n = e.reactions ??= [];
	re.call(n, t) || n.push(t);
}
function ic(e, t) {
	let n = t.reactions;
	if (n !== null) {
		var r = ne.call(n, e);
		if (r !== -1) {
			var i = n.length - 1;
			i === 0 ? n = t.reactions = null : (n[r] = n[i], n.pop());
		}
	}
	if (n === null && t.f & 2 && (W === null || !re.call(W, t))) {
		var a = t;
		a.f & 512 && (a.f ^= 512, tr?.delete(a)), a.v !== g && pt(a), function(e) {
			if (e.effects !== null) for (let t of e.effects) (t.teardown || t.f & 0x8000000) && (t.teardown?.(), t.fn !== null && (t.teardown = fe), ac(t), na(t));
		}(a), ac(a);
	}
}
function ac(e) {
	var t = e.edges;
	if (t !== null) for (var n = 0; n < t.length; n++) ic(e, t[n]);
}
function oc(e) {
	var t = e.f;
	if (!(t & 16384)) {
		N(e, 0);
		var n = U;
		U = e;
		try {
			if (t & 16777232 ? ra(e) : na(e), ta(e), e.f & 16384) return;
			var r = ps(e);
			e.teardown = typeof r == "function" ? r : null, t & 96 || (e.wv = so);
		} finally {
			U = n;
		}
	}
}
function K(e) {
	var t = e.f, n = !!(t & 2), r = !1;
	fa?.add(e);
	var i = null, a = !1;
	if (H !== null && !eo && !(U !== null && U.f & 16384) && (ro === null || !ro.has(e))) {
		r = n && !(e.f & 512) && !!(H.f & 512);
		var o = H.deps;
		if (H.f & 2097152) e.rv < G && (G !== 1 && co.push(e.rv), e.rv = lo++, W === null ? (o === null || o[e.rv - G] !== e) && (W = [e]) : W.push(e)), a = !0;
		else {
			i = H;
			var s = H.edges;
			s !== null && re.call(s, e) || (H.edges = s === null ? [e] : [...s, e]), rc(e, H);
		}
	}
	if (pa) {
		var c = cc(e);
		if (c !== void 0) {
			if (c.e) throw c.v;
			return c.v;
		}
	}
	var l;
	if (n) {
		var u = e, d = !(t & 32768) && u.edges === null;
		if (r && (u.f |= 512), !(t & 512) && !d) {
			var f = ho === 0;
			f && (ho = 1, _o = cr());
			try {
				R === null ? tn(u) : l = nn(u);
			} finally {
				f && ns(), r && (rn(u), sc(u));
			}
		} else R === null ? tn(u) : l = nn(u);
		if (l !== void 0 && a) {
			var p = e.rv - G, m = ao ??= Array(p + 1), h = m[p];
			h === void 0 ? m[p] = l.wv : h !== l.wv && (m[p] = -1);
		}
	} else R !== null && (l = R.get(e));
	if (i !== null && function(e, t, n) {
		var r = ss(e), i = r.deps;
		r.dv === null || i !== null && re.call(i, t) || (r.deps = i === null ? [t] : [...i, t], r.dv.push(n));
	}(i, e, l === void 0 ? e.wv : l.wv), l !== void 0 && l !== e) {
		if (l.e) throw l.v;
		return l.v;
	}
	if (e.f & 8388608) throw e.v;
	return e.v;
}
function sc(e) {
	if (e.f |= 512, e.edges !== null) for (let t of e.edges) rc(t, e), t.f & 2 && !(t.f & 512) && (rn(t), sc(t));
}
function cc(e) {
	var t = e.wv > ma ? void 0 : L?.reverted_values.get(e);
	if (!(e.f & 2)) return t;
	var n = (L ?? gn()).derived_cache ??= /* @__PURE__ */ new Map(), r = n.get(e);
	if (r !== void 0) return r;
	var i = t ?? R?.get(e), s = i === void 0 ? !!(e.f & o) : i.assigned, c = i === void 0 && !s ? e.dv : null, l = e.deps ?? [], u = s || c !== null, d = c?.length ?? l.length;
	i ??= {
		v: e.v,
		wv: e.wv,
		e: !!(e.f & a),
		assigned: !!(e.f & o)
	};
	for (var f = 0; u && f < d; f++) {
		var p = lc(l[f]);
		u = c === null ? p <= i.wv : p === c[f];
	}
	return u ? r = i : (en(e), r = ga, i.wv < r.wv && !i.e && !r.e && e.equals.call(i, r.v) && (r.wv = i.wv)), n.set(e, r), r;
}
function lc(e) {
	return (cc(e) ?? R?.get(e) ?? e).wv;
}
function q(e) {
	var t = eo;
	try {
		return eo = !0, e();
	} finally {
		eo = t;
	}
}
function uc(e) {
	return ((pa && e.wv <= ma ? L?.reverted_values.get(e) : void 0) ?? R?.get(e) ?? e).v;
}
function J(e) {
	if (typeof e != "object" || !e || s in e || c in e) return e;
	let t = le(e);
	if (t !== se && t !== ce) return e;
	var n = /* @__PURE__ */ new Map(), r = O(e), i = /* @__PURE__ */ P(0), a = null, o = po, l = (e) => {
		if (po === o) return e();
		var t = H, n = po;
		to(null), mo(o);
		var r = e();
		return to(t), mo(n), r;
	};
	r && n.set("length", /* @__PURE__ */ P(e.length, a));
	var u = (e, t) => l(() => {
		var e = t?.writable ? t.value : g, n = /* @__PURE__ */ P(e, a);
		try {
			n.v = J(e);
		} catch {}
		return n;
	});
	return new Proxy(e, {
		defineProperty(e, t, r) {
			"value" in r && r.configurable !== !1 && r.enumerable !== !1 && r.writable !== !1 || function(e) {
				throw Error("https://svelte.dev/e/state_descriptors_fixed");
			}(), sn(i);
			var o = n.get(t);
			return o === void 0 ? l(() => {
				var e = /* @__PURE__ */ P(r.value, a);
				return n.set(t, e), e;
			}) : cn(o, r.value, !0), !0;
		},
		deleteProperty(e, t) {
			sn(i);
			var r = n.get(t);
			if (r === void 0) {
				var a = A(e, t);
				if (a === void 0) return !0;
				r = u(t, a), n.set(t, r);
			} else if (er(r) === g) return pa && _n(r, i), !0;
			return cn(r, g), dn(i), !0;
		},
		get(r, i, o) {
			if (i === s) return e;
			var c = n.get(i);
			if (c === void 0) {
				var u = i in r, d = u ? A(r, i) : void 0;
				(!u || d?.writable || !d && H !== null) && (c = l(() => /* @__PURE__ */ P(d ? J(r[i]) : g, a)), n.set(i, c));
			}
			if (c !== void 0) {
				var f = K(c);
				return f === g ? Reflect.get(t, i, o) : f;
			}
			return Reflect.get(r, i, o);
		},
		getOwnPropertyDescriptor(e, t) {
			this.has?.(e, t);
			var r = Reflect.getOwnPropertyDescriptor(e, t), i = n.get(t);
			if (i === void 0 && r === void 0 && H !== null && (i = u(t, r), n.set(t, i)), i !== void 0) {
				var a = K(i);
				if (a === g) return;
				if (r && "value" in r) r.value = a;
				else return {
					enumerable: !0,
					configurable: !0,
					value: a,
					writable: !0
				};
			}
			return r;
		},
		has(e, r) {
			if (r === s) return !0;
			var i = n.get(r), o = i === void 0 && Reflect.has(e, r);
			return i !== void 0 || (U !== null || H !== null) && (!o || A(e, r)?.writable) ? (i === void 0 && (i = l(() => /* @__PURE__ */ P(o ? J(e[r]) : g, a)), n.set(r, i)), K(i) !== g || r in t) : o;
		},
		set(e, a, o, s) {
			sn(i);
			var c = n.get(a), d = A(e, a), f = c === void 0 ? d !== void 0 : er(c) !== g;
			if (!f && d === void 0 && a in e && (!(A(t, a) ?? A(se, a))?.writable || !ue(e))) return !0;
			if (r && a === "length") for (var p = o; p < er(c); p += 1) {
				var m = n.get(p + "");
				m === void 0 && p in e && (m = u(p + "", A(e, p)), n.set(p + "", m)), m !== void 0 && cn(m, g);
			}
			if (c === void 0) (!f || d?.writable) && (c = u(a, d), cn(c, J(o)), n.set(a, c));
			else {
				var h = l(() => J(o));
				cn(c, h);
			}
			if (d?.set && d.set.call(s, o), !f) {
				if (r && typeof a == "string") {
					var _ = n.get("length"), v = Number(a);
					Number.isInteger(v) && v >= er(_) && cn(_, v + 1);
				}
				dn(i);
			}
			return !0;
		},
		ownKeys(e) {
			K(i);
			var t = Reflect.ownKeys(e).filter((e) => {
				var t = n.get(e);
				return t === void 0 || uc(t) !== g;
			});
			for (var [r, a] of n) uc(a) !== g && !de.call(e, r) && t.push(r);
			return t;
		},
		setPrototypeOf() {
			(function(e) {
				throw Error("https://svelte.dev/e/state_prototype_fixed");
			})();
		}
	});
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/client/dom/operations.js
var dc, fc = t, pc = t;
function mc() {
	return document.createTextNode("");
}
function hc() {
	return document.createTextNode("");
}
/*@__NO_SIDE_EFFECTS__*/
function Y(e) {
	return fc.call(e);
}
/*@__NO_SIDE_EFFECTS__*/
function gc(e) {
	return pc.call(e);
}
function _c(e, t) {
	if (!b) return /* @__PURE__ */ Y(e);
	var n = /* @__PURE__ */ Y(w);
	if (n === null) n = ml(w, mc());
	else if (t && ul(n) !== 3) {
		var r = mc();
		return hl(n, r), T(r), r;
	}
	return t && ll(n), T(n), n;
}
function el(e, t = !1) {
	if (!b) {
		var n = /* @__PURE__ */ Y(e);
		return n instanceof Comment && _l(n) === "" ? /* @__PURE__ */ gc(n) : n;
	}
	if (t) {
		if (ul(w) !== 3) {
			var r = mc();
			return w && hl(w, r), T(r), r;
		}
		ll(w);
	}
	return w;
}
function tl(e, t = !1) {
	if (!b) return /* @__PURE__ */ Y(e);
	var n = _c(e, t);
	return D(e), n;
}
function nl(e, t = 1, n = !1) {
	let r = b ? w : e;
	for (var i; t--;) i = r, r = /* @__PURE__ */ gc(r);
	if (!b) return r;
	if (n) {
		if (ul(r) !== 3) {
			var a = mc();
			return r === null ? i && function(e, t) {
				e.after(t);
			}(i, a) : hl(r, a), T(a), a;
		}
		ll(r);
	}
	return T(r), r;
}
function rl(e) {
	e.textContent = "";
}
function il() {
	return ni !== null && !!(U.f & 32768);
}
function al(e, t, n) {
	return t == null || t === "http://www.w3.org/1999/xhtml" ? n ? document.createElement(e, { is: n }) : document.createElement(e) : n ? document.createElementNS(t, e, { is: n }) : document.createElementNS(t, e);
}
function ol() {
	return document.createDocumentFragment();
}
function sl(e = "") {
	return document.createComment(e);
}
function cl(e, t, n = "") {
	if (t.startsWith("xlink:")) e.setAttributeNS("http://www.w3.org/1999/xlink", t, n);
	else return e.setAttribute(t, n);
}
function ll(e) {
	if (e.nodeValue.length < 65536) return;
	let t = e.nextSibling;
	for (; t !== null && ul(t) === 3;) t.remove(), e.nodeValue += t.nodeValue, t = e.nextSibling;
}
function ul(e) {
	if (e != null) return e.nodeType;
}
function dl(e) {
	return e.nodeName;
}
function fl(e) {
	return e.lastChild;
}
function pl(e) {
	return e.parentNode;
}
function ml(e, t) {
	return e.appendChild(t);
}
function hl(e, t) {
	e.before(t);
}
function gl(e) {
	e.remove();
}
function _l(e) {
	return e.nodeValue;
}
function eu(e, t) {
	return e.getAttribute(t);
}
function tu(e, t) {
	e.removeAttribute(t);
}
function nu(e, t) {
	e.innerHTML = t;
}
function ru(e, t, n, r) {
	e.style.setProperty(t, n, r);
}
function iu(e, t) {
	e.style.removeProperty(t);
}
function au(e, t, n) {
	e.classList.toggle(t, n);
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/disclose-version.js
(function() {
	if (dc === void 0) {
		dc = window;
		var e = Element.prototype, t = Node.prototype, n = Text.prototype;
		fc = A(t, "firstChild").get, pc = A(t, "nextSibling").get, ue(e) && (e[d] = void 0, e[u] = null, e[f] = void 0, e.__e = void 0), ue(n) && (n[p] = void 0);
	}
})(), typeof window < "u" && ((globalThis.__svelte ??= {}).v ??= /* @__PURE__ */ new Set()).add("5");
// src/editortype.ts
var ou = {
	icon: "",
	"arrow-color": "",
	"icon-rotate-degree": "",
	"header-color": "",
	"button-background": "",
	"min-width-expanded": 0,
	"max-width-expanded": 0,
	"storage-id": "",
	"expander-card-id": "",
	"show-button-users": [],
	"start-expanded-users": [],
	"expander-card-background": "",
	"expander-card-background-expanded": "",
	"expander-card-display": "",
	gap: "",
	padding: "",
	"expanded-gap": "",
	"child-padding": "",
	"child-margin-top": "",
	"overlay-margin": "",
	"title-card-padding": "",
	style: ""
}, su = [
	"expanded",
	"icon",
	"arrow-color",
	"title",
	"style"
], cu = /* @__PURE__ */ function(e) {
	return e.CSS = "css", e.Object = "object", e;
}({}), lu = (e, t) => e.filter((e) => e.name !== t).map((e) => Array.isArray(e.schema) ? {
	...e,
	schema: lu(e.schema, t)
} : e), uu = {
	name: "style",
	label: "CSS text",
	selector: { text: { multiline: !0 } }
}, du = {
	name: "style",
	label: "CSS structured object",
	selector: { object: {} }
}, n = { icon: {} }, pu = { text: {} }, mu = { boolean: {} }, r = (e, t) => ({
	name: e,
	label: t,
	selector: pu
}), gu = (e, t) => ({
	name: e,
	label: t,
	selector: mu
}), _u = (e, t, n) => ({
	name: e,
	label: t,
	selector: ((e) => ({ number: { unit_of_measurement: e } }))(n)
}), ed = [{
	type: "expandable",
	label: "Expander Card Settings",
	icon: "mdi:arrow-down-bold-box-outline",
	schema: [
		{ ...r("title", "Title") },
		{
			name: "icon",
			label: "Icon",
			selector: n
		},
		{
			type: "expandable",
			label: "Expander control",
			icon: "mdi:cog-outline",
			schema: [{
				type: "grid",
				schema: [
					{ ...gu("expanded", "Start expanded") },
					{ ...gu("animation", "Enable animation") },
					{ ..._u("auto-close", "Auto-close delay (0 disables)", "s") },
					{ ...gu("auto-close-reset-on-interaction", "Restart auto-close timer on interaction") },
					{ ...gu("auto-close-pause-on-hover", "Pause auto-close while the mouse is over the card") },
					{ ...gu("close-on-outside-click", "Close on click outside") },
					{ ...gu("outside-click-includes-title", "Click on title-card also closes") },
					{
						name: "haptic",
						label: "Haptic feedback",
						selector: { select: {
							mode: "dropdown",
							options: [
								{
									value: "light",
									label: "Light"
								},
								{
									value: "medium",
									label: "Medium"
								},
								{
									value: "heavy",
									label: "Heavy"
								},
								{
									value: "success",
									label: "Success"
								},
								{
									value: "warning",
									label: "Warning"
								},
								{
									value: "failure",
									label: "Failure"
								},
								{
									value: "selection",
									label: "Selection"
								},
								{
									value: "none",
									label: "None"
								}
							]
						} }
					},
					{ ..._u("min-width-expanded", "Min width expanded", "px") },
					{ ..._u("max-width-expanded", "Max width expanded", "px") },
					{ ...r("storage-id", "Storage ID") },
					{ ...r("expander-card-id", "Expander card ID") }
				]
			}]
		},
		{
			type: "expandable",
			label: "Expander styling",
			icon: "mdi:palette-swatch",
			schema: [{
				type: "grid",
				schema: [
					{ ...r("arrow-color", "Icon color") },
					{ ...r("icon-rotate-degree", "Icon rotate degree") },
					{ ...r("header-color", "Header color") },
					{ ...r("button-background", "Button background color") },
					{ ...r("expander-card-background", "Background") },
					{ ...r("expander-card-background-expanded", "Background when expanded") },
					{ ...r("expander-card-display", "Expander card display") },
					{ ...gu("clear", "Clear border and background") },
					{ ...r("gap", "Gap") },
					{ ...r("padding", "Padding") }
				]
			}]
		},
		{
			type: "expandable",
			label: "Card styling",
			icon: "mdi:palette-swatch-outline",
			schema: [{
				type: "grid",
				schema: [
					{ ...r("expanded-gap", "Card gap") },
					{ ...r("child-padding", "Card padding") },
					{ ...r("child-margin-top", "Card margin top") },
					{ ...gu("clear-children", "Clear card border and background") }
				]
			}]
		},
		{
			type: "expandable",
			label: "Title card",
			icon: "mdi:subtitles-outline",
			schema: [{
				name: "title-card",
				label: "Title card",
				selector: { object: {
					label_field: "type",
					fields: {
						type: {
							label: "Card type",
							required: !0,
							selector: { text: {} }
						},
						expander_card_title_card_marker: {
							required: !1,
							selector: { text: {} }
						}
					}
				} }
			}, {
				type: "grid",
				schema: [
					{ ...gu("title-card-clickable", "Make title card clickable to expand/collapse") },
					{ ...gu("title-card-button-overlay", "Overlay expand button on title card") },
					{ ...r("overlay-margin", "Overlay margin") },
					{ ...r("title-card-padding", "Title card padding") }
				]
			}]
		},
		{
			type: "expandable",
			label: "User settings",
			icon: "mdi:account-multiple-outline",
			schema: [{
				type: "grid",
				schema: [{
					name: "show-button-users",
					label: "Show button users",
					selector: { select: {
						multiple: !0,
						mode: "dropdown",
						custom: !0,
						options: ["[[users]]"]
					} }
				}, {
					name: "start-expanded-users",
					label: "Start expanded users",
					selector: { select: {
						multiple: !0,
						mode: "dropdown",
						custom: !0,
						options: ["[[users]]"]
					} }
				}]
			}]
		},
		{
			type: "expandable",
			label: "Advanced styling",
			icon: "mdi:brush-outline",
			schema: ["[[style]]"]
		},
		{
			type: "expandable",
			label: "Advanced templates",
			icon: "mdi:code-brackets",
			schema: [{
				type: "expandable",
				label: "Variables",
				icon: "mdi:variable",
				schema: [{
					name: "variables",
					label: "Variables",
					selector: { object: {
						label_field: "variable",
						multiple: !0,
						fields: {
							variable: {
								label: "Variable name",
								required: !0,
								selector: { text: {} }
							},
							value_template: {
								label: "Value template",
								required: !0,
								selector: { text: { multiline: !0 } }
							}
						}
					} }
				}]
			}, {
				type: "expandable",
				label: "Templates",
				icon: "mdi:code-brackets",
				schema: [{
					name: "templates",
					label: "Templates",
					selector: { object: {
						label_field: "template",
						multiple: !0,
						fields: {
							template: {
								label: "Config item",
								required: !0,
								selector: { select: {
									mode: "dropdown",
									custom_value: !0,
									sort: !0,
									options: ["[[templates]]"]
								} }
							},
							value_template: {
								label: "Value template",
								required: !0,
								selector: { template: {} }
							}
						}
					} }
				}]
			}]
		}
	]
}], 
// src/title-card/showTitleCardEditForm.ts
td = (e, t) => new Promise((n) => {
	let r = t.cancel, i = t.submit;
	e.dispatchEvent(new CustomEvent("show-dialog", {
		detail: {
			dialogTag: "expander-card-title-card-edit-form",
			dialogImport: () => customElements.whenDefined("expander-card-title-card-edit-form"),
			dialogParams: {
				...t,
				cancel: () => {
					n(null), r && r();
				},
				submit: (e) => {
					n(e), i && i(e);
				}
			}
		},
		bubbles: !0,
		composed: !0
	}));
}), 
// src/ExpanderCardEditor.ts
nd = window, rd = nd.cardHelpers, id = new Promise((e) => {
	rd && e(), nd.loadCardHelpers && nd.loadCardHelpers().then((t) => {
		rd = t, nd.cardHelpers = rd, e();
	});
});
async function ad() {
	let e = document.querySelector("home-assistant")?.hass;
	if (e) return (await e.callWS({ type: "config/auth/list" })).filter((e) => !e.system_generated).map((e) => e.name);
}
var od = async () => {
	let e = await id.then(() => rd.createCardElement({
		type: "vertical-stack",
		cards: []
	})), t = await customElements.whenDefined("hui-vertical-stack-card").then(() => e.constructor.getConfigElement()), n = await ad();
	return class extends t.constructor {
		constructor() {
			if (super(), this.showDialogCallback = (e) => {
				e.detail?.dialogParams?.schema?.find((e) => e.name === "expander_card_title_card_marker") && (e.stopPropagation(), e.detail?.dialogImport && e.detail.dialogImport().then(async () => {
					let t = {
						title: "Title card",
						config: this._config["title-card"] || {},
						submit: e.detail?.dialogParams?.submit,
						cancel: e.detail?.dialogParams?.cancel,
						submitText: e.detail?.dialogParams?.submitText,
						cancelText: e.detail?.dialogParams?.cancelText,
						lovelace: this.lovelace
					};
					await td(this, t);
				}));
			}, this._computeLabelCallback = (e) => e.label ?? e.name ?? "", this._valueChanged = (e) => {
				let t = e.detail.value, n = Object.entries(ou);
				for (let [e, r] of n) typeof r == "object" && Array.isArray(r) && Array.isArray(t[e]) ? JSON.stringify(t[e]) === JSON.stringify(r) && delete t[e] : t[e] === r && delete t[e];
				this._config = t, this.dispatchEvent(new CustomEvent("config-changed", { detail: { config: this._config } }));
			}, this._users = n, typeof this._translations == "function") {
				let e = this._translations;
				this._translations = (...t) => ({
					...e.apply(this, t),
					computeLabel: this._computeLabelCallback
				});
			}
		}
		setConfig(e) {
			this._config = e;
		}
		get _schema() {
			let e = JSON.stringify(ed), t = this._users.map((e) => e.replace(/\\/g, "\\\\").replace(/"/g, "\\\"")).join("\",\""), n = e.replace(/\[\[users\]\]/g, t);
			n = n.replace(/\[\[templates\]\]/g, su.filter((e) => !this._config.templates?.some((t) => t.template === e)).join("\",\""));
			let r = (this._config.style && typeof this._config.style == "object" ? cu.Object : cu.CSS) === cu.CSS ? JSON.stringify(uu) : JSON.stringify(du);
			n = n.replace(/"\[\[style\]\]"/g, r);
			let i = JSON.parse(n);
			return this._config["close-on-outside-click"] ? i : lu(i, "outside-click-includes-title");
		}
		set _schema(e) {}
		connectedCallback() {
			super.connectedCallback(), this.addEventListener("show-dialog", this.showDialogCallback.bind(this), !0);
		}
		disconnectedCallback() {
			super.disconnectedCallback(), this.removeEventListener("show-dialog", this.showDialogCallback.bind(this), !0);
		}
	};
}, sd = (async () => {
	for (; customElements.get("home-assistant") === void 0;) await new Promise((e) => nd.setTimeout(e, 100));
	if (!customElements.get("expander-card-editor")) {
		let e = await od();
		customElements.define("expander-card-editor", e);
	}
});
[.../* @__PURE__ */ "allowfullscreen.async.autofocus.autoplay.checked.controls.default.disabled.formnovalidate.indeterminate.inert.ismap.loop.multiple.muted.nomodule.novalidate.open.playsinline.readonly.required.reversed.seamless.selected.webkitdirectory.defer.disablepictureinpicture.disableremoteplayback".split(".")];
var cd = ["touchstart", "touchmove"];
function ld(e) {
	return cd.includes(e);
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/client/dom/elements/events.js
var ud = Symbol("events"), dd = Symbol("propagation stopped at"), fd = /* @__PURE__ */ new Set(), pd = /* @__PURE__ */ new Set();
function md(e, t, n) {
	(t[ud] ??= {})[e] = n;
}
var hd = /* @__PURE__ */ new Map(), gd = null, _d = !1;
function ef(e) {
	var t = this, n = e.cancelBubble;
	if (!(n && e[dd] === t)) {
		n || delete e[dd];
		var r = t.ownerDocument, i = e.type, a = e.composedPath?.() || [], o = a[0] || e.target;
		gd = e, _d || (_d = !0, setTimeout(() => {
			_d = !1, gd = null;
		}));
		var s = 0, c = gd === e && e[ud];
		if (c) {
			var l = a.indexOf(c);
			if (l !== -1 && (t === document || t === window)) {
				e[ud] = t;
				return;
			}
			var u = a.indexOf(t);
			if (u === -1) return;
			l <= u && (s = l);
		}
		if ((o = a[s] || e.target) !== t) {
			ae(e, "currentTarget", {
				configurable: !0,
				get() {
					return o || r;
				}
			});
			var d = H, f = U;
			to(null), no(null);
			try {
				for (var p, m = []; o !== null && o !== t;) {
					try {
						var h = o[ud]?.[i];
						h == null || o.disabled && e.target !== o || h.call(o, e);
					} catch (e) {
						p ? m.push(e) : p = e;
					}
					if (e.cancelBubble) {
						n || (e[dd] = t);
						break;
					}
					s++, o = s < a.length ? a[s] : null;
				}
				if (p) {
					for (let e of m) queueMicrotask(() => {
						throw e;
					});
					throw p;
				}
			} finally {
				o = null, e[ud] = t, delete e.currentTarget, to(d), no(f);
			}
		}
	}
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/client/dom/reconciler.js
var tf = globalThis?.window?.trustedTypes && /* @__PURE__ */ globalThis.window.trustedTypes.createPolicy("svelte-trusted-html", { createHTML: (e) => e });
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/client/dom/template.js
function nf(e, t) {
	var n = U;
	n.nodes === null && (n.nodes = {
		start: e,
		end: t,
		a: null,
		t: null
	});
}
/*#__NO_SIDE_EFFECTS__*/
function rf(e, t) {
	var n = !!(t & 1), r, i = !e.startsWith("<!>");
	return () => {
		if (b) return nf(w, null), w;
		r === void 0 && (r = function(e) {
			var t, n = al("template");
			return nu(n, (t = e.replaceAll("<!>", "<!---->"), tf?.createHTML(t) ?? t)), n.content;
		}(i ? e : "<!>" + e), n || (r = /* @__PURE__ */ Y(r)));
		var t = function(e, t) {
			return document.importNode(e, t);
		}(r, !0);
		return n ? nf(/* @__PURE__ */ Y(t), fl(t)) : nf(t, t), t;
	};
}
function af() {
	if (b) return nf(w, null), w;
	var e = ol(), t = sl(""), n = hc();
	return ml(e, t), ml(e, n), nf(t, n), e;
}
function X(e, t) {
	if (b) {
		var n = U;
		n.f & 32768 && n.nodes.end !== null || (n.nodes.end = w), E();
	} else e !== null && hl(e, t);
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/client/dom/blocks/boundary.js
var of = 65536 | hu, sf = class {
	parent;
	is_pending = !1;
	transform_error;
	#e;
	#t = b ? w : null;
	#n;
	#r;
	#i;
	#a = null;
	#o = null;
	#s = null;
	#c = null;
	local_pending_count = 0;
	#l = [];
	effect_pending = null;
	effect_pending_subscriber = null;
	constructor(e, t, n, r) {
		this.#e = e, this.#n = t, this.#r = (e) => {
			var t = U;
			t.b = this, t.f |= 128, n(e);
		}, this.parent = U.b, this.transform_error = r ?? this.parent?.transform_error ?? ((e) => e), this.#i = _i(() => {
			if (b) {
				let e = te(this.#t);
				if (E(), e.startsWith("[?")) {
					let t = JSON.parse(e.slice(2));
					this.#d(t);
				} else this.#u();
			} else this.#m();
		}, of), b && (this.#e = w);
	}
	#u() {
		var e = b;
		try {
			this.#a = ea(() => this.#r(this.#e));
		} catch (t) {
			e && x(!0), this.error(t);
		}
	}
	#d(e) {
		let t = this.#n.failed, { reset: n, invoke_onerror: r } = this.#f(e);
		ot(r), t && (this.#s = ea(() => {
			t(this.#e, () => e, () => n);
		}));
	}
	#f(e) {
		var t = !1, n = !1;
		let r = () => {
			this.#p() || (t ? console.warn("https://svelte.dev/e/svelte_boundary_reset_noop") : (t = !0, n && function(e) {
				throw Error("https://svelte.dev/e/svelte_boundary_reset_onerror");
			}(), this.#s !== null && sa(this.#s, () => {
				this.#s = null;
			}), this.#h(() => {
				this.#m();
			})));
		};
		return {
			reset: r,
			invoke_onerror: () => {
				if (!this.#p()) try {
					n = !0, this.#n.onerror?.(e, r), n = !1;
				} catch (e) {
					me(e, this.#i && this.#i.parent);
				}
			}
		};
	}
	#p() {
		return !!(this.#i.f & (16384 | fu));
	}
	#m() {
		try {
			this.local_pending_count = 0, this.#a = ea(() => {
				this.#r(this.#e);
			}), mr.ensure();
		} catch (e) {
			this.error(e);
		}
	}
	defer_effect(e) {
		this.#l.push(e);
	}
	#h(e) {
		var t = U, n = H, r = M;
		no(this.#i), to(this.#i), _e(this.#i.ctx);
		try {
			return mr.ensure().with_view(e);
		} finally {
			no(t), to(n), _e(r);
		}
	}
	is_ready(e) {
		return e.is_boundary_ready(this.#a);
	}
	reveal() {
		this.is_pending = !1, this.#o && sa(this.#o, () => {
			this.#o = null;
		}), this.#c &&= (hl(this.#e, this.#c), null);
	}
	queue_effects(e) {
		for (let t of this.#l) N(t, m), e.push(t);
		this.#l.length = 0;
	}
	update_effect_pending(e) {}
	error(e) {
		throw e;
	}
};
function cf(e, t) {
	return lf(e, t);
}
function lf(e, t) {
	var n = S;
	C(!1);
	try {
		return uf(e, t);
	} finally {
		C(n);
	}
}
function uf(e, { target: t, anchor: n, props: r = {}, events: i, context: a, intro: o = !0, transformError: s, renderer: c }) {
	var l = void 0, u = function(e) {
		mr.ensure();
		let t = ui(64 | hu, e);
		return (e = {}) => new Promise((n) => {
			e.outro ? sa(t, () => {
				V(t), n(void 0);
			}) : (V(t), n(void 0));
		});
	}(() => {
		var o = n ?? ml(t, hc());
		new sf(o, { pending: () => {} }, (t) => {
			et({});
			var n = M;
			if (a && (n.c = a), i && (r.$$events = i), b && nf(t, null), l = e(t, r) || nt(), b && (U.nodes.end = w, w === null || ul(w) !== 8 || _l(w) !== "]")) throw y(), h;
			tt();
		}, s);
		var u = c ? null : function(e) {
			var t = /* @__PURE__ */ new Set(), n = (n) => {
				for (var r = 0; r < n.length; r++) {
					var i = n[r];
					if (!t.has(i)) {
						t.add(i);
						var a = ld(i);
						for (let t of [e, document]) {
							var o = hd.get(t);
							o === void 0 && (o = /* @__PURE__ */ new Map(), hd.set(t, o));
							var s = o.get(i);
							s === void 0 ? (t.addEventListener(i, ef, { passive: a }), o.set(i, 1)) : o.set(i, s + 1);
						}
					}
				}
			};
			return n(ie(fd)), pd.add(n), () => {
				for (var r of t) for (let t of [e, document]) {
					var i = hd.get(t), a = i.get(r);
					--a == 0 ? (t.removeEventListener(r, ef), i.delete(r), i.size === 0 && hd.delete(t)) : i.set(r, a);
				}
				pd.delete(n);
			};
		}(t);
		return () => {
			if (u?.(), o !== n) {
				var e = pl(o);
				e && function(e, t) {
					return e.removeChild(t);
				}(e, o);
			}
		};
	});
	return df.set(l, u), l;
}
var df = /* @__PURE__ */ new WeakMap(), 
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/client/dom/blocks/branches.js
ff = class {
	anchor;
	#e = /* @__PURE__ */ new Map();
	#t = /* @__PURE__ */ new Map();
	#n = /* @__PURE__ */ new Map();
	#r = /* @__PURE__ */ new Set();
	#i = !0;
	#a = null;
	#o = null;
	constructor(e, t = !0) {
		this.anchor = e, this.#i = t, this.#a = ut;
	}
	#s(e, t) {
		if (this.#e.has(t)) {
			if (e && t.is_skipped(e)) N(e, m), this.#c(t);
			else {
				var n = this.#e.get(t), r = this.#t.get(n);
				if (r) la(r), this.#r.delete(n);
				else {
					var a = this.#n.get(n);
					a && (this.#t.set(n, a.effect), this.#n.delete(n), gl(fl(a.fragment)), hl(this.anchor, a.fragment), r = a.effect, r.f &= ~i, la(r));
				}
				this.#c(t);
				for (let [e, t] of this.#t) {
					if (e === n || this.#r.has(e)) continue;
					let a = () => {
						if (Array.from(this.#e.values()).includes(e)) {
							var n = ol();
							da(t, n), t.f |= i, la(t), ml(n, hc()), this.#n.set(e, {
								effect: t,
								fragment: n
							});
						} else V(t);
						this.#r.delete(e), this.#t.delete(e);
					};
					this.#i || !r ? (this.#r.add(e), sa(t, a, !1)) : a();
				}
			}
		}
	}
	#c = (e) => {
		for (let t of this.#e.keys()) t !== e && t.linked || this.#e.delete(t);
		let t = Array.from(this.#e.values());
		for (let [e, n] of this.#n) t.includes(e) || (V(n.effect), this.#n.delete(e));
	};
	ensure(e, t) {
		var n = I, r = il();
		if (t && !this.#t.has(e) && !this.#n.has(e)) {
			if (r) {
				var a = ol(), o = hc();
				ml(a, o);
				var s = ea(() => t(o));
				s.f |= i, n.unskip_new_effect(s), this.#n.set(e, {
					effect: s,
					fragment: a
				});
			} else this.#t.set(e, ea(() => t(this.anchor)));
		}
		if (this.#e.set(n, e), b && (this.anchor = w), r) {
			for (let [t, r] of this.#t) t === e ? n.unskip_effect(r) : n.skip_effect(r);
			for (let [t, r] of this.#n) t === e ? n.unskip_effect(r.effect) : n.skip_effect(r.effect);
			this.#o ??= this.#s.bind(this, U), n.oncommit(this.#o), n.ondiscard(this.#c);
		} else if (this.#s(null, n), n !== null && n.has_skipped_branches) {
			var c = this.#t.get(e);
			c !== void 0 && n.unskip_effect(c);
		}
	}
};
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/index-client.js
function pf(e) {
	M === null && (
	// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/shared/errors.js
	function(e) {
		throw Error("https://svelte.dev/e/lifecycle_outside_component");
	})({ name: "onMount" }), di(() => {
		let t = q(e);
		if (typeof t == "function") return t;
	});
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/client/dom/blocks/if.js
function mf(e, t, n = !1) {
	var r;
	b && (r = w, E());
	var i = new ff(e);
	function a(e, t) {
		if (b) {
			var n = te(r);
			if (e !== parseInt(n.substring(1))) {
				var a = ee();
				T(a), i.anchor = a, x(!1), i.ensure(e, t), x(!0);
				return;
			}
		}
		i.ensure(e, t);
	}
	_i(() => {
		var e = !1;
		t((t, n = 0) => {
			e = !0, a(n, t);
		}), e || a(-1, null);
	}, n ? 65536 : 0);
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/shared/attributes.js
var hf = /[ \t\n\r\f\v\u00a0\ufeff]+/;
function gf(e, t) {
	for (var n = 0; (n = e.indexOf(t, n)) >= 0;) {
		var r = n + t.length;
		if ((n === 0 || hf.test(e[n - 1])) && (r === e.length || hf.test(e[r]))) {
			if (r === e.length) return e.substring(0, n - 1);
			e = e.substring(0, n) + e.substring(r + 1);
		} else n = r;
	}
	return e;
}
function _f(e, t = !1) {
	var n = t ? " !important;" : ";", r = "";
	for (var i of Object.keys(e)) {
		var a = e[i];
		a != null && a !== "" && (r += " " + i + ": " + a + n);
	}
	return r;
}
function ep(e) {
	return e[0] !== "-" || e[1] !== "-" ? e.toLowerCase() : e;
}
function tp(e) {
	var t = /* @__PURE__ */ new Set();
	for (let n of e.pending.values()) for (let r of n) t.add(e.items.get(r).e);
	return t;
}
function np(e, t, n = !0) {
	for (var r = e.pending.size > 0 ? tp(e) : void 0, a = 0; a < t.length; a++) {
		var o = t[a];
		r?.has(o) ? (o.f |= i, da(o, ol()), la(o), o !== e.effect.last && (dp(e, o.prev, o.next), dp(e, e.effect.last, o), dp(e, o, null))) : V(t[a], n);
	}
}
function rp(e, t) {
	if (e.outrogroups !== null) {
		for (let n of e.outrogroups) if (n.pending.has(t) || n.done.has(t)) return !0;
	}
	return !1;
}
var ip = /* @__PURE__ */ new WeakMap(), ap = {};
function op() {
	var e = ip.get(ut ?? ap);
	if (e) return e;
	var t = hc();
	return ip.set(ut ?? ap, t), t;
}
function sp(e, t, n, r, a, o = null) {
	var s = e, c = /* @__PURE__ */ new Map();
	if (t & 4) {
		var l = e;
		s = b ? T(/* @__PURE__ */ Y(l)) : ml(l, hc());
	}
	b && E();
	var u = null, d = /* @__PURE__ */ gt(() => {
		var e = n();
		return O(e) ? e : e == null ? [] : ie(e);
	}), f = /* @__PURE__ */ new Map(), p = 0;
	function m(e) {
		if (!(_.effect.f & 16384)) {
			if (_.pending.delete(e), p === 1) return;
			var n = K(d);
			_.fallback = u, function(e, t, n, r, a) {
				var o = !!(r & 8), s = t.length, c = e.items, l = cp(e.effect.first), u, d = null, f, p = [], m = [], h, g, _, v;
				if (o) for (v = 0; v < s; v += 1) h = t[v], g = a(h, v), (_ = c.get(g).e).f & 268435456 || (_.nodes?.a?.measure(), (f ??= /* @__PURE__ */ new Set()).add(_));
				for (v = 0; v < s; v += 1) {
					if (h = t[v], g = a(h, v), _ = c.get(g).e, e.outrogroups !== null) for (let t of e.outrogroups) t.pending.delete(_), t.done.delete(_);
					if (_.f & 8192 && (la(_), o && (_.nodes?.a?.unfix(), (f ??= /* @__PURE__ */ new Set()).delete(_))), _.f & 268435456) {
						if (_.f ^= i, o && _.nodes?.a?.unfix(), _ === l) up(_, null, n), la(_);
						else {
							var y = d ? d.next : l;
							_ === e.effect.last && (e.effect.last = _.prev), _.prev && (_.prev.next = _.next), _.next && (_.next.prev = _.prev), dp(e, d, _), dp(e, _, y), up(_, y, n), la(_), d = _, p = [], m = [], l = cp(d.next);
							continue;
						}
					}
					if (_ !== l) {
						if (u !== void 0 && u.has(_)) {
							if (p.length < m.length) {
								var b = m[0], x;
								d = b.prev;
								var S = p[0], C = p[p.length - 1];
								for (x = 0; x < p.length; x += 1) up(p[x], b, n);
								for (x = 0; x < m.length; x += 1) u.delete(m[x]);
								dp(e, S.prev, C.next), dp(e, d, S), dp(e, C, b), l = b, d = C, --v, p = [], m = [];
							} else u.delete(_), up(_, l, n), dp(e, _.prev, _.next), dp(e, _, d === null ? e.effect.first : d.next), dp(e, d, _), d = _;
							continue;
						}
						for (p = [], m = []; l !== null && l !== _;) (u ??= /* @__PURE__ */ new Set()).add(l), m.push(l), l = cp(l.next);
						if (l === null) continue;
					}
					_.f & 268435456 || p.push(_), d = _, l = cp(_.next);
				}
				if (e.outrogroups !== null) {
					for (let t of e.outrogroups) t.pending.size === 0 && (np(e, ie(t.done)), e.outrogroups?.delete(t));
					e.outrogroups.size === 0 && (e.outrogroups = null);
				}
				if (l !== null || u !== void 0) {
					var w = [];
					if (u !== void 0) for (_ of u) _.f & 8192 || w.push(_);
					for (; l !== null;) !(l.f & 268443648) && l !== e.fallback && w.push(l), l = cp(l.next);
					var T = w.length;
					if (T > 0) {
						var E = r & 4 && s === 0 ? n : null;
						if (o) {
							for (v = 0; v < T; v += 1) {
								var D = w[v].nodes?.a;
								D?.measure(), D?.capture_size();
							}
							for (v = 0; v < T; v += 1) w[v].nodes?.a?.set_position();
							for (v = 0; v < T; v += 1) w[v].nodes?.a?.set_transform();
						}
						(
						// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/client/dom/blocks/each.js
						function(e, t, n) {
							for (var r = [], i = t.length, a, o = 0; o < i; o++) {
								let n = t[o];
								sa(n, () => {
									if (a) {
										if (a.pending.delete(n), a.done.add(n), a.pending.size === 0) {
											var t = e.outrogroups;
											np(e, ie(a.done)), t.delete(a), t.size === 0 && (e.outrogroups = null);
										}
									} else r.push(n);
								}, !1);
							}
							if (r.length === i) {
								var s = n !== null && e.pending.size === 0;
								if (s) {
									var c = n, l = pl(c);
									rl(l), ml(l, c), e.items.clear();
								}
								np(e, t, !s);
							} else {
								a = {
									pending: new Set(t),
									done: new Set(r)
								};
								for (let e of r) a.pending.delete(e);
								(e.outrogroups ??= /* @__PURE__ */ new Set()).add(a);
							}
						})(e, w, E);
					}
				}
				o && ot(() => {
					if (f !== void 0) for (_ of f) _.nodes?.a?.apply();
				});
			}(_, n, s, t, r), u !== null && (n.length === 0 ? u.f & 268435456 ? (u.f ^= i, up(u, null, s)) : la(u) : sa(u, () => {
				u = null;
			})), g();
		}
	}
	function h(e) {
		_.pending.delete(e), _.effect.f & 16384 || g();
	}
	function g() {
		for (var e, t = _.effect.last; t !== null;) {
			var n = t.prev;
			if (t.f & 32 && t !== u) {
				if (!(t.f & 268435456)) break;
				!(e ??= tp(_)).has(t) && !rp(_, t) && V(t);
			}
			t = n;
		}
	}
	var _ = {
		effect: _i(() => {
			var e = ++p === 1, l = K(d), g = l.length;
			let _ = !1;
			b && te(s) === "[!" != (g === 0) && (s = ee(), T(s), x(!1), _ = !0);
			for (var v = /* @__PURE__ */ new Set(), y = I, S = il() || !1, C = 0; C < g; C += 1) {
				b && ul(w) === 8 && _l(w) === "]" && (s = w, _ = !0, x(!1));
				var E = l[C], D = r(E, C), O = e ? null : c.get(D);
				O ? (O.v && ln(O.v, E), O.i && ln(O.i, C), S && y.unskip_effect(O.e)) : (O = lp(c, e ? s : op(), E, D, C, a, t, n), e || (O.e.f |= i), S && y.unskip_new_effect(O.e), c.set(D, O)), v.add(D);
			}
			if (g === 0 && o && !u && (e ? u = ea(() => o(s)) : (u = ea(() => o(op())), u.f |= i, S && y.unskip_new_effect(u))), S && u !== null && (g === 0 ? y.unskip_effect(u) : y.skip_effect(u)), g > v.size && function(e) {
				throw Error("https://svelte.dev/e/each_key_duplicate");
			}({
				a: "",
				b: "",
				value: ""
			}), b && g > 0 && T(ee()), !e || S) {
				if (f.set(y, v), S) {
					if (c.size !== v.size) for (let [e, t] of c) v.has(e) || y.skip_effect(t.e);
					y.oncommit(m), y.ondiscard(h);
				} else if (m(y), y !== null && y.has_skipped_branches) {
					for (let e of v) {
						var ne = c.get(e);
						ne !== void 0 && y.unskip_effect(ne.e);
					}
					g === 0 && u !== null && y.unskip_effect(u);
				}
			}
			_ && x(!0), K(d);
		}),
		flags: t,
		items: c,
		pending: f,
		outrogroups: null,
		fallback: u
	};
	b && (s = w);
}
function cp(e) {
	for (; e !== null && !(e.f & 32);) e = e.next;
	return e;
}
function lp(e, t, n, r, i, a, o, s) {
	var c = o & 1 ? o & 16 ? an(n) : /* @__PURE__ */ on(n, !1, !1) : null, l = o & 2 ? an(i) : null;
	return {
		v: c,
		i: l,
		e: ea(() => (a(t, c ?? n, l ?? i, s), () => {
			e.delete(r);
		}))
	};
}
function up(e, t, n) {
	if (e.nodes) for (var r = e.nodes.start, i = e.nodes.end, a = t && !(t.f & 268435456) ? t.nodes.start : n; r !== null;) {
		var o = /* @__PURE__ */ gc(r);
		if (hl(a, r), r === i) return;
		r = o;
	}
}
function dp(e, t, n) {
	t === null ? e.effect.first = n : t.next = n, n === null ? e.effect.last = t : n.prev = t;
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/client/dom/blocks/html.js
function fp(e, t, n = !1, r = !1, i = !1, a = !1, o) {
	var s = e, c = "";
	if (n) {
		var l = e;
		b && (s = T(/* @__PURE__ */ Y(l)));
	}
	gi(() => {
		var e = U;
		if (c === (c = t() ?? "")) b && E();
		else if (n && !b) e.nodes = null, nu(l, c), c !== "" && nf(/* @__PURE__ */ Y(l), fl(l));
		else if (e.nodes !== null && (aa(e.nodes.start, e.nodes.end), e.nodes = null), c !== "") {
			if (b) {
				_l(w);
				for (var a = E(), o = a; a !== null && (ul(a) !== 8 || _l(a) !== "");) o = a, a = /* @__PURE__ */ gc(a);
				if (a === null) throw y(), h;
				nf(w, o), s = T(a);
			} else {
				var u = al(r ? "svg" : i ? "math" : "template", r ? _ : i ? v : void 0);
				nu(u, c);
				var d = r || i ? u : u.content;
				if (nf(/* @__PURE__ */ Y(d), fl(d)), r || i) for (; /* @__PURE__ */ Y(d);) hl(s, /* @__PURE__ */ Y(d));
				else hl(s, d);
			}
		}
	});
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/client/dom/css.js
function pp(e, t) {
	mi(() => {
		e = U?.parent?.nodes?.start ?? e;
		var n = e.getRootNode(), r = n.host ? n : n.head ?? n.ownerDocument.head;
		if (!r.querySelector("#" + t.hash)) {
			let e = al("style");
			e.id = t.hash, e.textContent = t.code, ml(r, e);
		}
	});
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/client/dom/elements/class.js
function mp(e, t, n, r, i, a) {
	var o = e[d];
	if (b || o !== n || o === void 0) {
		var s = function(e, t, n) {
			var r = e == null ? "" : "" + e;
			if (t && (r = r ? r + " " + t : t), n) for (var i of Object.keys(n)) n[i] ? r = r ? r + " " + i : i : r.length && (r = gf(r, i));
			return r === "" ? null : r;
		}(n, r, a);
		b && s === eu(e, "class") || (s == null ? tu(e, "class") : t ? e.className = s : cl(e, "class", s)), e[d] = n;
	} else if (a && i !== a) for (var c in a) {
		var l = !!a[c];
		(i == null || l !== !!i[c]) && au(e, c, l);
	}
	return a;
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/client/dom/elements/style.js
function hp(e, t = {}, n, r) {
	for (var i in n) {
		var a = n[i];
		t[i] !== a && (n[i] == null ? iu(e, i) : ru(e, i, a, r));
	}
}
function gp(e, t, n, r) {
	var i = e[f];
	if (b || i !== t) {
		var a = function(e, t) {
			if (t) {
				var n = "", r, i;
				if (Array.isArray(t) ? (r = t[0], i = t[1]) : r = t, e) {
					e = String(e).trim();
					var a = !1, o = 0, s = [];
					r && s.push(...Object.keys(r).map(ep)), i && s.push(...Object.keys(i).map(ep));
					var c = 0, l = "", u = null;
					let t = e.length;
					for (var d = 0; d <= t; d++) {
						var f = e[d];
						if (a) a === f && (a = !1);
						else if (f === "/" && e[d + 1] === "*") {
							var p = e.indexOf("*/", d + 2);
							if (p === -1) break;
							l += e.slice(c, d), d = p + 1, c = d + 1;
						} else f === "\"" || f === "'" ? a = f : f === "(" ? o++ : f === ")" ? o-- : o === 0 && (f === ":" && u === null ? u = ep((l + e.slice(c, d)).trim()) : (f === ";" || d === t) && (u !== null && !s.includes(u) && (l += e.slice(c, d), n += " " + l.trim() + ";"), c = d + 1, l = "", u = null));
					}
				}
				return r && (n += _f(r)), i && (n += _f(i, !0)), (n = n.trim()) === "" ? null : n;
			}
			return e == null ? null : String(e);
		}(t, r);
		b && a === eu(e, "style") || (a == null ? tu(e, "style") : function(e, t) {
			e.style.cssText = t;
		}(e, a)), e[f] = t;
	} else r && (Array.isArray(r) ? (hp(e, n?.[0], r[0]), hp(e, n?.[1], r[1], "important")) : hp(e, n, r));
	return r;
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/client/dom/elements/attributes.js
var _p = Symbol("is custom element"), em = Symbol("is html"), tm = e ? "link" : "LINK";
function nm(e, t, n, r) {
	var i = e[u] ??= {
		[_p]: dl(e).includes("-"),
		[em]: ut == null && e.namespaceURI === "http://www.w3.org/1999/xhtml"
	};
	if (!(b && (i[t] = eu(e, t), t === "src" || t === "srcset" || t === "href" && dl(e) === tm))) {
		var a = i[t];
		a !== (i[t] = n) && (n == null ? tu(e, t) : typeof n != "string" && am(e).has(t) ? e[t] = n : (!b || typeof n != "number" && typeof n != "boolean" || a !== String(n)) && cl(e, t, n));
	}
}
function rm(e, t, n) {
	var r = H, i = U;
	let a = b;
	b && x(!1), to(null), no(null);
	try {
		t !== "style" && (im.has(eu(e, "is") || dl(e)) || !customElements || customElements.get(eu(e, "is") || dl(e).toLowerCase()) ? am(e).has(t) : n && typeof n == "object") ? e[t] = n : nm(e, t, n == null ? n : String(n));
	} finally {
		to(r), no(i), a && x(!0);
	}
}
var im = /* @__PURE__ */ new Map();
function am(e) {
	var t = eu(e, "is"), n = t || dl(e), r = im.get(n);
	if (r) return r;
	r = /* @__PURE__ */ new Set(), customElements && (t || n.includes("-")) && !customElements.get(t || n.toLowerCase()) || im.set(n, r);
	for (var i, a = e, o = Element.prototype; o !== a;) {
		for (var s in i = oe(a)) i[s].set && s !== "innerHTML" && s !== "textContent" && s !== "innerText" && r.add(s);
		a = le(a);
	}
	return r;
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/client/dom/elements/bindings/this.js
function om(e, t) {
	return e === t || e?.[s] === t;
}
function sm(e = nt(), t, n, r) {
	var i = M.r, a = U;
	return mi(() => {
		var o, s;
		return hi(() => {
			o = s, s = r?.() || [], q(() => {
				om(n(...s), e) || (t(e, ...s), o && om(n(...o), e) && t(null, ...o));
			});
		}), () => {
			let r = a;
			for (; r !== i && r.parent !== null && r.parent.f & 33554432;) r = r.parent;
			let o = () => {
				s && om(n(...s), e) && t(null, ...s);
			}, c = r.teardown;
			r.teardown = () => {
				o(), c?.();
			};
		};
	}), e;
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/client/reactivity/store.js
var cm = !1;
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/client/reactivity/props.js
function lm(e, t, n, r) {
	var i = !!(n & 8), a = !!(n & 16), o = r, c = !0, u = void 0, d = () => a ? (u ??= /* @__PURE__ */ mt(r), K(u)) : (c && (c = !1, o = a ? q(r) : r), o);
	let f;
	if (i) {
		var p = s in e || l in e;
		f = A(e, t)?.set ?? (p && t in e ? (n) => e[t] = n : void 0);
	}
	var m, h = !1;
	i ? [m, h] = function(e) {
		var t = cm;
		try {
			return cm = !1, [e(), cm];
		} finally {
			cm = t;
		}
	}(() => e[t]) : m = e[t], m === void 0 && r !== void 0 && (m = d(), f && (function(e) {
		throw Error("https://svelte.dev/e/props_invalid_value");
	}({ key: t }), f(m)));
	var g = () => {
		var n = e[t];
		return n === void 0 ? d() : (c = !0, n);
	};
	if (!(n & 4)) return g;
	if (f) {
		var _ = e.$$legacy;
		return (function(e, t) {
			return arguments.length > 0 ? ((!t || _ || h) && f(t ? g() : e), e) : g();
		});
	}
	var v = (n & 1 ? mt : gt)(g);
	i && K(v);
	var y = U;
	return (function(e, t) {
		if (arguments.length > 0) {
			let n = t ? K(v) : i ? J(e) : e;
			return F(v, n), o !== void 0 && (o = n), e;
		}
		return y.f & 16384 ? v.v : K(v);
	});
}
var um = class {
	#e;
	#t;
	constructor(e) {
		var t = /* @__PURE__ */ new Map(), n = (e, n) => {
			var r = /* @__PURE__ */ on(n, !1, !1);
			return t.set(e, r), r;
		};
		let r = new Proxy({
			...e.props || {},
			$$events: {}
		}, {
			get(e, r) {
				return K(t.get(r) ?? n(r, Reflect.get(e, r)));
			},
			has(e, r) {
				return r === l || (K(t.get(r) ?? n(r, Reflect.get(e, r))), Reflect.has(e, r));
			},
			set(e, r, i) {
				return F(t.get(r) ?? n(r, i), i), Reflect.set(e, r, i);
			}
		}), i = {
			target: e.target,
			anchor: e.anchor,
			props: r,
			context: e.context,
			intro: e.intro ?? !1,
			recover: e.recover,
			transformError: e.transformError
		};
		this.#t = e.hydrate ? function(e, t) {
			t.intro = t.intro ?? !1;
			let n = t.target, r = b, i = w;
			try {
				for (var a = /* @__PURE__ */ Y(n); a && (ul(a) !== 8 || _l(a) !== "[");) a = /* @__PURE__ */ gc(a);
				if (!a) throw h;
				x(!0), T(a);
				let r = lf(e, {
					...t,
					anchor: a
				});
				return x(!1), r;
			} catch (r) {
				if (r instanceof Error && r.message.split("\n").some((e) => e.startsWith("https://svelte.dev/e/"))) throw r;
				return r !== h && console.warn("Failed to hydrate: ", r), t.recover === !1 && ge(), rl(n), x(!1), cf(e, t);
			} finally {
				x(r), T(i);
			}
		}(e.component, i) : cf(e.component, i), e?.props?.$$host && e.sync !== !1 || B(), this.#e = r.$$events;
		for (let e of Object.keys(this.#t)) e !== "$set" && e !== "$destroy" && e !== "$on" && ae(this, e, {
			get() {
				return this.#t[e];
			},
			set(t) {
				this.#t[e] = t;
			},
			enumerable: !0
		});
		this.#t.$set = (e) => {
			Object.assign(r, e);
		}, this.#t.$destroy = () => {
			(function(e, t) {
				let n = df.get(e);
				return n ? (df.delete(e), n(t)) : Promise.resolve();
			})(this.#t);
		};
	}
	$set(e) {
		this.#t.$set(e);
	}
	$on(e, t) {
		this.#e[e] = this.#e[e] || [];
		let n = (...e) => t.call(this, ...e);
		return this.#e[e].push(n), () => {
			this.#e[e] = this.#e[e].filter((e) => e !== n);
		};
	}
	$destroy() {
		this.#t.$destroy();
	}
}, 
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/internal/client/dom/elements/custom-element.js
dm;
typeof HTMLElement == "function" && (dm = class extends HTMLElement {
	$$ctor;
	$$s;
	$$c;
	$$cn = !1;
	$$d = {};
	$$r = !1;
	$$p_d = {};
	$$l = {};
	$$l_u = /* @__PURE__ */ new Map();
	$$me;
	$$shadowRoot = null;
	constructor(e, t, n) {
		super(), this.$$ctor = e, this.$$s = t, n && (this.$$shadowRoot = this.attachShadow(n));
	}
	addEventListener(e, t, n) {
		if (this.$$l[e] = this.$$l[e] || [], this.$$l[e].push(t), this.$$c) {
			let n = this.$$c.$on(e, t);
			this.$$l_u.set(t, n);
		}
		super.addEventListener(e, t, n);
	}
	removeEventListener(e, t, n) {
		if (super.removeEventListener(e, t, n), this.$$c) {
			let e = this.$$l_u.get(t);
			e && (e(), this.$$l_u.delete(t));
		}
	}
	async connectedCallback() {
		if (this.$$cn = !0, !this.$$c) {
			if (await Promise.resolve(), !this.$$cn || this.$$c) return;
			function e(e) {
				return (t) => {
					let n = al("slot");
					e !== "default" && (n.name = e), X(t, n);
				};
			}
			let t = {}, n = function(e) {
				let t = {};
				return e.childNodes.forEach((e) => {
					t[e.slot || "default"] = !0;
				}), t;
			}(this);
			for (let r of this.$$s) r in n && (r === "default" && !this.$$d.children ? (this.$$d.children = e(r), t.default = !0) : t[r] = e(r));
			for (let e of this.attributes) {
				let t = this.$$g_p(e.name);
				t in this.$$d || (this.$$d[t] = fm(t, e.value, this.$$p_d, "toProp"));
			}
			for (let e in this.$$p_d) !(e in this.$$d) && this[e] !== void 0 && (this.$$d[e] = this[e], delete this[e]);
			this.$$c = (
			// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.77.0/node_modules/svelte/src/legacy/legacy-client.js
			function(e) {
				return new um(e);
			})({
				component: this.$$ctor,
				target: this.$$shadowRoot || this,
				props: {
					...this.$$d,
					$$slots: t,
					$$host: this
				}
			}), this.$$me = function(e) {
				mr.ensure();
				let t = ui(64 | hu, e);
				return () => {
					V(t);
				};
			}(() => {
				hi(() => {
					this.$$r = !0;
					for (let e of k(this.$$c)) {
						if (!this.$$p_d[e]?.reflect) continue;
						this.$$d[e] = this.$$c[e];
						let t = fm(e, this.$$d[e], this.$$p_d, "toAttribute");
						t == null ? this.removeAttribute(this.$$p_d[e].attribute || e) : this.setAttribute(this.$$p_d[e].attribute || e, t);
					}
					this.$$r = !1;
				});
			});
			for (let e in this.$$l) for (let t of this.$$l[e]) {
				let n = this.$$c.$on(e, t);
				this.$$l_u.set(t, n);
			}
			this.$$l = {};
		}
	}
	attributeChangedCallback(e, t, n) {
		this.$$r || (e = this.$$g_p(e), this.$$d[e] = fm(e, n, this.$$p_d, "toProp"), this.$$c?.$set({ [e]: this.$$d[e] }));
	}
	disconnectedCallback() {
		this.$$cn = !1, Promise.resolve().then(() => {
			!this.$$cn && this.$$c && (this.$$c.$destroy(), this.$$me(), this.$$c = void 0);
		});
	}
	$$g_p(e) {
		return k(this.$$p_d).find((t) => this.$$p_d[t].attribute === e || !this.$$p_d[t].attribute && t.toLowerCase() === e) || e;
	}
});
function fm(e, t, n, r) {
	let i = n[e]?.type;
	if (t = i === "Boolean" && typeof t != "boolean" ? t != null : t, !r || !n[e]) return t;
	if (r === "toAttribute") switch (i) {
		case "Object":
		case "Array": return t == null ? null : JSON.stringify(t);
		case "Boolean": return t ? "" : null;
		case "Number": return t ?? null;
		default: return t;
	}
	else switch (i) {
		case "Object":
		case "Array": return t && JSON.parse(t);
		case "Boolean": return t;
		case "Number": return t == null ? t : +t;
		default: return t;
	}
}
function pm(e, t, n, r, i, a) {
	let o = class extends dm {
		constructor() {
			super(e, n, i), this.$$p_d = t;
		}
		static get observedAttributes() {
			return k(t).map((e) => (t[e].attribute || e).toLowerCase());
		}
	};
	return k(t).forEach((e) => {
		ae(o.prototype, e, {
			get() {
				return this.$$c && e in this.$$c ? this.$$c[e] : this.$$d[e];
			},
			set(n) {
				n = fm(e, n, t), this.$$d[e] = n;
				var r = this.$$c;
				r && (A(r, e)?.get ? r[e] = n : r.$set({ [e]: n }));
			}
		});
	}), r.forEach((e) => {
		ae(o.prototype, e, { get() {
			return this.$$c?.[e];
		} });
	}), a && (o = a(o)), e.element = o, o;
}
// src/helpers/promise-timeout.ts
var mm = class e extends Error {
	constructor(t, ...n) {
		super(...n), Error.captureStackTrace && Error.captureStackTrace(this, e), this.name = "TimeoutError", this.timeout = t, this.message = `Timed out in ${t} ms.`;
	}
}, 
// src/helpers/compute-card-size.ts
hm = (e, t) => {
	let n = new Promise((t, n) => {
		setTimeout(() => {
			n(new mm(e));
		}, e);
	});
	return Promise.race([t, n]);
}, gm = (e) => {
	if (typeof e.getCardSize == "function") try {
		return hm(500, e.getCardSize()).catch(() => 1);
	} catch {
		return 1;
	}
	return customElements.get(e.localName) ? 1 : customElements.whenDefined(e.localName).then(() => gm(e));
}, 
// src/Card.svelte
_m = /* @__PURE__ */ rf("<span class=\"loading svelte-lv9s7p\">Loading...</span>"), eh = /* @__PURE__ */ rf("<div><!></div>"), th = {
	hash: "svelte-lv9s7p",
	code: ".loading.svelte-lv9s7p {padding:1em;display:block;}.animation.svelte-lv9s7p {hui-card {display:flex;flex-direction:column;}}.outer-container.animation.svelte-lv9s7p {transition:margin-bottom 0.35s ease;}.outer-container.animation.open.svelte-lv9s7p,\n  .outer-container.animation.opening.svelte-lv9s7p {margin-bottom:inherit;}.outer-container.animation.close.svelte-lv9s7p,\n  .outer-container.animation.closing.svelte-lv9s7p {margin-bottom:var(--expander-animation-height, -100%);}.outer-container.animation.opening.svelte-lv9s7p {\n    animation: svelte-lv9s7p-fadeInOpacity 0.5s forwards ease;\n    -webkit-animation: svelte-lv9s7p-fadeInOpacity 0.5s forwards ease;}.outer-container.animation.closing.svelte-lv9s7p {\n      animation: svelte-lv9s7p-fadeOutOpacity 0.5s forwards ease;\n      -webkit-animation: svelte-lv9s7p-fadeOutOpacity 0.5s forwards ease;}.outer-container.svelte-lv9s7p > hui-card {margin-top:var(--child-card-margin-top, 0px);}\n  @keyframes svelte-lv9s7p-fadeInOpacity {\n      0% {\n          opacity: 0;\n      }\n      100% {\n          opacity: 1;\n      }\n  }\n  @-webkit-keyframes svelte-lv9s7p-fadeInOpacity {\n      0% {\n          opacity: 0;\n      }\n      100% {\n          opacity: 1;\n      }\n  }\n    @keyframes svelte-lv9s7p-fadeOutOpacity {\n      0% {\n          opacity: 1;\n      }\n      100% {\n          opacity: 0;\n      }\n  }\n  @-webkit-keyframes svelte-lv9s7p-fadeOutOpacity {\n      0% {\n          opacity: 1;\n      }\n      100% {\n          opacity: 0;\n      }\n  }"
};
function nh(e, t) {
	et(t, !0), pp(e, th);
	let n = lm(t, "config", 7), r = lm(t, "hass", 7), i = lm(t, "preview", 7), a = lm(t, "marginTop", 7, "0px"), o = lm(t, "open", 7), s = lm(t, "animation", 7, !0), c = lm(t, "animationState", 7), l = lm(t, "clearCardCss", 7, !1), u = null, d = /* @__PURE__ */ P(null), f = /* @__PURE__ */ P(!0), p = /* @__PURE__ */ P(0), m = q(() => JSON.parse(JSON.stringify(n())));
	di(() => {
		K(d) && (K(d).hass = r());
	}), di(() => {
		K(d) && i() !== void 0 && (K(d).preview = i());
	}), di(() => {
		K(d) && (m.disabled = !o(), K(d)._element?.dispatchEvent(new CustomEvent("card-visibility-changed", {
			detail: { value: o() },
			bubbles: !0,
			composed: !1
		})));
	}), pf(async () => {
		let e = document.createElement("hui-card");
		e.hass = r(), e.preview = i(), m.disabled = !o(), e.config = m, e.load(), u?.appendChild(e), F(d, e, !0), F(f, !1), K(d).addEventListener("ll-upgrade", (e) => {
			e.stopPropagation(), K(d)?._element && r() && (K(d)._element.hass = r());
		}, { capture: !0 }), l() && (e.style.setProperty("--ha-card-background", "transparent"), e.style.setProperty("--ha-card-box-shadow", "none"), e.style.setProperty("--ha-card-border-color", "transparent"), e.style.setProperty("--ha-card-border-width", "0px"), e.style.setProperty("--ha-card-backdrop-filter", "none")), s() && (F(p, await gm(e) * 56), u && F(p, K(p) + (window.getComputedStyle(u).marginTop ? parseFloat(window.getComputedStyle(u).marginTop) : 0)), new ResizeObserver((e) => {
			for (let t of e) if (t.contentBoxSize) {
				let e = Array.isArray(t.contentBoxSize) ? t.contentBoxSize[0] : t.contentBoxSize;
				e.blockSize && (F(p, e.blockSize, !0), K(d) && F(p, K(p) + (window.getComputedStyle(K(d)).marginTop ? parseFloat(window.getComputedStyle(K(d)).marginTop) : 0)));
			} else t.contentRect && (F(p, t.contentRect.height, !0), K(d) && F(p, K(p) + (window.getComputedStyle(K(d)).marginTop ? parseFloat(window.getComputedStyle(K(d)).marginTop) : 0)));
		}).observe(e));
	});
	var h = {
		get config() {
			return n();
		},
		set config(e) {
			n(e), B();
		},
		get hass() {
			return r();
		},
		set hass(e) {
			r(e), B();
		},
		get preview() {
			return i();
		},
		set preview(e) {
			i(e), B();
		},
		get marginTop() {
			return a();
		},
		set marginTop(e = "0px") {
			a(e), B();
		},
		get open() {
			return o();
		},
		set open(e) {
			o(e), B();
		},
		get animation() {
			return s();
		},
		set animation(e = !0) {
			s(e), B();
		},
		get animationState() {
			return c();
		},
		set animationState(e) {
			c(e), B();
		},
		get clearCardCss() {
			return l();
		},
		set clearCardCss(e = !1) {
			l(e), B();
		}
	}, g = eh(), _ = _c(g), v = (e) => {
		X(e, _m());
	};
	return mf(_, (e) => {
		K(f) && e(v);
	}), D(g), sm(g, (e) => u = e, () => u), gi(() => {
		mp(g, 1, `outer-container${o() ? " open" : " close"}${s() ? " animation " + c() : ""}`, "svelte-lv9s7p"), gp(g, `--child-card-margin-top: ${(o() ? a() : "0px") ?? ""};${K(p) ? ` --expander-animation-height: -${K(p)}px;` : ""}`);
	}), X(e, g), tt(h);
}
customElements.define("expander-sub-card", pm(nh, {
	config: {},
	hass: {},
	preview: {},
	marginTop: {},
	open: {},
	animation: {},
	animationState: {},
	clearCardCss: {}
}, [], [], { mode: "open" }));
// src/helpers/forward-haptic.ts
var rh = (e, t) => {
	e.dispatchEvent?.(new CustomEvent("haptic", {
		detail: t,
		bubbles: !0,
		composed: !0
	}));
}, 
// node_modules/.pnpm/get-promisable-result@2.1.1/node_modules/get-promisable-result/dist/esm/index.js
ih = 10, ah = 10, oh = (e, t, n = {}) => {
	let { retries: r = ih, delay: i = ah, shouldReject: a = !0, signal: o } = n, s = n.rejectMessage ?? "Could not get the result after {{ retries }} retries";
	return new Promise((n, c) => {
		let l = 0, u = () => {
			let o = e();
			t(o) ? n(o) : ++l < r ? setTimeout(u, i) : a ? c(Error(s.replace(/\{\{\s*retries\s*\}\}/g, `${r}`))) : n(o);
		};
		o?.throwIfAborted(), o?.addEventListener("abort", () => {
			c(o.reason);
		}, { once: !0 }), u();
	});
}, 
// node_modules/.pnpm/home-assistant-javascript-templates@9.0.1_get-promisable-result@2.1.1/node_modules/home-assistant-javascript-templates/dist/esm/index.js
sh = "[home-assistant-javascript-templates]", ch = /^(?!ref\.)([a-z_]+)\.(\w+)$/, lh, uh, dh, fh;
(function(e) {
	e.UNKNOWN = "unknown", e.UNAVAILABLE = "unavailable";
})(lh ||= {}), function(e) {
	e.AREA_ID = "area_id", e.NAME = "name";
}(uh ||= {}), function(e) {
	e.PANEL_URL = "panel_url", e.LANG = "lang";
}(dh ||= {}), function(e) {
	e.LOCATION_CHANGED = "location-changed", e.TRANSLATIONS_UPDATED = "translations-updated", e.POPSTATE = "popstate", e.SUBSCRIBE_ENTITIES = "subscribe_entities";
}(fh ||= {});
var ph = "refs", mh = (e) => e.reduce((e, t) => {
	let [n, r] = t;
	return e[n.replace(ch, "$2")] = r, e;
}, {}), hh = (e) => e.includes("."), gh = "ref", _h = "value", eg = "toJSON", tg = (e) => `${gh}.${e}`, ng = class {
	constructor(e) {
		this._clientSideEntities = Object.values(dh), this._updateSubscriptionsTimeoutTimer = void 0, this._updateSubscriptionsTimeoutDelay = 1, this._callback = e, this._subscriptions = /* @__PURE__ */ new Map(), this._panelUrlCallbackBinded = this._panelUrlCallback.bind(this), this._langCallbackBinded = this._langCallback.bind(this);
	}
	_buildSubscribeEntityEvent(e) {
		return { c: { [e]: {} } };
	}
	_isHomeAssistantEntity(e) {
		return ch.test(e);
	}
	_isClientSideEntity(e) {
		return this._clientSideEntities.includes(e);
	}
	_getSubscriptionsEntityIds(e) {
		let t = [], n = [];
		return e.forEach((e) => {
			this._isHomeAssistantEntity(e) && t.push(e), this._isClientSideEntity(e) && n.push(e);
		}), {
			homeAssistant: t,
			custom: n
		};
	}
	_getNotSubscribedEntities(e) {
		let t = !1, n = !1;
		for (let r of e) if (this.isEntitySuscribed(r) || (!t && this._isHomeAssistantEntity(r) && (t = !0), !n && this._isClientSideEntity(r) && (n = !0)), t && n) break;
		return {
			homeAssistant: t,
			custom: n
		};
	}
	_insertSubscription(e, t, n) {
		this.addSubscription(e, /* @__PURE__ */ new Map([[t, new Map([n])]]));
	}
	_panelUrlCallback() {
		this._callback(this._buildSubscribeEntityEvent(dh.PANEL_URL));
	}
	_langCallback() {
		this._callback(this._buildSubscribeEntityEvent(dh.LANG));
	}
	_updateWebSocketSubscription(e) {
		let t = () => function(e, t, n, r) {
			return new (n ||= Promise)(function(t, i) {
				function a(e) {
					try {
						s(r.next(e));
					} catch (e) {
						i(e);
					}
				}
				function o(e) {
					try {
						s(r.throw(e));
					} catch (e) {
						i(e);
					}
				}
				function s(e) {
					var r;
					e.done ? t(e.value) : ((r = e.value) instanceof n ? r : new n(function(e) {
						e(r);
					})).then(a, o);
				}
				s((r = r.apply(e, [])).next());
			});
		}(this, void 0, void 0, function* () {
			try {
				if (e.length > 0) return yield (yield window.hassConnection).conn.subscribeMessage((e) => this._callback(e), {
					type: fh.SUBSCRIBE_ENTITIES,
					entity_ids: e
				});
			} catch (e) {
				console.error(`${sh}: ${e}`);
			}
		});
		clearTimeout(this._updateSubscriptionsTimeoutTimer), this._updateSubscriptionsTimeoutTimer = window.setTimeout(() => {
			var e;
			(e = this._cancelWebSocketSubscription) == null || e.then((e) => {
				e?.();
			}), this._cancelWebSocketSubscription = t();
		}, this._updateSubscriptionsTimeoutDelay);
	}
	_updateClientSideEntitiesSubscriptions(e) {
		e.includes(dh.PANEL_URL) ? (window.addEventListener(fh.LOCATION_CHANGED, this._panelUrlCallbackBinded), window.addEventListener(fh.POPSTATE, this._panelUrlCallbackBinded)) : (window.removeEventListener(fh.LOCATION_CHANGED, this._panelUrlCallbackBinded), window.removeEventListener(fh.POPSTATE, this._panelUrlCallbackBinded)), e.includes(dh.LANG) ? window.addEventListener(fh.TRANSLATIONS_UPDATED, this._langCallbackBinded) : window.removeEventListener(fh.TRANSLATIONS_UPDATED, this._langCallbackBinded);
	}
	_updateSubscriptions(e) {
		let t = this._getSubscriptionsEntityIds([...this._subscriptions.keys()]);
		e.homeAssistant && this._updateWebSocketSubscription(t.homeAssistant), e.custom && this._updateClientSideEntitiesSubscriptions(t.custom);
	}
	isEntitySuscribed(e) {
		return this._subscriptions.has(e);
	}
	getEntitySubscriptionRenderingFunctionMap(e) {
		return this._subscriptions.get(e);
	}
	addSubscription(e, t) {
		this._subscriptions.set(e, t);
	}
	addSubscriptions(e, t, n, r) {
		let i = this._getNotSubscribedEntities(n);
		n.forEach((n) => {
			let i = [t, r];
			if (this.isEntitySuscribed(n)) {
				let r = this.getEntitySubscriptionRenderingFunctionMap(n);
				if (r.has(e)) {
					let n = r.get(e);
					n.has(t) || n.set(...i);
				} else r.set(e, new Map([i]));
			} else this._insertSubscription(n, e, i);
		}), (i.homeAssistant || i.custom) && this._updateSubscriptions(i);
	}
	deleteSubscription(e) {
		this.isEntitySuscribed(e) && (this._subscriptions.delete(e), this._updateSubscriptions({
			homeAssistant: this._isHomeAssistantEntity(e),
			custom: this._isClientSideEntity(e)
		}));
	}
	deleteSubscriptions() {
		this._subscriptions.clear(), this._updateSubscriptions({
			homeAssistant: !0,
			custom: !0
		});
	}
	removeSubscriptionByTemplateAndRenderingFunction(e, t) {
		let n = [];
		this._subscriptions.forEach((r, i) => {
			if (r.has(e)) {
				let a = r.get(e);
				a.delete(t), a.size === 0 && (r.delete(e), r.size === 0 && (this._subscriptions.delete(i), n.push(i)));
			}
		});
		let r = this._getSubscriptionsEntityIds(n), i = r.homeAssistant.length > 0, a = r.custom.length > 0;
		(i || a) && this._updateSubscriptions({
			homeAssistant: i,
			custom: a
		});
	}
}, rg = class {
	constructor(e, t) {
		let { throwErrors: n = !1, throwWarnings: r = !0, variables: i = {}, refs: a = {}, refsVariableName: o = ph, autoReturn: s = !0 } = t;
		this._templateSubscriber = new ng(this._entityWatchCallback.bind(this)), this._throwErrors = n, this._throwWarnings = r, this._variables = i, this._refsVariableName = o, this._autoReturn = s, this._clientSideEntitiesRegExp = RegExp(`(^|[ \\?(+:\\{\\[><,])(${Object.values(dh).join("|")})($|[ \\?)+:\\}\\]><.,])`, "gm"), this._scopped = function(e, t, n) {
			let r = () => Object.entries(e.hass.areas), i = () => Object.entries(e.hass.devices), a = () => Object.entries(e.hass.entities), o = /* @__PURE__ */ new Set(), s = /* @__PURE__ */ new Map(), c = (e, t) => {
				n && console.warn(`${e} ${t} used in a JavaScript template doesn't exist`);
			}, l = (e) => c("Entity", e), u = (e) => c("Domain", e), d = (e) => {
				let r = SyntaxError(e);
				if (t) throw r;
				n && console.warn(r);
			}, f = (t) => {
				e.hass.states[t] ? o.add(t) : l(t);
			}, p = (e) => {
				o.add(e);
			}, m = (t, n) => {
				let { with_unit: r = !1, rounded: i = !1 } = n;
				if (t) {
					let n = t.state, a = t.attributes.unit_of_measurement, o = Number(i), s = !1 === i || isNaN(Number(n)) ? n : new Intl.NumberFormat(e.hass.language, {
						minimumFractionDigits: o,
						maximumFractionDigits: o
					}).format(Number(n));
					return r && a ? `${s} ${a}` : s;
				}
			}, h = (e) => new Proxy(e, { get: (e, t) => t === "state_with_unit" ? m(e, {
				rounded: !0,
				with_unit: !0
			}) : e[t] });
			return {
				get hass() {
					return e.hass;
				},
				states: new Proxy((t, n = {}) => {
					if (hh(t)) return f(t), m(e.hass.states[t], n);
					throw SyntaxError(`${sh}: states method cannot be used with a domain, use it as an object instead.`);
				}, { get(t, n) {
					if (hh(n)) return f(n), h(e.hass.states[n]);
					let r = Object.entries(e.hass.states).filter(([e]) => e.startsWith(n));
					return r.length || u(n), new Proxy(mh(r), { get: (e, t) => (f(`${n}.${t}`), h(e[t])) });
				} }),
				state_translated(t) {
					if (f(t), e.hass.states[t]) return e.hass.formatEntityState(e.hass.states[t]);
				},
				is_state(t, n) {
					return f(t), Array.isArray(n) ? n.some((n) => e.hass.states[t]?.state === n) : e.hass.states[t]?.state === n;
				},
				state_attr(t, n) {
					return f(t), e.hass.states[t]?.attributes?.[n];
				},
				state_attr_translated(t, n) {
					if (f(t), e.hass.states[t]) return e.hass.formatEntityAttributeValue(e.hass.states[t], n);
				},
				is_state_attr(e, t, n) {
					return this.state_attr(e, t) === n;
				},
				has_value(e) {
					return this.states(e) ? !(this.is_state(e, lh.UNKNOWN) || this.is_state(e, lh.UNAVAILABLE)) : (l(e), !1);
				},
				entities: new Proxy((t) => {
					if (t === void 0) return e.hass.entities;
					if (hh(t)) return f(t), e.hass.entities[t];
					let n = a().filter(([e]) => e.startsWith(t));
					return n.length || u(t), new Proxy(mh(n), { get: (e, n) => (f(`${t}.${n}`), e[n]) });
				}, { get: (e, t) => e(t) }),
				entity_prop(t, n) {
					return f(t), e.hass.entities[t]?.[n];
				},
				is_entity_prop(e, t, n) {
					return this.entity_prop(e, t) === n;
				},
				devices: new Proxy((t) => {
					if (t === void 0) return e.hass.devices;
					if (hh(t)) throw SyntaxError(`${sh}: devices method cannot be used with an entity id, you should use a device id instead.`);
					return e.hass.devices[t];
				}, { get(t, n) {
					if (hh(n)) throw SyntaxError(`${sh}: devices cannot be accesed using an entity id, you should use a device id instead.`);
					return e.hass.devices[n];
				} }),
				device_attr(t, n) {
					if (hh(t)) {
						f(t);
						let r = e.hass.entities[t]?.device_id;
						return e.hass.devices[r]?.[n];
					}
					return e.hass.devices[t]?.[n];
				},
				is_device_attr(e, t, n) {
					return this.device_attr(e, t) === n;
				},
				device_id(t) {
					return hh(t) ? (f(t), e.hass.entities[t]?.device_id) : i().find((e) => e[1].name === t)?.[0];
				},
				device_name(t) {
					if (hh(t)) {
						f(t);
						let n = e.hass.entities[t]?.device_id;
						return e.hass.devices[n]?.name ?? void 0;
					}
					return e.hass.devices[t]?.name ?? void 0;
				},
				areas: () => r().map(([, e]) => e.area_id),
				area_id(t) {
					if (t in e.hass.devices) return this.device_attr(t, uh.AREA_ID);
					let n = e.hass.entities[t]?.device_id;
					return n ? this.device_attr(n, uh.AREA_ID) : r().find(([, e]) => e.name === t)?.[1]?.area_id;
				},
				area_name(t) {
					let n;
					t in e.hass.devices && (n = this.device_attr(t, uh.AREA_ID));
					let i = e.hass.entities[t]?.device_id;
					return i && (n = this.device_attr(i, uh.AREA_ID)), r().find(([, e]) => e.area_id === t || e.area_id === n)?.[1]?.name;
				},
				area_entities(e) {
					let t = r().find(([, t]) => t.area_id === e || t.name === e);
					return t ? a().filter(([, e]) => e.area_id === t[1].area_id).map(([e]) => e) : [];
				},
				area_devices(e) {
					let t = r().find(([, t]) => t.area_id === e || t.name === e);
					return t ? i().filter(([, e]) => e.area_id === t[1].area_id).map(([, e]) => e.id) : [];
				},
				get user_name() {
					return e.hass.user.name;
				},
				get user_is_admin() {
					return e.hass.user.is_admin;
				},
				get user_is_owner() {
					return e.hass.user.is_owner;
				},
				get user_agent() {
					return window.navigator.userAgent;
				},
				get tracked() {
					return o;
				},
				cleanTracked() {
					o.clear();
				},
				ref(e, t, n = void 0) {
					let r = tg(t);
					if (s.has(t)) return s.get(t);
					let i = new Proxy({
						[_h]: n,
						[eg]() {
							return this[_h];
						}
					}, {
						get(e, t, n) {
							if (t === _h || t === eg) return p(r), Reflect.get(e, t, n);
							d(`${t} is not a valid ${gh} property. A ${gh} only exposes a "${_h}" property`);
						},
						set: (t, n, i) => n === _h ? (t[_h] = i, e({ c: { [r]: {} } }), !0) : (d(`property "${n}" cannot be set in a ${gh}`), !1)
					});
					return s.set(t, i), i;
				},
				unref(e, t) {
					let n = tg(t);
					s.has(t) ? (s.delete(t), e(n)) : d(`${t} is not a ref or it has been unrefed already`);
				},
				refs(e, t, n = {}) {
					let r = this.ref, i = this.unref, a = new Proxy(n, {
						get: (t, n) => r(e, n).value,
						set: (t, n, i) => (r(e, n).value = i, !0)
					});
					return Object.entries(n).forEach((n) => {
						let [a, o] = n;
						s.has(a) && i(t, a), r(e, a, o);
					}), a;
				},
				cleanRefs(e) {
					Array.from(s.keys()).forEach((t) => {
						this.unref(e, t);
					});
				},
				clientSideProxy: new Proxy({}, { get(t, r) {
					switch (Object.values(dh).includes(r) && p(r), r) {
						case dh.PANEL_URL: return window.location.pathname;
						case dh.LANG: return e.hass.language;
					}
					n && console.warn(`clientSideProxy should only be used to access these variables: ${Object.values(dh).join(", ")}`);
				} })
			};
		}(e, n, r), this.refs = a;
	}
	_executeRenderingFunctions(e) {
		e.forEach((e, t) => {
			e.forEach((e, n) => {
				this.trackTemplate(t, n, e);
			});
		});
	}
	_executeRenderingFunctionsByEntityId(e) {
		let t = this._templateSubscriber.getEntitySubscriptionRenderingFunctionMap(e);
		t && this._executeRenderingFunctions(t);
	}
	_entityWatchCallback(e) {
		if (e.c) for (let t in e.c) this._executeRenderingFunctionsByEntityId(t);
	}
	parseTemplate(e, t = {}) {
		try {
			this._scopped.cleanTracked();
			let { variables: n = {}, refs: r = {} } = t, i = new Map(Object.entries(Object.assign(Object.assign({}, this._variables), n))), a = e.trim().replace(this._clientSideEntitiesRegExp, "$1clientSide.$2$3"), o = a.includes("return") || !this._autoReturn ? a : `return ${a}`;
			return {
				result: Function("hass", "states", "state_translated", "is_state", "state_attr", "state_attr_translated", "is_state_attr", "has_value", "entities", "entity_prop", "is_entity_prop", "devices", "device_attr", "is_device_attr", "device_id", "device_name", "areas", "area_id", "area_name", "area_entities", "area_devices", "user_name", "user_is_admin", "user_is_owner", "user_agent", "clientSide", "ref", "unref", this._refsVariableName, ...Array.from(i.keys()), `"use strict"; ${o}`)(this._scopped.hass, this._scopped.states, this._scopped.state_translated.bind(this._scopped), this._scopped.is_state.bind(this._scopped), this._scopped.state_attr.bind(this._scopped), this._scopped.state_attr_translated.bind(this._scopped), this._scopped.is_state_attr.bind(this._scopped), this._scopped.has_value.bind(this._scopped), this._scopped.entities, this._scopped.entity_prop, this._scopped.is_entity_prop.bind(this._scopped), this._scopped.devices, this._scopped.device_attr.bind(this._scopped), this._scopped.is_device_attr.bind(this._scopped), this._scopped.device_id.bind(this._scopped), this._scopped.device_name.bind(this._scopped), this._scopped.areas.bind(this._scopped), this._scopped.area_id.bind(this._scopped), this._scopped.area_name.bind(this._scopped), this._scopped.area_entities.bind(this._scopped), this._scopped.area_devices.bind(this._scopped), this._scopped.user_name, this._scopped.user_is_admin, this._scopped.user_is_owner, this._scopped.user_agent, this._scopped.clientSideProxy, this._scopped.ref.bind(this._scopped, this._entityWatchCallback.bind(this)), this._scopped.unref.bind(this._scopped, this.cleanTracked.bind(this)), this._scopped.refs(this._entityWatchCallback.bind(this), this.cleanTracked.bind(this), r), ...Array.from(i.values())),
				entities: [...this._scopped.tracked]
			};
		} catch (e) {
			if (this._throwErrors) throw e;
			return this._throwWarnings && console.warn(e), {
				result: void 0,
				entities: []
			};
		}
	}
	renderTemplate(e, t = {}) {
		let { result: n } = this.parseTemplate(e, t);
		return n;
	}
	trackTemplate(e, t, n = {}) {
		let { result: r, entities: i } = this.parseTemplate(e, n);
		return this._templateSubscriber.addSubscriptions(e, t, i, n), t(r), () => this._templateSubscriber.removeSubscriptionByTemplateAndRenderingFunction(e, t);
	}
	cleanTracked(e) {
		e ? this._templateSubscriber.deleteSubscription(e) : this._templateSubscriber.deleteSubscriptions();
	}
	get variables() {
		return this._variables;
	}
	set variables(e) {
		this._variables = e;
	}
	get refs() {
		return this._scopped.refs(this._entityWatchCallback.bind(this), this.cleanTracked.bind(this));
	}
	set refs(e) {
		this._scopped.cleanRefs(this.cleanTracked.bind(this)), this._scopped.refs(this._entityWatchCallback.bind(this), this.cleanTracked.bind(this), e);
	}
}, ig = class {
	constructor(e, t = {}) {
		this._renderer = oh(() => e.hass, (e) => !!(e && e.areas && e.devices && e.entities && e.states && e.user), {
			retries: 100,
			delay: 50,
			rejectMessage: "The provided element doesn't contain a proper or initialised hass object"
		}).then(() => new rg(e, t));
	}
	getRenderer() {
		return this._renderer;
	}
};
// src/helpers/templates.ts
function ag(e = {}, t = {}) {
	return new ig(document.querySelector("home-assistant"), {
		autoReturn: !1,
		variables: e,
		refs: t,
		refsVariableName: "variables"
	}).getRenderer();
}
function og(e) {
	return !e || typeof e != "string" ? !1 : String(e).trim().startsWith("[[[") && String(e).trim().endsWith("]]]");
}
function sg(e, t, n, r = {}) {
	if (!og(n)) throw Error("Not a valid JS template");
	return n = String(n).trim().slice(3, -3), e.then((e) => e.trackTemplate(n, t, { variables: r }));
}
function cg(e, t, n) {
	e.then((e) => {
		e.refs[t] = n;
	});
}
function lg(e, t) {
	e.then((e) => {
		let n = t.detail;
		Object.keys(n).forEach((t) => {
			let r = n[t].property, i = n[t].value, a = `${t}_${r}`;
			e.refs[a] = i;
		});
	});
}
// node_modules/.pnpm/shadow-dom-selector@6.2.4_get-promisable-result@2.1.1/node_modules/shadow-dom-selector/dist/esm/index.js
function ug(e, t, n, r) {
	return new (n ||= Promise)(function(i, a) {
		function o(e) {
			try {
				c(r.next(e));
			} catch (e) {
				a(e);
			}
		}
		function s(e) {
			try {
				c(r.throw(e));
			} catch (e) {
				a(e);
			}
		}
		function c(e) {
			var t;
			e.done ? i(e.value) : ((t = e.value) instanceof n ? t : new n(function(e) {
				e(t);
			})).then(o, s);
		}
		c((r = r.apply(e, t || [])).next());
	});
}
var dg = "$", fg = ":host", pg = "invalid selector", mg = 10, hg = 10, gg = !1, _g = "Wrong parameters have been provided.", e_ = () => `You can not select a shadowRoot (${dg}) of the document.`, t_ = () => `You can not select a shadowRoot (${dg}) of a shadowRoot.`, n_ = (e) => typeof e == "string", r_ = (e) => !!e && (e instanceof Document || e instanceof Element || e instanceof ShadowRoot), i_ = (e) => {
	return t = e, Object.prototype.toString.call(t) === "[object Object]" && (Object.keys(e).length === 0 || [
		"retries",
		"delay",
		"shouldReject"
	].some((t) => t in e));
	var t;
}, a_ = (e, t, n) => {
	if (n_(e)) return i_(t) ? [
		document,
		e,
		t.retries ?? mg,
		t.delay ?? hg,
		t.shouldReject ?? gg
	] : [
		document,
		e,
		mg,
		hg,
		gg
	];
	if (r_(e) && n_(t)) return i_(n) ? [
		e,
		t,
		n.retries ?? mg,
		n.delay ?? hg,
		n.shouldReject ?? gg
	] : [
		e,
		t,
		mg,
		hg,
		gg
	];
	throw TypeError(_g);
};
function o_(e, t) {
	return e.split(",").map((e) => e.trim()).map((e) => t(e.split(dg).map((e) => e.trim())));
}
function s_(e, t) {
	return `${e} cannot be used with a selector ending in a shadowRoot (${dg}).${t ? ` If you want to select a shadowRoot, use ${t} instead.` : ""}`;
}
function c_(e) {
	return e instanceof Promise ? e : Promise.resolve(e);
}
function l_(e, t) {
	let n = null, r = e.length;
	for (let i = 0; i < r; i++) {
		if (i === 0) {
			if (e[i].length) n = t.querySelector(e[i]);
			else {
				if (t instanceof Document) throw SyntaxError(e_());
				if (t instanceof ShadowRoot) throw SyntaxError(t_());
				n = t.shadowRoot?.querySelector(e[++i]) || null;
			}
		} else n = n.shadowRoot?.querySelector(`${fg} ${e[i]}`) || null;
		if (n === null) return null;
	}
	return n;
}
function u_(e, t) {
	let n = [...e], r = n.pop();
	return n.length ? (l_(n, t)?.shadowRoot)?.querySelectorAll(`${fg} ${r}`) || null : t.querySelectorAll(r);
}
function d_(e, t) {
	if (e.length === 1 && !e[0].length) {
		if (t instanceof Document) throw SyntaxError(e_());
		if (t instanceof ShadowRoot) throw SyntaxError(t_());
		return t.shadowRoot;
	}
	return l_(e, t)?.shadowRoot || null;
}
function f_(e, t, n = "querySelector", r = "shadowRootQuerySelector") {
	let i = o_(t, (e) => {
		if (!e[e.length - 1].length) throw SyntaxError(s_(n, r));
		return e;
	}), a = i.length;
	for (let t = 0; t < a; t++) {
		let n = l_(i[t], e);
		if (n) return n;
	}
	return null;
}
function p_(e, t, n = "querySelectorAll") {
	let r = o_(t, (e) => {
		if (!e[e.length - 1].length) throw SyntaxError(s_(n));
		return e;
	}), i = r.length;
	for (let t = 0; t < i; t++) {
		let n = u_(r[t], e);
		if (n?.length) return n;
	}
	return document.querySelectorAll(pg);
}
function m_(e, t, n = "shadowRootQuerySelector", r = "querySelector") {
	let i = o_(t, (e) => {
		if (e.pop().length) throw SyntaxError(function(e, t) {
			return `${e} must be used with a selector ending in a shadowRoot (${dg}). If you don't want to select a shadowRoot, use ${t} instead.`;
		}(n, r));
		return e;
	}), a = i.length;
	for (let t = 0; t < a; t++) {
		let n = d_(i[t], e);
		if (n) return n;
	}
	return null;
}
var h_ = (e, t) => {
	let n = e.querySelectorAll(t);
	if (n.length) return n;
	if (e instanceof Element && e.shadowRoot) {
		let n = h_(e.shadowRoot, t);
		if (n.length) return n;
	}
	let r = Array.from(e.querySelectorAll("*"));
	for (let e of r) {
		let n = h_(e, t);
		if (n.length) return n;
	}
	return document.querySelectorAll(pg);
}, g_ = (e, t, n, r, i) => oh(() => h_(e, t), (e) => !!e.length, {
	retries: n,
	delay: r,
	shouldReject: i
});
function __(e, t, n) {
	return ug(this, void 0, void 0, function* () {
		return yield function(e, t, n, r, i) {
			return ug(this, void 0, void 0, function* () {
				return oh(() => f_(e, t, "asyncQuerySelector", "asyncShadowRootQuerySelector"), (e) => !!e, {
					retries: n,
					delay: r,
					shouldReject: i
				});
			});
		}(...a_(e, t, n));
	});
}
function e1(e, t, n) {
	return ug(this, void 0, void 0, function* () {
		return function(e, t, n, r, i) {
			return ug(this, void 0, void 0, function* () {
				return oh(() => p_(e, t, "asyncQuerySelectorAll"), (e) => !!e.length, {
					retries: n,
					delay: r,
					shouldReject: i
				});
			});
		}(...a_(e, t, n));
	});
}
function t1(e, t, n) {
	return ug(this, void 0, void 0, function* () {
		return function(e, t, n, r, i) {
			return ug(this, void 0, void 0, function* () {
				return oh(() => m_(e, t, "asyncShadowRootQuerySelector", "asyncQuerySelector"), (e) => !!e, {
					retries: n,
					delay: r,
					shouldReject: i
				});
			});
		}(...a_(e, t, n));
	});
}
var n1 = class e {
	constructor(e, t) {
		e instanceof Node || e instanceof Promise ? (this._element = e, this._asyncParams = Object.assign({
			retries: mg,
			delay: hg,
			shouldReject: gg
		}, t || {})) : (this._element = document, this._asyncParams = Object.assign({
			retries: mg,
			delay: hg,
			shouldReject: gg
		}, e || {}));
	}
	get element() {
		return c_(this._element).then((e) => {
			if (e instanceof NodeList) {
				if (e[0]) return e[0];
				if (!this._asyncParams.shouldReject) return null;
				throw SyntaxError("The \"element\" method can only be called from a NodeList with elements.");
			}
			if (e) return e;
			if (!this._asyncParams.shouldReject) return null;
			throw SyntaxError("The \"element\" method can only be called from a non-null element.");
		});
	}
	get $() {
		let t = c_(this._element).then((e) => {
			if (e instanceof Document || e instanceof ShadowRoot || e === null || e instanceof NodeList && e.length === 0) {
				if (!this._asyncParams.shouldReject) return null;
				throw SyntaxError("The \"$\" method can only be called in an element with a ShadowRoot.");
			}
			return e instanceof NodeList ? t1(e[0], dg, this._asyncParams) : t1(e, dg, this._asyncParams);
		});
		return new e(t, this._asyncParams);
	}
	get all() {
		return c_(this._element).then((e) => {
			if (e instanceof NodeList) {
				if (e.length === 0 && this._asyncParams.shouldReject) throw SyntaxError("The \"all\" method can only be called in a valid element.");
				return e;
			}
			if (!this._asyncParams.shouldReject) return document.querySelectorAll(pg);
			throw SyntaxError("The \"all\" method can only be called in a NodeList element.");
		});
	}
	get asyncParams() {
		return this._asyncParams;
	}
	eq(e) {
		return ug(this, void 0, void 0, function* () {
			return c_(this._element).then((t) => {
				if (t instanceof NodeList) {
					if (t[e]) return t[e];
					if (!this._asyncParams.shouldReject) return null;
					throw SyntaxError(`Could not get any element at index ${e}.`);
				}
				if (!this._asyncParams.shouldReject) return null;
				throw SyntaxError("The \"eq\" method can only be called in a NodeList element.");
			});
		});
	}
	query(t) {
		let n = c_(this._element).then((e) => {
			if (e === null || e instanceof NodeList && e.length === 0) {
				if (!this._asyncParams.shouldReject) return null;
				throw SyntaxError("The \"query\" method can only be called from a defined element.");
			}
			return e instanceof NodeList ? e1(e[0], t, this._asyncParams) : e1(e, t, this._asyncParams);
		});
		return new e(n, this._asyncParams);
	}
	deepQuery(t) {
		let n = c_(this._element).then((e) => {
			if (e === null || e instanceof NodeList && e.length === 0) {
				if (!this._asyncParams.shouldReject) return null;
				throw SyntaxError("The \"deepQuery\" method can only be called from a defined element.");
			}
			return e instanceof NodeList ? Promise.race(Array.from(e).map((e) => g_(e, t, this._asyncParams.retries, this._asyncParams.delay, this._asyncParams.shouldReject))) : g_(e, t, this._asyncParams.retries, this._asyncParams.delay, this._asyncParams.shouldReject);
		});
		return new e(n, this._asyncParams);
	}
};
// node_modules/.pnpm/home-assistant-query-selector@8.0.0_shadow-dom-selector@6.2.4_get-promisable-result@2.1.1_/node_modules/home-assistant-query-selector/dist/esm/index.js
function r1(e, t, n, r) {
	return new (n ||= Promise)(function(i, a) {
		function o(e) {
			try {
				c(r.next(e));
			} catch (e) {
				a(e);
			}
		}
		function s(e) {
			try {
				c(r.throw(e));
			} catch (e) {
				a(e);
			}
		}
		function c(e) {
			var t;
			e.done ? i(e.value) : ((t = e.value) instanceof n ? t : new n(function(e) {
				e(t);
			})).then(o, s);
		}
		c((r = r.apply(e, t || [])).next());
	});
}
var i1 = "$", a1 = {
	retries: 100,
	delay: 50,
	shouldReject: !1
}, o1, s1, Z, c1, Q;
(function(e) {
	e.HOME_ASSISTANT = "HOME_ASSISTANT", e.HOME_ASSISTANT_MAIN = "HOME_ASSISTANT_MAIN", e.HA_DRAWER = "HA_DRAWER", e.HA_SIDEBAR = "HA_SIDEBAR", e.PARTIAL_PANEL_RESOLVER = "PARTIAL_PANEL_RESOLVER";
})(o1 ||= {}), function(e) {
	e.HA_PANEL_LOVELACE = "HA_PANEL_LOVELACE", e.HUI_ROOT = "HUI_ROOT", e.HEADER = "HEADER", e.HUI_VIEW = "HUI_VIEW";
}(s1 ||= {}), function(e) {
	e.HA_MORE_INFO_DIALOG = "HA_MORE_INFO_DIALOG", e.HA_DIALOG = "HA_DIALOG", e.HA_DIALOG_CONTENT = "HA_DIALOG_CONTENT", e.HA_MORE_INFO_DIALOG_INFO = "HA_MORE_INFO_DIALOG_INFO", e.HA_DIALOG_MORE_INFO_HISTORY_AND_LOGBOOK = "HA_DIALOG_MORE_INFO_HISTORY_AND_LOGBOOK", e.HA_DIALOG_MORE_INFO_SETTINGS = "HA_DIALOG_MORE_INFO_SETTINGS";
}(Z ||= {}), function(e) {
	e.ON_LISTEN = "onListen", e.ON_PANEL_LOAD = "onPanelLoad", e.ON_LOVELACE_PANEL_LOAD = "onLovelacePanelLoad", e.ON_MORE_INFO_DIALOG_OPEN = "onMoreInfoDialogOpen", e.ON_HISTORY_AND_LOGBOOK_DIALOG_OPEN = "onHistoryAndLogBookDialogOpen", e.ON_SETTINGS_DIALOG_OPEN = "onSettingsDialogOpen";
}(c1 ||= {}), function(e) {
	e.HOME_ASSISTANT = "home-assistant", e.HOME_ASSISTANT_MAIN = "home-assistant-main", e.HA_DRAWER = "ha-drawer", e.HA_SIDEBAR = "ha-sidebar", e.PARTIAL_PANEL_RESOLVER = "partial-panel-resolver", e.HA_PANEL_LOVELACE = "ha-panel-lovelace", e.HUI_ROOT = "hui-root", e.HEADER = ".header", e.HUI_VIEW = "hui-view", e.HA_MORE_INFO_DIALOG = "ha-more-info-dialog", e.HA_DIALOG = "ha-dialog", e.HA_ADAPTATIVE_DIALOG = "ha-adaptive-dialog", e.HA_DIALOG_CONTENT = ".content", e.HA_MORE_INFO_DIALOG_INFO = "ha-more-info-info", e.HA_DIALOG_MORE_INFO_HISTORY_AND_LOGBOOK = "ha-more-info-history-and-logbook", e.HA_DIALOG_MORE_INFO_SETTINGS = "ha-more-info-settings", e.DIV = "div", e.FIRST_CHILD = ":scope > *";
}(Q ||= {});
var l1 = { [o1.HOME_ASSISTANT]: {
	selector: Q.HOME_ASSISTANT,
	children: { shadowRoot: {
		selector: i1,
		children: { [o1.HOME_ASSISTANT_MAIN]: {
			selector: Q.HOME_ASSISTANT_MAIN,
			children: { shadowRoot: {
				selector: i1,
				children: { [o1.HA_DRAWER]: {
					selector: Q.HA_DRAWER,
					children: {
						[o1.HA_SIDEBAR]: {
							selector: Q.HA_SIDEBAR,
							children: { shadowRoot: { selector: i1 } }
						},
						[o1.PARTIAL_PANEL_RESOLVER]: { selector: Q.PARTIAL_PANEL_RESOLVER }
					}
				} }
			} }
		} }
	} }
} }, u1 = { [s1.HA_PANEL_LOVELACE]: {
	selector: Q.HA_PANEL_LOVELACE,
	children: { shadowRoot: {
		selector: i1,
		children: { [s1.HUI_ROOT]: {
			selector: Q.HUI_ROOT,
			children: { shadowRoot: {
				selector: i1,
				children: {
					[s1.HEADER]: { selector: Q.HEADER },
					[s1.HUI_VIEW]: { selector: Q.HUI_VIEW }
				}
			} }
		} }
	} }
} }, d1 = { shadowRoot: {
	selector: i1,
	children: { [Z.HA_MORE_INFO_DIALOG]: {
		selector: Q.HA_MORE_INFO_DIALOG,
		children: { shadowRoot: {
			selector: i1,
			children: { [Z.HA_DIALOG]: {
				selector: `${Q.HA_ADAPTATIVE_DIALOG}, ${Q.HA_DIALOG}`,
				children: { [Z.HA_DIALOG_CONTENT]: {
					selector: Q.HA_DIALOG_CONTENT,
					children: {
						[Z.HA_MORE_INFO_DIALOG_INFO]: { selector: Q.HA_MORE_INFO_DIALOG_INFO },
						[Z.HA_DIALOG_MORE_INFO_HISTORY_AND_LOGBOOK]: { selector: Q.HA_DIALOG_MORE_INFO_HISTORY_AND_LOGBOOK },
						[Z.HA_DIALOG_MORE_INFO_SETTINGS]: { selector: Q.HA_DIALOG_MORE_INFO_SETTINGS }
					}
				} }
			} }
		} }
	} }
} }, f1 = (e, t, n, r = !1) => Object.entries(t || {}).reduce((t, i) => {
	let [a, o] = i;
	if (o.selector === i1 && n) return o.children ? Object.assign(Object.assign({}, t), f1(e, o.children, n, !0)) : t;
	let s = n ? n.then((t) => {
		return t ? __(t, (n = o.selector, r ? "$ " + n : n), e) : null;
		var n;
	}) : __(o.selector, e);
	return t[a] = {
		element: s,
		children: f1(e, o.children, s),
		selector: new n1(s, e)
	}, t;
}, {}), p1 = (e, t) => {
	let n = Object.entries(t);
	for (let t of n) {
		if (t[0] === e) return t[1];
		{
			let n = p1(e, t[1].children);
			if (n) return n;
		}
	}
}, m1 = (e, t) => Object.keys(e).reduce((e, n) => {
	let r = p1(n, t);
	if (r) {
		let { children: t } = r, i = function(e, t) {
			var n = {};
			for (var r in e) Object.prototype.hasOwnProperty.call(e, r) && t.indexOf(r) < 0 && (n[r] = e[r]);
			if (e != null && typeof Object.getOwnPropertySymbols == "function") {
				var i = 0;
				for (r = Object.getOwnPropertySymbols(e); i < r.length; i++) t.indexOf(r[i]) < 0 && Object.prototype.propertyIsEnumerable.call(e, r[i]) && (n[r[i]] = e[r[i]]);
			}
			return n;
		}(r, ["children"]);
		e[n] = Object.assign({}, i);
	}
	return e;
}, {}), h1 = class {
	constructor() {
		this.delegate = document.createDocumentFragment();
	}
	addEventListener(...e) {
		this.delegate.addEventListener(...e);
	}
	dispatchEvent(...e) {
		return this.delegate.dispatchEvent(...e);
	}
	removeEventListener(...e) {
		return this.delegate.removeEventListener(...e);
	}
}, 
// src/helpers/raw-config.ts
g1 = new class extends h1 {
	constructor(e = {}) {
		super(), this._config = Object.assign(Object.assign({}, a1), e);
	}
	_dispatchEvent(e, t) {
		return r1(this, void 0, void 0, function* () {
			this.dispatchEvent(new CustomEvent(e, { detail: t }));
		});
	}
	_updateDialogElements() {
		return r1(this, arguments, void 0, function* (e = Z.HA_MORE_INFO_DIALOG_INFO) {
			let t = {
				[Z.HA_MORE_INFO_DIALOG_INFO]: c1.ON_MORE_INFO_DIALOG_OPEN,
				[Z.HA_DIALOG_MORE_INFO_HISTORY_AND_LOGBOOK]: c1.ON_HISTORY_AND_LOGBOOK_DIALOG_OPEN,
				[Z.HA_DIALOG_MORE_INFO_SETTINGS]: c1.ON_SETTINGS_DIALOG_OPEN
			};
			this._dialogTree = f1(this._config, d1, this._haRootElements.HOME_ASSISTANT.element);
			let n = m1(Z, this._dialogTree);
			this._haDialogElements = ((e, t) => [
				Z.HA_MORE_INFO_DIALOG,
				Z.HA_DIALOG,
				Z.HA_DIALOG_CONTENT,
				t
			].reduce((t, n) => (t[n] = e[n], t), {}))(n, e);
			let r = yield n.HA_DIALOG_CONTENT.element, i = yield n.HA_MORE_INFO_DIALOG.element;
			i && (this._dialogsChildrenObserver.disconnect(), this._dialogsChildrenObserver.observe(i.shadowRoot, { childList: !0 })), r && (this._dialogsContentObserver.disconnect(), this._dialogsContentObserver.observe(r, { childList: !0 })), this._dispatchEvent(t[e], this._haDialogElements);
		});
	}
	_updateRootElements() {
		this._homeAssistantRootTree = f1(this._config, l1), this._haRootElements = m1(o1, this._homeAssistantRootTree), this._haRootElements[o1.HOME_ASSISTANT].selector.$.element.then((e) => {
			this._dialogsObserver.disconnect(), this._dialogsObserver.observe(e, { childList: !0 });
		}), this._haRootElements[o1.PARTIAL_PANEL_RESOLVER].element.then((e) => {
			this._panelResolverObserver.disconnect(), e && this._panelResolverObserver.observe(e, {
				subtree: !0,
				childList: !0
			});
		}), this._dispatchEvent(c1.ON_LISTEN, this._haRootElements), this._dispatchEvent(c1.ON_PANEL_LOAD, this._haRootElements);
	}
	_updateLovelaceElements() {
		return r1(this, void 0, void 0, function* () {
			this._homeAssistantResolverTree = f1(this._config, u1, this._haRootElements[o1.HA_DRAWER].element), this._haResolverElements = m1(s1, this._homeAssistantResolverTree);
			let e = yield this._haResolverElements[s1.HA_PANEL_LOVELACE].element;
			yield this._haResolverElements[s1.HUI_ROOT].element, e && (this._lovelaceObserver.observe(e.shadowRoot, { childList: !0 }), this._dispatchEvent(c1.ON_LOVELACE_PANEL_LOAD, Object.assign(Object.assign({}, this._haRootElements), this._haResolverElements)));
		});
	}
	_watchDialogs(e) {
		e.forEach(({ addedNodes: e }) => {
			e.forEach((e) => {
				e instanceof Element && e.localName === Q.HA_MORE_INFO_DIALOG && this._updateDialogElements();
			});
		});
	}
	_watchDialogsChildren(e) {
		e.forEach(({ addedNodes: e }) => {
			e.forEach((e) => {
				let t = [`${Q.HA_DIALOG}`, `${Q.HA_ADAPTATIVE_DIALOG}`];
				e instanceof Element && t.includes(e.localName) && this._updateDialogElements();
			});
		});
	}
	_watchDialogsContent(e) {
		e.forEach(({ addedNodes: e }) => {
			e.forEach((e) => {
				let t = {
					[Q.HA_MORE_INFO_DIALOG_INFO]: Z.HA_MORE_INFO_DIALOG_INFO,
					[Q.HA_DIALOG_MORE_INFO_HISTORY_AND_LOGBOOK]: Z.HA_DIALOG_MORE_INFO_HISTORY_AND_LOGBOOK,
					[Q.HA_DIALOG_MORE_INFO_SETTINGS]: Z.HA_DIALOG_MORE_INFO_SETTINGS
				};
				if (e instanceof Element && e.localName) {
					if (e.localName === Q.DIV) {
						let n = e.querySelector(Q.FIRST_CHILD);
						if (n && n.localName in t) {
							let e = n.localName;
							this._updateDialogElements(t[e]);
						}
					} else if (e.localName in t) {
						let n = e.localName;
						this._updateDialogElements(t[n]);
					}
				}
			});
		});
	}
	_watchDashboards(e) {
		e.forEach(({ addedNodes: e }) => {
			e.forEach((e) => {
				this._dispatchEvent(c1.ON_PANEL_LOAD, this._haRootElements), e instanceof Element && e.localName === Q.HA_PANEL_LOVELACE && this._updateLovelaceElements();
			});
		});
	}
	_watchLovelace(e) {
		e.forEach(({ addedNodes: e }) => {
			e.forEach((e) => {
				e instanceof Element && e.localName === Q.HUI_ROOT && this._updateLovelaceElements();
			});
		});
	}
	listen() {
		this._watchDialogsBinded = this._watchDialogs.bind(this), this._watchDialogsChildrenBinded = this._watchDialogsChildren.bind(this), this._watchDialogsContentBinded = this._watchDialogsContent.bind(this), this._watchDashboardsBinded = this._watchDashboards.bind(this), this._watchLovelaceBinded = this._watchLovelace.bind(this), this._dialogsObserver = new MutationObserver(this._watchDialogsBinded), this._dialogsChildrenObserver = new MutationObserver(this._watchDialogsChildrenBinded), this._dialogsContentObserver = new MutationObserver(this._watchDialogsContentBinded), this._panelResolverObserver = new MutationObserver(this._watchDashboardsBinded), this._lovelaceObserver = new MutationObserver(this._watchLovelaceBinded), this._updateRootElements(), this._updateLovelaceElements();
	}
	addEventListener(e, t, n) {
		super.addEventListener(e, t, n);
	}
}(), _1 = {};
g1.addEventListener("onLovelacePanelLoad", ({ detail: e }) => {
	e.HUI_ROOT.element.then((e) => {
		let t = e?.lovelace;
		t?.config && (_1 = t.config["expander-card"] || {});
	}).catch(() => {
		_1 = {};
	}).finally(() => {
		document.body.dispatchEvent(new CustomEvent("expander-card-raw-config-updated", {
			detail: { rawConfig: _1 },
			bubbles: !0,
			composed: !0
		}));
	});
}), g1.listen();
var e0 = () => _1, 
// src/helpers/style-converter.ts
t0 = (e) => e ? typeof e == "string" ? e : Object.entries(e).map(([e, t]) => Array.isArray(t) ? `${e} {
${t.map((e) => {
	if (typeof e == "string") return `  ${e};`;
	let [t, n] = Object.entries(e)[0];
	return `  ${t}: ${n};`;
}).join("\n")}
}` : null).filter((e) => e !== null).join("\n") : null, 
// src/ExpanderCard.svelte
n0 = {
	gap: "0.0em",
	"expanded-gap": "0.6em",
	padding: "1em",
	clear: !1,
	"clear-children": !1,
	title: " ",
	"overlay-margin": "0.0em",
	"child-padding": "0.0em",
	"child-margin-top": "0.0em",
	"button-background": "transparent",
	"expander-card-background": "var(--ha-card-background,var(--card-background-color,#fff))",
	"header-color": "var(--primary-text-color,#fff)",
	"arrow-color": "var(--arrow-color,var(--primary-text-color,#fff))",
	"expander-card-display": "block",
	"title-card-clickable": !1,
	"min-width-expanded": 0,
	"max-width-expanded": 0,
	icon: "mdi:chevron-down",
	"icon-rotate-degree": "180deg",
	animation: !0,
	"auto-close": 0,
	"auto-close-reset-on-interaction": !1,
	"auto-close-pause-on-hover": !1,
	haptic: "light"
}, r0 = /* @__PURE__ */ rf("<ha-ripple></ha-ripple>"), i0 = /* @__PURE__ */ rf("<button aria-label=\"Toggle button\"><ha-icon></ha-icon> <!></button>"), a0 = /* @__PURE__ */ rf("<div id=\"id1\"><div id=\"id2\"><!></div> <!> <!></div>"), o0 = /* @__PURE__ */ rf("<button><div> </div> <ha-icon></ha-icon> <ha-ripple></ha-ripple></button>"), s0 = /* @__PURE__ */ rf("<div><div></div></div>"), c0 = /* @__PURE__ */ rf("<ha-card><!> <!> <!></ha-card>"), l0 = {
	hash: "svelte-1jqiztq",
	code: ".expander-card.svelte-1jqiztq {display:var(--expander-card-display,block);gap:var(--gap);padding:var(--padding);background:var(--card-background,#fff);-webkit-tap-highlight-color:transparent;}.expander-card.animation.svelte-1jqiztq {transition:gap 0.35s ease, background-color var(--background-animation-duration, 0) ease;}.children-wrapper.svelte-1jqiztq {display:flex;flex-direction:column;}.children-wrapper.animation.opening.svelte-1jqiztq,\n    .children-wrapper.animation.closing.svelte-1jqiztq {overflow:hidden;}.children-container.animation.svelte-1jqiztq {transition:padding 0.35s ease, gap 0.35s ease;}.children-container.svelte-1jqiztq {padding:var(--child-padding);display:var(--expander-card-display,block);gap:var(--gap);}.clear.svelte-1jqiztq {background:none !important;background-color:transparent !important;border-style:none !important;box-shadow:none !important;}.title-card-header.svelte-1jqiztq {display:flex;align-items:center;justify-content:space-between;flex-direction:row;position:relative;}.title-card-header.clickable.svelte-1jqiztq {cursor:pointer;border-style:none;border-radius:var(--ha-card-border-radius, var(--ha-border-radius-lg));}.title-card-header-overlay.svelte-1jqiztq {display:block;}.title-card-container.svelte-1jqiztq {width:100%;padding:var(--title-padding);}.header.svelte-1jqiztq {display:flex;flex-direction:row;align-items:center;padding:0.85em 0.85em;background:var(--button-background);border-style:none;border-radius:var(--ha-card-border-radius, var(--ha-border-radius-lg));width:var(--header-width,auto);color:var(--header-color,#fff);cursor:pointer;position:relative;font-family:var(--ha-font-family-body);font-size:var(--ha-font-size-m);}.header-overlay.svelte-1jqiztq {position:absolute;top:0;right:0;margin:var(--overlay-margin);height:var(--expander-card-overlay-height, auto);z-index:1;}.title-card-header-overlay.clickable.svelte-1jqiztq  > .header-overlay:where(.svelte-1jqiztq) {width:calc(100% - var(--overlay-margin) * 2);justify-content:flex-end;}.title-card-header-overlay.clickable.svelte-1jqiztq > .title-card-container:where(.svelte-1jqiztq) {width:calc(100% - var(--overlay-margin) * 2);}.title.svelte-1jqiztq {width:100%;text-align:left;}.ico.animation.svelte-1jqiztq {transition-property:transform;transition-duration:0.35s;}.ico.svelte-1jqiztq {color:var(--arrow-color,var(--primary-text-color,#fff));}.flipped.svelte-1jqiztq {transform:rotate(var(--icon-rotate-degree,180deg));}"
};
function u0(e, t) {
	et(t, !0), pp(e, l0);
	let n = lm(t, "hass", 7), r = lm(t, "preview", 7), i = lm(t, "config", 7, n0), a = /* @__PURE__ */ P(!1), o = /* @__PURE__ */ P(null), s = /* @__PURE__ */ P(J(!!q(() => r()))), c = /* @__PURE__ */ P(J(!!q(() => r()))), l = /* @__PURE__ */ P(J(q(() => r() || (ce(i()["show-button-users"]) ?? !0)))), u = /* @__PURE__ */ P("idle"), d = /* @__PURE__ */ P(null), f = /* @__PURE__ */ P(0), m = /* @__PURE__ */ P(0), h = /* @__PURE__ */ P(null), g = /* @__PURE__ */ P(null), _ = /* @__PURE__ */ P(null), v = /* @__PURE__ */ P(null), y = /* @__PURE__ */ P(null), b = /* @__PURE__ */ P(null), x = {}, S = {}, C = {}, w = /* @__PURE__ */ P(J({})), T = /* @__PURE__ */ P(J(e0())), E = /* @__PURE__ */ ht(() => {
		let e = K(w).style, t = i().style, n = null;
		return e === void 0 ? t && (n = t0(t)) : n = typeof e == "string" ? e : typeof e == "object" && e ? t0(e) : String(e), n ? `<style>${n}</style>` : null;
	}), ee = /* @__PURE__ */ ht(() => K(w).icon === void 0 ? i().icon : String(K(w).icon)), te = /* @__PURE__ */ ht(() => K(w).title === void 0 ? i().title : String(K(w).title)), O = /* @__PURE__ */ ht(() => K(w)["arrow-color"] === void 0 ? i()["arrow-color"] : String(K(w)["arrow-color"])), ne = q(() => i()["storage-id"]), re = "expander-open-" + ne;
	di(() => {
		if (K(w).expanded === void 0 || q(() => r() && K(T)["preview-expanded"] !== !1)) return;
		let e = !!K(w).expanded;
		queueMicrotask(() => {
			e !== K(s) && de(e);
		});
	}), di(() => {
		if (r() !== K(c) && r() !== void 0) {
			if (F(c, r(), !0), K(c) && K(T)["preview-expanded"] !== !1) pe(!0), F(l, !0);
			else if (F(l, ce(i()["show-button-users"]) ?? !0, !0), oe("expanded")) {
				let e = q(() => K(w).expanded);
				e !== void 0 && de(!!e);
			} else le();
		}
	});
	let ie = /* @__PURE__ */ ht(() => K(s) && !r() && K(u) !== "closing");
	di(() => {
		let e = (i()["auto-close"] ?? n0["auto-close"]) * 1e3;
		if (!Number.isFinite(e) || e <= 0 || e > 0x7fffffff) return;
		let t = K(h);
		if (!t || !K(ie)) return;
		let n = i()["auto-close-pause-on-hover"] === !0, r = i()["auto-close-reset-on-interaction"] === !0, a = n || r ? new AbortController() : null, o = n && matchMedia("(hover: hover)").matches && t.matches(":hover"), s, c = () => {
			clearTimeout(s), o || (s = setTimeout(() => {
				t.isConnected && K(ie) && de(!1);
			}, e));
		};
		if (c(), n && (t.addEventListener("pointerenter", (e) => {
			e.pointerType === "mouse" && (o = !0, clearTimeout(s));
		}, { signal: a?.signal }), t.addEventListener("pointerleave", (e) => {
			e.pointerType === "mouse" && (o = !1, c());
		}, { signal: a?.signal })), r) for (let e of [
			"pointerdown",
			"pointerup",
			"click",
			"input",
			"keydown",
			"wheel",
			"scroll"
		]) t.addEventListener(e, c, {
			capture: !0,
			passive: !0,
			signal: a?.signal
		});
		return () => {
			clearTimeout(s), a?.abort();
		};
	});
	let k = null;
	function ae() {
		k?.timer && clearTimeout(k.timer), k = null;
	}
	function A(e) {
		return ![
			N(),
			K(v),
			i()["outside-click-includes-title"] ? null : K(_)
		].some((t) => t && e.includes(t)) && !e.some((e) => e instanceof Element && (/(^|-)DIALOG(-|$)/.test(e.tagName) || ["dialog", "alertdialog"].includes(e.getAttribute("role") ?? "") || e.classList.contains("bubble-pop-up")) && !function(e) {
			let n = t.$$host;
			for (; n;) {
				if (n === e) return !0;
				n = n.parentNode ?? (n instanceof ShadowRoot ? n.host : null);
			}
			return !1;
		}(e));
	}
	di(() => {
		if (!K(s) || r() || K(u) === "closing" || !i()["close-on-outside-click"] || !N()) return;
		let e = (e) => {
			ae(), A(e.composedPath()) && (k = { pointerId: e.pointerId });
		}, t = (e) => {
			k && k.pointerId === e.pointerId && !k.timer && (A(e.composedPath()) ? k.timer = setTimeout(() => {
				k = null, de(!1);
			}, 0) : ae());
		}, n = (e) => {
			k?.pointerId === e.pointerId && ae();
		}, a = new AbortController(), o = {
			capture: !0,
			signal: a.signal
		};
		return document.addEventListener("pointerdown", e, o), document.addEventListener("pointerup", t, o), document.addEventListener("pointercancel", n, o), () => {
			a.abort(), ae();
		};
	});
	function oe(e) {
		let t = i().templates && Array.isArray(i().templates) ? i().templates.find((t) => t.template === e) : void 0;
		if (t && og(t.value_template)) return t;
	}
	function se(e) {
		if (!i()["expander-card-id"]) return;
		let t = {};
		t[i()["expander-card-id"]] = {
			property: "open",
			value: e
		}, document.dispatchEvent(new CustomEvent("expander-card", {
			detail: t,
			bubbles: !0,
			composed: !0
		}));
	}
	function ce(e) {
		if (e !== void 0) return n()?.user?.name !== void 0 && e.includes(n()?.user?.name);
	}
	function le() {
		if (!oe("expanded")) {
			if (ce(i()["start-expanded-users"])) fe(!0);
			else if (ne === void 0) ue();
			else try {
				let e = localStorage.getItem(re);
				if (e === null) {
					ue();
					return;
				}
				fe(e ? e === "true" : K(s));
			} catch (e) {
				console.error(e), fe(!1);
			}
		}
	}
	function ue() {
		i().expanded === void 0 ? fe(!1) : fe(i().expanded);
	}
	function de(e) {
		K(d) && (clearTimeout(K(d)), F(d, null));
		let t = e === void 0 ? !K(s) : e;
		i().animation ? (se(t), F(u, t ? "opening" : "closing", !0), t ? (pe(!0), F(d, setTimeout(() => {
			F(u, "idle"), F(d, null);
		}, 350), !0)) : F(d, setTimeout(() => {
			pe(!1), F(u, "idle"), F(d, null);
		}, 350), !0)) : fe(t);
	}
	function fe(e) {
		pe(e), se(e);
	}
	function pe(e) {
		if (F(s, e, !0), !r() && ne !== void 0) try {
			localStorage.setItem(re, K(s) ? "true" : "false");
		} catch (e) {
			console.error(e);
		}
		K(s) && K(f) === 0 && F(f, .35);
	}
	function me(e) {
		let t = e.detail?.rawConfig;
		t && JSON.stringify(t) !== JSON.stringify(K(T)) && F(T, t, !0);
	}
	function he(e) {
		let t = e.detail?.["expander-card"]?.data;
		if (t?.["expander-card-id"] && t["expander-card-id"] === i()["expander-card-id"]) {
			if (ae(), t.action === "open" && !K(s)) {
				de(!0);
				return;
			}
			if (t.action === "close" && K(s)) {
				de(!1);
				return;
			}
			t.action === "toggle" && de();
		}
	}
	function ge(e) {
		e.stopPropagation();
	}
	function j() {
		t.$$host.removeEventListener("card-updated", ge), document.body.removeEventListener("ll-custom", he), document.body.removeEventListener("expander-card-raw-config-updated", me), Object.entries(C).forEach(([e, t]) => {
			t.then((t) => {
				t(), delete C[e];
			}).catch(() => {});
		}), Object.entries(S).forEach(([e, t]) => {
			t.then((t) => {
				t(), delete S[e];
			}).catch(() => {});
		}), Object.entries(x).forEach(([e, t]) => {
			t(), delete x[e];
		});
	}
	let M = (e) => {
		i().haptic && i().haptic !== "none" && rh(e, i().haptic);
	}, _e, nt = !1, rt = 0, it = 0, at = (e) => {
		K(b) && (K(b).disabled = !0), _e = e.target, rt = e.touches[0].clientX, it = e.touches[0].clientY, nt = !1;
	}, ot = (e) => {
		let t = e.touches[0].clientX, n = e.touches[0].clientY;
		nt = Math.abs(t - rt) > 10 || Math.abs(n - it) > 10;
	}, st = () => {
		K(b) && (K(b).disabled = !1), _e = void 0, nt = !1;
	}, ct = () => {
		K(b) && (K(b).disabled = !1);
	}, lt = (e) => {
		!nt && _e === e.target && i()["title-card-clickable"] && (M(_e), de(), F(a, !0), F(o, window.setTimeout(() => {
			F(a, !1), F(o, null);
		}, 100), !0), K(b) && (K(b).startPressAnimation && K(b).startPressAnimation(), K(b).endPressAnimation && K(b).endPressAnimation(), K(b)._startPress && K(b)._startPress(), K(b)._endPress && K(b)._endPress())), _e = void 0, nt = !1;
	}, ut = (e) => {
		for (let t of Object.values(i().variables ?? {})) og(t.value_template) ? S[t.variable] = sg(e, (n) => {
			cg(e, t.variable, n);
		}, t.value_template, { config: i() }) : cg(e, t.variable, t.value_template);
	}, dt = (e) => {
		x["expander-card"] = function(e, t) {
			let n = lg.bind(null, e);
			return document.addEventListener(t, n), () => {
				document.removeEventListener(t, n);
			};
		}(e, "expander-card");
	}, ft = () => {
		if (!i().templates) return;
		let e = Object.values(i().variables || {}).reduce((e, t) => (e[t.variable] = void 0, e), {}), t = ag({
			config: i(),
			expanderCard: {}
		}, e);
		ut(t), dt(t), Object.values(i().templates || {}).forEach((e) => {
			og(e.value_template) ? C[e.template] = sg(t, (t) => {
				K(w)[e.template] = t;
			}, e.value_template, { config: i() }) : K(w)[e.template] = e.value_template;
		});
	};
	function N() {
		if (i()["title-card-clickable"] && !i()["title-card-button-overlay"] && K(g)) return K(g);
		if (K(y)) return K(y);
	}
	pf(() => {
		ft(), se(!1), function() {
			if (oe("expanded")) return;
			let e = i()["min-width-expanded"], t = i()["max-width-expanded"], n = document.body.offsetWidth;
			e && t ? i().expanded = n >= e && n <= t : e ? i().expanded = n >= e : t && (i().expanded = n <= t);
		}(), function() {
			if (r() && K(T)["preview-expanded"] !== !1) pe(!0);
			else if (oe("expanded")) {
				let e = q(() => K(w).expanded);
				fe(e !== void 0 && !!e);
			} else le();
		}(), t.$$host.addEventListener("card-updated", ge), document.body.addEventListener("ll-custom", he), document.body.addEventListener("expander-card-raw-config-updated", me);
		let e = N();
		return e && (e.addEventListener("touchstart", at, {
			passive: !0,
			capture: !0
		}), e.addEventListener("touchmove", ot, {
			passive: !0,
			capture: !0
		}), e.addEventListener("touchcancel", st, {
			passive: !0,
			capture: !0
		}), e.addEventListener("touchend", ct, {
			passive: !0,
			capture: !0
		}), e.addEventListener("touchend", lt, {
			passive: !1,
			capture: !1
		})), i()["title-card-clickable"] && i()["title-card-button-overlay"] && K(g) && new ResizeObserver(() => {
			if (K(y) && K(g) && K(h)) {
				let e = K(g).getBoundingClientRect();
				F(m, e.height - parseFloat(getComputedStyle(K(y)).marginTop) - parseFloat(getComputedStyle(K(y)).marginBottom) + parseFloat(getComputedStyle(K(h)).paddingTop) + parseFloat(getComputedStyle(K(h)).paddingBottom));
			}
		}).observe(K(g)), j;
	});
	let pt = (e) => {
		if (!K(a)) M(e.currentTarget), de();
		else return e.preventDefault(), e.stopImmediatePropagation(), F(a, !1), K(o) && (clearTimeout(K(o)), F(o, null)), !1;
	};
	var mt = {
		get hass() {
			return n();
		},
		set hass(e) {
			n(e), B();
		},
		get preview() {
			return r();
		},
		set preview(e) {
			r(e), B();
		},
		get config() {
			return i();
		},
		set config(e = n0) {
			i(e), B();
		}
	}, gt = c0(), _t = _c(gt), en = (e) => {
		var t = a0(), a = _c(t);
		nh(_c(a), {
			get hass() {
				return n();
			},
			get preview() {
				return r();
			},
			get config() {
				return i()["title-card"];
			},
			animation: !1,
			open: !0,
			animationState: "idle",
			get clearCardCss() {
				return i()["clear-children"];
			}
		}), D(a), sm(a, (e) => F(_, e), () => K(_));
		var o = nl(a, 2), c = (e) => {
			var t = i0(), n = _c(t);
			gi(() => rm(n, "icon", K(ee)));
			var r = nl(n, 2), a = (e) => {
				var t = r0();
				sm(t, (e) => F(b, e), () => K(b)), X(e, t);
			};
			mf(r, (e) => {
				(!i()["title-card-clickable"] || i()["title-card-button-overlay"]) && e(a);
			}), D(t), sm(t, (e) => F(y, e), () => K(y)), gi(() => {
				gp(t, `--overlay-margin:${i()["overlay-margin"] ?? ""}; --button-background:${i()["button-background"] ?? ""}; --header-color:${i()["header-color"] ?? ""};`), mp(t, 1, `header ${i()["title-card-button-overlay"] ? " header-overlay" : ""}${K(s) ? " open" : " close"}${i().animation ? " animation " + K(u) : ""}`, "svelte-1jqiztq"), gp(n, `--arrow-color:${K(O) ?? ""}`), mp(n, 1, `ico${K(s) && K(u) !== "closing" ? " flipped open" : " close"}${i().animation ? " animation " + K(u) : ""}`, "svelte-1jqiztq");
			}), md("click", t, function(...e) {
				(!i()["title-card-clickable"] || i()["title-card-button-overlay"] ? pt : null)?.apply(this, e);
			}), X(e, t);
		};
		mf(o, (e) => {
			K(l) && e(c);
		});
		var d = nl(o, 2), f = (e) => {
			var t = r0();
			sm(t, (e) => F(b, e), () => K(b)), X(e, t);
		};
		mf(d, (e) => {
			i()["title-card-clickable"] && !i()["title-card-button-overlay"] && e(f);
		}), D(t), sm(t, (e) => F(g, e), () => K(g)), gi(() => {
			mp(t, 1, `title-card-header${i()["title-card-button-overlay"] ? "-overlay" : ""}${K(s) ? " open" : " close"}${i().animation ? " animation " + K(u) : ""}${i()["title-card-clickable"] ? " clickable" : ""}`, "svelte-1jqiztq"), nm(t, "role", i()["title-card-clickable"] && !i()["title-card-button-overlay"] ? "button" : void 0), mp(a, 1, `title-card-container${K(s) ? " open" : " close"}${i().animation ? " animation " + K(u) : ""}`, "svelte-1jqiztq"), gp(a, `--title-padding:${(i()["title-card-padding"] ? i()["title-card-padding"] : "0px") ?? ""};`);
		}), md("click", t, function(...e) {
			(i()["title-card-clickable"] && !i()["title-card-button-overlay"] ? pt : null)?.apply(this, e);
		}), X(e, t);
	}, tn = (e) => {
		var t = af(), n = el(t), r = (e) => {
			var t = o0(), n = _c(t), r = tl(n, !0), a = nl(n, 2);
			gi(() => rm(a, "icon", K(ee))), sm(nl(a, 2), (e) => F(b, e), () => K(b)), D(t), sm(t, (e) => F(y, e), () => K(y)), gi(() => {
				mp(t, 1, `header${K(s) ? " open" : " close"}${i().animation ? " animation " + K(u) : ""}`, "svelte-1jqiztq"), gp(t, `--header-width:100%; --button-background:${i()["button-background"] ?? ""};--header-color:${i()["header-color"] ?? ""};`), mp(n, 1, `primary title${K(s) ? " open" : " close"}`, "svelte-1jqiztq"), function(e, t) {
					var n = t == null ? "" : typeof t == "object" ? `${t}` : t;
					n !== (e[p] ??= _l(e)) && (e[p] = n, e.nodeValue = `${n}`);
				}(r, K(te)), gp(a, `--arrow-color:${K(O) ?? ""}`), mp(a, 1, `ico${K(s) && K(u) !== "closing" ? " flipped open" : " close"}${i().animation ? " animation " + K(u) : ""}`, "svelte-1jqiztq");
			}), md("click", t, pt), X(e, t);
		};
		mf(n, (e) => {
			K(l) && e(r);
		}), X(e, t);
	};
	mf(_t, (e) => {
		i()["title-card"] ? e(en) : e(tn, -1);
	});
	var nn = nl(_t, 2), rn = (e) => {
		var t = s0(), a = _c(t);
		sp(a, 20, () => i().cards, (e) => e, (e, t) => {
			{
				let a = /* @__PURE__ */ ht(() => K(s) && r());
				nh(e, {
					get hass() {
						return n();
					},
					get preview() {
						return K(a);
					},
					get config() {
						return t;
					},
					get marginTop() {
						return i()["child-margin-top"];
					},
					get open() {
						return K(s);
					},
					get animation() {
						return i().animation;
					},
					get animationState() {
						return K(u);
					},
					get clearCardCss() {
						return i()["clear-children"];
					}
				});
			}
		}), D(a), sm(a, (e) => F(v, e), () => K(v)), D(t), gi(() => {
			mp(t, 1, `children-wrapper ${i().animation ? "animation " + K(u) : ""}${K(s) ? " open" : " close"}`, "svelte-1jqiztq"), gp(a, `--expander-card-display:${i()["expander-card-display"] ?? ""};
                --gap:${(K(s) && K(u) !== "closing" ? i()["expanded-gap"] : i().gap) ?? ""};
                --child-padding:${(K(s) && K(u) !== "closing" ? i()["child-padding"] : "0px") ?? ""};`), mp(a, 1, `children-container${K(s) ? " open" : " close"}${i().animation ? " animation " + K(u) : ""}`, "svelte-1jqiztq");
		}), X(e, t);
	};
	mf(nn, (e) => {
		i().cards && e(rn);
	});
	var an = nl(nn, 2), on = (e) => {
		var t = af();
		fp(el(t), () => K(E)), X(e, t);
	};
	return mf(an, (e) => {
		K(E) && e(on);
	}), D(gt), sm(gt, (e) => F(h, e), () => K(h)), gi(() => {
		mp(gt, 1, `expander-card${i().clear ? " clear" : ""}${K(s) ? " open" : " close"} ${K(u)}${i().animation ? " animation " + K(u) : ""}`, "svelte-1jqiztq"), gp(gt, `--expander-card-display:${i()["expander-card-display"] ?? ""};
     --gap:${(K(s) && K(u) !== "closing" ? i()["expanded-gap"] : i().gap) ?? ""}; --padding:${i().padding ?? ""};
     --expander-state:${K(s) ?? ""};
     --icon-rotate-degree:${i()["icon-rotate-degree"] ?? ""};
     --card-background:${(K(s) && K(u) !== "closing" && i()["expander-card-background-expanded"] ? i()["expander-card-background-expanded"] : i()["expander-card-background"]) ?? ""};
     --background-animation-duration:${K(f) ?? ""}s;
     --expander-card-overlay-height:${K(m) ? `${K(m)}px` : "auto"};
    `);
	}), X(e, gt), tt(mt);
}
(function(e) {
	for (var t = 0; t < e.length; t++) fd.add(e[t]);
	for (var n of pd) n(e);
})(["click"]), customElements.define("expander-card", pm(u0, {
	hass: {},
	preview: {},
	config: {}
}, [], [], { mode: "open" }, (e) => class extends e {
	config;
	static async getConfigElement() {
		return await sd(), document.createElement("expander-card-editor");
	}
	static getStubConfig() {
		return {
			type: "custom:expander-card",
			title: "Expander Card",
			cards: []
		};
	}
	setConfig(e = {}) {
		this.config = {
			...n0,
			...e
		};
	}
}));
// node_modules/.pnpm/@lit+reactive-element@2.1.2/node_modules/@lit/reactive-element/css-tag.js
var d0 = globalThis, f0 = d0.ShadowRoot && (d0.ShadyCSS === void 0 || d0.ShadyCSS.nativeShadow) && "adoptedStyleSheets" in Document.prototype && "replace" in CSSStyleSheet.prototype, p0 = Symbol(), m0 = /* @__PURE__ */ new WeakMap(), h0 = class {
	constructor(e, t, n) {
		if (this._$cssResult$ = !0, n !== p0) throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");
		this.cssText = e, this.t = t;
	}
	get styleSheet() {
		let e = this.o, t = this.t;
		if (f0 && e === void 0) {
			let n = t !== void 0 && t.length === 1;
			n && (e = m0.get(t)), e === void 0 && ((this.o = e = new CSSStyleSheet()).replaceSync(this.cssText), n && m0.set(t, e));
		}
		return e;
	}
	toString() {
		return this.cssText;
	}
}, g0 = (e) => new h0(typeof e == "string" ? e : e + "", void 0, p0), _0 = (e, ...t) => new h0(e.length === 1 ? e[0] : t.reduce((t, n, r) => t + ((e) => {
	if (!0 === e._$cssResult$) return e.cssText;
	if (typeof e == "number") return e;
	throw Error("Value passed to 'css' function must be a 'css' function result: " + e + ". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.");
})(n) + e[r + 1], e[0]), e, p0), ev = (e, t) => {
	if (f0) e.adoptedStyleSheets = t.map((e) => e instanceof CSSStyleSheet ? e : e.styleSheet);
	else for (let n of t) {
		let t = document.createElement("style"), r = d0.litNonce;
		r !== void 0 && t.setAttribute("nonce", r), t.textContent = n.cssText, e.appendChild(t);
	}
}, tv = f0 ? (e) => e : (e) => e instanceof CSSStyleSheet ? ((e) => {
	let t = "";
	for (let n of e.cssRules) t += n.cssText;
	return g0(t);
})(e) : e, 
// node_modules/.pnpm/@lit+reactive-element@2.1.2/node_modules/@lit/reactive-element/reactive-element.js
{ is: nv, defineProperty: rv, getOwnPropertyDescriptor: iv, getOwnPropertyNames: av, getOwnPropertySymbols: ov, getPrototypeOf: sv } = Object, cv = globalThis, lv = cv.trustedTypes, uv = lv ? lv.emptyScript : "", dv = cv.reactiveElementPolyfillSupport, fv = (e, t) => e, pv = {
	toAttribute(e, t) {
		switch (t) {
			case Boolean:
				e = e ? uv : null;
				break;
			case Object:
			case Array: e = e == null ? e : JSON.stringify(e);
		}
		return e;
	},
	fromAttribute(e, t) {
		let n = e;
		switch (t) {
			case Boolean:
				n = e !== null;
				break;
			case Number:
				n = e === null ? null : Number(e);
				break;
			case Object:
			case Array: try {
				n = JSON.parse(e);
			} catch {
				n = null;
			}
		}
		return n;
	}
}, mv = (e, t) => !nv(e, t), hv = {
	attribute: !0,
	type: String,
	converter: pv,
	reflect: !1,
	useDefault: !1,
	hasChanged: mv
};
Symbol.metadata ??= Symbol("metadata"), cv.litPropertyMetadata ??= /* @__PURE__ */ new WeakMap();
var gv = class extends HTMLElement {
	static addInitializer(e) {
		this._$Ei(), (this.l ??= []).push(e);
	}
	static get observedAttributes() {
		return this.finalize(), this._$Eh && [...this._$Eh.keys()];
	}
	static createProperty(e, t = hv) {
		if (t.state && (t.attribute = !1), this._$Ei(), this.prototype.hasOwnProperty(e) && ((t = Object.create(t)).wrapped = !0), this.elementProperties.set(e, t), !t.noAccessor) {
			let n = Symbol(), r = this.getPropertyDescriptor(e, n, t);
			r !== void 0 && rv(this.prototype, e, r);
		}
	}
	static getPropertyDescriptor(e, t, n) {
		let { get: r, set: i } = iv(this.prototype, e) ?? {
			get() {
				return this[t];
			},
			set(e) {
				this[t] = e;
			}
		};
		return {
			get: r,
			set(t) {
				let a = r?.call(this);
				i?.call(this, t), this.requestUpdate(e, a, n);
			},
			configurable: !0,
			enumerable: !0
		};
	}
	static getPropertyOptions(e) {
		return this.elementProperties.get(e) ?? hv;
	}
	static _$Ei() {
		if (this.hasOwnProperty(fv("elementProperties"))) return;
		let e = sv(this);
		e.finalize(), e.l !== void 0 && (this.l = [...e.l]), this.elementProperties = new Map(e.elementProperties);
	}
	static finalize() {
		if (this.hasOwnProperty(fv("finalized"))) return;
		if (this.finalized = !0, this._$Ei(), this.hasOwnProperty(fv("properties"))) {
			let e = this.properties, t = [...av(e), ...ov(e)];
			for (let n of t) this.createProperty(n, e[n]);
		}
		let e = this[Symbol.metadata];
		if (e !== null) {
			let t = litPropertyMetadata.get(e);
			if (t !== void 0) for (let [e, n] of t) this.elementProperties.set(e, n);
		}
		this._$Eh = /* @__PURE__ */ new Map();
		for (let [e, t] of this.elementProperties) {
			let n = this._$Eu(e, t);
			n !== void 0 && this._$Eh.set(n, e);
		}
		this.elementStyles = this.finalizeStyles(this.styles);
	}
	static finalizeStyles(e) {
		let t = [];
		if (Array.isArray(e)) {
			let n = new Set(e.flat(1 / 0).reverse());
			for (let e of n) t.unshift(tv(e));
		} else e !== void 0 && t.push(tv(e));
		return t;
	}
	static _$Eu(e, t) {
		let n = t.attribute;
		return !1 === n ? void 0 : typeof n == "string" ? n : typeof e == "string" ? e.toLowerCase() : void 0;
	}
	constructor() {
		super(), this._$Ep = void 0, this.isUpdatePending = !1, this.hasUpdated = !1, this._$Em = null, this._$Ev();
	}
	_$Ev() {
		this._$ES = new Promise((e) => this.enableUpdating = e), this._$AL = /* @__PURE__ */ new Map(), this._$E_(), this.requestUpdate(), this.constructor.l?.forEach((e) => e(this));
	}
	addController(e) {
		(this._$EO ??= /* @__PURE__ */ new Set()).add(e), this.renderRoot !== void 0 && this.isConnected && e.hostConnected?.();
	}
	removeController(e) {
		this._$EO?.delete(e);
	}
	_$E_() {
		let e = /* @__PURE__ */ new Map(), t = this.constructor.elementProperties;
		for (let n of t.keys()) this.hasOwnProperty(n) && (e.set(n, this[n]), delete this[n]);
		e.size > 0 && (this._$Ep = e);
	}
	createRenderRoot() {
		let e = this.shadowRoot ?? this.attachShadow(this.constructor.shadowRootOptions);
		return ev(e, this.constructor.elementStyles), e;
	}
	connectedCallback() {
		this.renderRoot ??= this.createRenderRoot(), this.enableUpdating(!0), this._$EO?.forEach((e) => e.hostConnected?.());
	}
	enableUpdating(e) {}
	disconnectedCallback() {
		this._$EO?.forEach((e) => e.hostDisconnected?.());
	}
	attributeChangedCallback(e, t, n) {
		this._$AK(e, n);
	}
	_$ET(e, t) {
		let n = this.constructor.elementProperties.get(e), r = this.constructor._$Eu(e, n);
		if (r !== void 0 && !0 === n.reflect) {
			let i = (n.converter?.toAttribute === void 0 ? pv : n.converter).toAttribute(t, n.type);
			this._$Em = e, i == null ? this.removeAttribute(r) : this.setAttribute(r, i), this._$Em = null;
		}
	}
	_$AK(e, t) {
		let n = this.constructor, r = n._$Eh.get(e);
		if (r !== void 0 && this._$Em !== r) {
			let e = n.getPropertyOptions(r), i = typeof e.converter == "function" ? { fromAttribute: e.converter } : e.converter?.fromAttribute === void 0 ? pv : e.converter;
			this._$Em = r;
			let a = i.fromAttribute(t, e.type);
			this[r] = a ?? this._$Ej?.get(r) ?? a, this._$Em = null;
		}
	}
	requestUpdate(e, t, n, r = !1, i) {
		if (e !== void 0) {
			let a = this.constructor;
			if (!1 === r && (i = this[e]), n ??= a.getPropertyOptions(e), !((n.hasChanged ?? mv)(i, t) || n.useDefault && n.reflect && i === this._$Ej?.get(e) && !this.hasAttribute(a._$Eu(e, n)))) return;
			this.C(e, t, n);
		}
		!1 === this.isUpdatePending && (this._$ES = this._$EP());
	}
	C(e, t, { useDefault: n, reflect: r, wrapped: i }, a) {
		n && !(this._$Ej ??= /* @__PURE__ */ new Map()).has(e) && (this._$Ej.set(e, a ?? t ?? this[e]), !0 !== i || a !== void 0) || (this._$AL.has(e) || (this.hasUpdated || n || (t = void 0), this._$AL.set(e, t)), !0 === r && this._$Em !== e && (this._$Eq ??= /* @__PURE__ */ new Set()).add(e));
	}
	async _$EP() {
		this.isUpdatePending = !0;
		try {
			await this._$ES;
		} catch (e) {
			Promise.reject(e);
		}
		let e = this.scheduleUpdate();
		return e != null && await e, !this.isUpdatePending;
	}
	scheduleUpdate() {
		return this.performUpdate();
	}
	performUpdate() {
		if (!this.isUpdatePending) return;
		if (!this.hasUpdated) {
			if (this.renderRoot ??= this.createRenderRoot(), this._$Ep) {
				for (let [e, t] of this._$Ep) this[e] = t;
				this._$Ep = void 0;
			}
			let e = this.constructor.elementProperties;
			if (e.size > 0) for (let [t, n] of e) {
				let { wrapped: e } = n, r = this[t];
				!0 !== e || this._$AL.has(t) || r === void 0 || this.C(t, void 0, n, r);
			}
		}
		let e = !1, t = this._$AL;
		try {
			(e = this.shouldUpdate(t)) ? (this.willUpdate(t), this._$EO?.forEach((e) => e.hostUpdate?.()), this.update(t)) : this._$EM();
		} catch (t) {
			throw e = !1, this._$EM(), t;
		}
		e && this._$AE(t);
	}
	willUpdate(e) {}
	_$AE(e) {
		this._$EO?.forEach((e) => e.hostUpdated?.()), this.hasUpdated || (this.hasUpdated = !0, this.firstUpdated(e)), this.updated(e);
	}
	_$EM() {
		this._$AL = /* @__PURE__ */ new Map(), this.isUpdatePending = !1;
	}
	get updateComplete() {
		return this.getUpdateComplete();
	}
	getUpdateComplete() {
		return this._$ES;
	}
	shouldUpdate(e) {
		return !0;
	}
	update(e) {
		this._$Eq &&= this._$Eq.forEach((e) => this._$ET(e, this[e])), this._$EM();
	}
	updated(e) {}
	firstUpdated(e) {}
};
gv.elementStyles = [], gv.shadowRootOptions = { mode: "open" }, gv[fv("elementProperties")] = /* @__PURE__ */ new Map(), gv[fv("finalized")] = /* @__PURE__ */ new Map(), dv?.({ ReactiveElement: gv }), (cv.reactiveElementVersions ??= []).push("2.1.2");
// node_modules/.pnpm/lit-html@3.3.3/node_modules/lit-html/lit-html.js
var _v = globalThis, ey = (e) => e, ty = _v.trustedTypes, ny = ty ? ty.createPolicy("lit-html", { createHTML: (e) => e }) : void 0, ry = "$lit$", iy = `lit$${Math.random().toFixed(9).slice(2)}$`, ay = "?" + iy, oy = `<${ay}>`, sy = document, cy = () => sy.createComment(""), ly = (e) => e === null || typeof e != "object" && typeof e != "function", uy = Array.isArray, dy = "[ 	\n\f\r]", fy = /<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g, py = /-->/g, my = />/g, hy = RegExp(`>|${dy}(?:([^\\s"'>=/]+)(${dy}*=${dy}*(?:[^ 	
\f\r"'\`<>=]|("|')|))|$)`, "g"), gy = /'/g, _y = /"/g, e2 = /^(?:script|style|textarea|title)$/i, t2 = ((e) => (t, ...n) => ({
	_$litType$: e,
	strings: t,
	values: n
}))(1), n2 = Symbol.for("lit-noChange"), $ = Symbol.for("lit-nothing"), r2 = /* @__PURE__ */ new WeakMap(), i2 = sy.createTreeWalker(sy, 129);
function a2(e, t) {
	if (!uy(e) || !e.hasOwnProperty("raw")) throw Error("invalid template strings array");
	return ny === void 0 ? t : ny.createHTML(t);
}
var o2 = (e, t) => {
	let n = e.length - 1, r = [], i, a = t === 2 ? "<svg>" : t === 3 ? "<math>" : "", o = fy;
	for (let t = 0; t < n; t++) {
		let n = e[t], s, c, l = -1, u = 0;
		for (; u < n.length && (o.lastIndex = u, (c = o.exec(n)) !== null);) u = o.lastIndex, o === fy ? c[1] === "!--" ? o = py : c[1] === void 0 ? c[2] === void 0 ? c[3] !== void 0 && (o = hy) : (e2.test(c[2]) && (i = RegExp("</" + c[2], "g")), o = hy) : o = my : o === hy ? c[0] === ">" ? (o = i ?? fy, l = -1) : c[1] === void 0 ? l = -2 : (l = o.lastIndex - c[2].length, s = c[1], o = c[3] === void 0 ? hy : c[3] === "\"" ? _y : gy) : o === _y || o === gy ? o = hy : o === py || o === my ? o = fy : (o = hy, i = void 0);
		let d = o === hy && e[t + 1].startsWith("/>") ? " " : "";
		a += o === fy ? n + oy : l >= 0 ? (r.push(s), n.slice(0, l) + ry + n.slice(l) + iy + d) : n + iy + (l === -2 ? t : d);
	}
	return [a2(e, a + (e[n] || "<?>") + (t === 2 ? "</svg>" : t === 3 ? "</math>" : "")), r];
}, s2 = class e {
	constructor({ strings: t, _$litType$: n }, r) {
		let i;
		this.parts = [];
		let a = 0, o = 0, s = t.length - 1, c = this.parts, [l, u] = o2(t, n);
		if (this.el = e.createElement(l, r), i2.currentNode = this.el.content, n === 2 || n === 3) {
			let e = this.el.content.firstChild;
			e.replaceWith(...e.childNodes);
		}
		for (; (i = i2.nextNode()) !== null && c.length < s;) {
			if (i.nodeType === 1) {
				if (i.hasAttributes()) for (let e of i.getAttributeNames()) if (e.endsWith(ry)) {
					let t = u[o++], n = i.getAttribute(e).split(iy), r = /([.?@])?(.*)/.exec(t);
					c.push({
						type: 1,
						index: a,
						name: r[2],
						strings: n,
						ctor: r[1] === "." ? f2 : r[1] === "?" ? p2 : r[1] === "@" ? m2 : d2
					}), i.removeAttribute(e);
				} else e.startsWith(iy) && (c.push({
					type: 6,
					index: a
				}), i.removeAttribute(e));
				if (e2.test(i.tagName)) {
					let e = i.textContent.split(iy), t = e.length - 1;
					if (t > 0) {
						i.textContent = ty ? ty.emptyScript : "";
						for (let n = 0; n < t; n++) i.append(e[n], cy()), i2.nextNode(), c.push({
							type: 2,
							index: ++a
						});
						i.append(e[t], cy());
					}
				}
			} else if (i.nodeType === 8) {
				if (i.data === ay) c.push({
					type: 2,
					index: a
				});
				else {
					let e = -1;
					for (; (e = i.data.indexOf(iy, e + 1)) !== -1;) c.push({
						type: 7,
						index: a
					}), e += iy.length - 1;
				}
			}
			a++;
		}
	}
	static createElement(e, t) {
		let n = sy.createElement("template");
		return n.innerHTML = e, n;
	}
};
function c2(e, t, n = e, r) {
	if (t === n2) return t;
	let i = r === void 0 ? n._$Cl : n._$Co?.[r], a = ly(t) ? void 0 : t._$litDirective$;
	return i?.constructor !== a && (i?._$AO?.(!1), a === void 0 ? i = void 0 : (i = new a(e))._$AT(e, n, r), r === void 0 ? n._$Cl = i : (n._$Co ??= [])[r] = i), i !== void 0 && (t = c2(e, i._$AS(e, t.values), i, r)), t;
}
var l2 = class {
	constructor(e, t) {
		this._$AV = [], this._$AN = void 0, this._$AD = e, this._$AM = t;
	}
	get parentNode() {
		return this._$AM.parentNode;
	}
	get _$AU() {
		return this._$AM._$AU;
	}
	u(e) {
		let { el: { content: t }, parts: n } = this._$AD, r = (e?.creationScope ?? sy).importNode(t, !0);
		i2.currentNode = r;
		let i = i2.nextNode(), a = 0, o = 0, s = n[0];
		for (; s !== void 0;) {
			if (a === s.index) {
				let t;
				s.type === 2 ? t = new u2(i, i.nextSibling, this, e) : s.type === 1 ? t = new s.ctor(i, s.name, s.strings, this, e) : s.type === 6 && (t = new h2(i, this, e)), this._$AV.push(t), s = n[++o];
			}
			a !== s?.index && (i = i2.nextNode(), a++);
		}
		return i2.currentNode = sy, r;
	}
	p(e) {
		let t = 0;
		for (let n of this._$AV) n !== void 0 && (n.strings === void 0 ? n._$AI(e[t]) : (n._$AI(e, n, t), t += n.strings.length - 2)), t++;
	}
}, u2 = class e {
	get _$AU() {
		return this._$AM?._$AU ?? this._$Cv;
	}
	constructor(e, t, n, r) {
		this.type = 2, this._$AH = $, this._$AN = void 0, this._$AA = e, this._$AB = t, this._$AM = n, this.options = r, this._$Cv = r?.isConnected ?? !0;
	}
	get parentNode() {
		let e = this._$AA.parentNode, t = this._$AM;
		return t !== void 0 && e?.nodeType === 11 && (e = t.parentNode), e;
	}
	get startNode() {
		return this._$AA;
	}
	get endNode() {
		return this._$AB;
	}
	_$AI(e, t = this) {
		e = c2(this, e, t), ly(e) ? e === $ || e == null || e === "" ? (this._$AH !== $ && this._$AR(), this._$AH = $) : e !== this._$AH && e !== n2 && this._(e) : e._$litType$ === void 0 ? e.nodeType === void 0 ? ((e) => uy(e) || typeof e?.[Symbol.iterator] == "function")(e) ? this.k(e) : this._(e) : this.T(e) : this.$(e);
	}
	O(e) {
		return this._$AA.parentNode.insertBefore(e, this._$AB);
	}
	T(e) {
		this._$AH !== e && (this._$AR(), this._$AH = this.O(e));
	}
	_(e) {
		this._$AH !== $ && ly(this._$AH) ? this._$AA.nextSibling.data = e : this.T(sy.createTextNode(e)), this._$AH = e;
	}
	$(e) {
		let { values: t, _$litType$: n } = e, r = typeof n == "number" ? this._$AC(e) : (n.el === void 0 && (n.el = s2.createElement(a2(n.h, n.h[0]), this.options)), n);
		if (this._$AH?._$AD === r) this._$AH.p(t);
		else {
			let e = new l2(r, this), n = e.u(this.options);
			e.p(t), this.T(n), this._$AH = e;
		}
	}
	_$AC(e) {
		let t = r2.get(e.strings);
		return t === void 0 && r2.set(e.strings, t = new s2(e)), t;
	}
	k(t) {
		uy(this._$AH) || (this._$AH = [], this._$AR());
		let n = this._$AH, r, i = 0;
		for (let a of t) i === n.length ? n.push(r = new e(this.O(cy()), this.O(cy()), this, this.options)) : r = n[i], r._$AI(a), i++;
		i < n.length && (this._$AR(r && r._$AB.nextSibling, i), n.length = i);
	}
	_$AR(e = this._$AA.nextSibling, t) {
		for (this._$AP?.(!1, !0, t); e !== this._$AB;) {
			let t = ey(e).nextSibling;
			ey(e).remove(), e = t;
		}
	}
	setConnected(e) {
		this._$AM === void 0 && (this._$Cv = e, this._$AP?.(e));
	}
}, d2 = class {
	get tagName() {
		return this.element.tagName;
	}
	get _$AU() {
		return this._$AM._$AU;
	}
	constructor(e, t, n, r, i) {
		this.type = 1, this._$AH = $, this._$AN = void 0, this.element = e, this.name = t, this._$AM = r, this.options = i, n.length > 2 || n[0] !== "" || n[1] !== "" ? (this._$AH = Array(n.length - 1).fill(/* @__PURE__ */ new String()), this.strings = n) : this._$AH = $;
	}
	_$AI(e, t = this, n, r) {
		let i = this.strings, a = !1;
		if (i === void 0) e = c2(this, e, t, 0), (a = !ly(e) || e !== this._$AH && e !== n2) && (this._$AH = e);
		else {
			let r = e, o, s;
			for (e = i[0], o = 0; o < i.length - 1; o++) (s = c2(this, r[n + o], t, o)) === n2 && (s = this._$AH[o]), a ||= !ly(s) || s !== this._$AH[o], s === $ ? e = $ : e !== $ && (e += (s ?? "") + i[o + 1]), this._$AH[o] = s;
		}
		a && !r && this.j(e);
	}
	j(e) {
		e === $ ? this.element.removeAttribute(this.name) : this.element.setAttribute(this.name, e ?? "");
	}
}, f2 = class extends d2 {
	constructor() {
		super(...arguments), this.type = 3;
	}
	j(e) {
		this.element[this.name] = e === $ ? void 0 : e;
	}
}, p2 = class extends d2 {
	constructor() {
		super(...arguments), this.type = 4;
	}
	j(e) {
		this.element.toggleAttribute(this.name, !!e && e !== $);
	}
}, m2 = class extends d2 {
	constructor(e, t, n, r, i) {
		super(e, t, n, r, i), this.type = 5;
	}
	_$AI(e, t = this) {
		if ((e = c2(this, e, t, 0) ?? $) === n2) return;
		let n = this._$AH, r = e === $ && n !== $ || e.capture !== n.capture || e.once !== n.once || e.passive !== n.passive, i = e !== $ && (n === $ || r);
		r && this.element.removeEventListener(this.name, this, n), i && this.element.addEventListener(this.name, this, e), this._$AH = e;
	}
	handleEvent(e) {
		typeof this._$AH == "function" ? this._$AH.call(this.options?.host ?? this.element, e) : this._$AH.handleEvent(e);
	}
}, h2 = class {
	constructor(e, t, n) {
		this.element = e, this.type = 6, this._$AN = void 0, this._$AM = t, this.options = n;
	}
	get _$AU() {
		return this._$AM._$AU;
	}
	_$AI(e) {
		c2(this, e);
	}
};
(0, _v.litHtmlPolyfillSupport)?.(s2, u2), (_v.litHtmlVersions ??= []).push("3.3.3");
var g2 = (e, t, n) => {
	let r = n?.renderBefore ?? t, i = r._$litPart$;
	if (i === void 0) {
		let e = n?.renderBefore ?? null;
		r._$litPart$ = i = new u2(t.insertBefore(cy(), e), e, void 0, n ?? {});
	}
	return i._$AI(e), i;
}, 
// node_modules/.pnpm/lit-element@4.2.2/node_modules/lit-element/lit-element.js
_2 = globalThis, e4 = class extends gv {
	constructor() {
		super(...arguments), this.renderOptions = { host: this }, this._$Do = void 0;
	}
	createRenderRoot() {
		let e = super.createRenderRoot();
		return this.renderOptions.renderBefore ??= e.firstChild, e;
	}
	update(e) {
		let t = this.render();
		this.hasUpdated || (this.renderOptions.isConnected = this.isConnected), super.update(e), this._$Do = g2(t, this.renderRoot, this.renderOptions);
	}
	connectedCallback() {
		super.connectedCallback(), this._$Do?.setConnected(!0);
	}
	disconnectedCallback() {
		super.disconnectedCallback(), this._$Do?.setConnected(!1);
	}
	render() {
		return n2;
	}
};
e4._$litElement$ = !0, e4.finalized = !0, _2.litElementHydrateSupport?.({ LitElement: e4 }), (0, _2.litElementPolyfillSupport)?.({ LitElement: e4 }), (_2.litElementVersions ??= []).push("4.2.2");
// node_modules/.pnpm/@lit+reactive-element@2.1.2/node_modules/@lit/reactive-element/decorators/property.js
var t4 = {
	attribute: !0,
	type: String,
	converter: pv,
	reflect: !1,
	hasChanged: mv
}, n4 = (e = t4, t, n) => {
	let { kind: r, metadata: i } = n, a = globalThis.litPropertyMetadata.get(i);
	if (a === void 0 && globalThis.litPropertyMetadata.set(i, a = /* @__PURE__ */ new Map()), r === "setter" && ((e = Object.create(e)).wrapped = !0), a.set(n.name, e), r === "accessor") {
		let { name: r } = n;
		return {
			set(n) {
				let i = t.get.call(this);
				t.set.call(this, n), this.requestUpdate(r, i, e, !0, n);
			},
			init(t) {
				return t !== void 0 && this.C(r, void 0, e, t), t;
			}
		};
	}
	if (r === "setter") {
		let { name: r } = n;
		return function(n) {
			let i = this[r];
			t.call(this, n), this.requestUpdate(r, i, e, !0, n);
		};
	}
	throw Error("Unsupported decorator location: " + r);
};
function r4(e) {
	return (t, n) => typeof n == "object" ? n4(e, t, n) : ((e, t, n) => {
		let r = t.hasOwnProperty(n);
		return t.constructor.createProperty(n, e), r ? Object.getOwnPropertyDescriptor(t, n) : void 0;
	})(e, t, n);
}
// node_modules/.pnpm/@lit+reactive-element@2.1.2/node_modules/@lit/reactive-element/decorators/state.js
function i4(e) {
	return r4({
		...e,
		state: !0,
		attribute: !1
	});
}
// node_modules/.pnpm/@lit+reactive-element@2.1.2/node_modules/@lit/reactive-element/decorators/base.js
var 
// src/helpers/ha-dialog-styles.ts
a4 = _0`
  ha-dialog,
  ha-adaptive-dialog {
    --mdc-dialog-min-width: 400px;
    --mdc-dialog-max-width: 600px;
    --mdc-dialog-max-width: min(600px, 95vw);
    --justify-action-buttons: space-between;
    --dialog-container-padding: var(--safe-area-inset-top, 0)
      var(--safe-area-inset-right, 0) var(--safe-area-inset-bottom, 0)
      var(--safe-area-inset-left, 0);
    --dialog-surface-padding: 0px;
  }

  ha-dialog .form,
  ha-adaptive-dialog .form {
    color: var(--primary-text-color);
  }

  a {
    color: var(--primary-color);
  }

  /* make dialog fullscreen on small screens */
  @media all and (max-width: 450px), all and (max-height: 500px) {
    ha-dialog,
    ha-adaptive-dialog {
      --mdc-dialog-min-width: 100vw;
      --mdc-dialog-max-width: 100vw;
      --mdc-dialog-min-height: 100vh;
      --mdc-dialog-min-height: 100svh;
      --mdc-dialog-max-height: 100vh;
      --mdc-dialog-max-height: 100svh;
      --dialog-container-padding: 0px;
      --dialog-surface-padding: var(--safe-area-inset-top, 0)
        var(--safe-area-inset-right, 0) var(--safe-area-inset-bottom, 0)
        var(--safe-area-inset-left, 0);
      --vertical-align-dialog: flex-end;
    }
    ha-dialog {
      --ha-dialog-border-radius: var(--ha-border-radius-square);
    }
  }
  .error {
    color: var(--error-color);
  }
`, o4 = _0`
  ha-dialog,
  ha-adaptive-dialog {
    /* Pin dialog to top so it doesn't jump when content changes size */
    --vertical-align-dialog: flex-start;
    --dialog-surface-margin-top: var(--ha-space-10);
    --mdc-dialog-max-height: calc(
      100vh - var(--dialog-surface-margin-top) - var(--ha-space-2) - var(
          --safe-area-inset-y,
          0px
        )
    );
    --mdc-dialog-max-height: calc(
      100svh - var(--dialog-surface-margin-top) - var(--ha-space-2) - var(
          --safe-area-inset-y,
          0px
        )
    );
    --ha-dialog-max-height: calc(
      100vh - var(--dialog-surface-margin-top) - var(--ha-space-2) - var(
          --safe-area-inset-y,
          0px
        )
    );
    --ha-dialog-max-height: calc(
      100svh - var(--dialog-surface-margin-top) - var(--ha-space-2) - var(
          --safe-area-inset-y,
          0px
        )
    );
  }

  @media all and (max-width: 450px), all and (max-height: 500px) {
    ha-dialog,
    ha-adaptive-dialog {
      /* When in fullscreen, dialog should be attached to top */
      --dialog-surface-margin-top: 0px;
      --mdc-dialog-min-height: 100vh;
      --mdc-dialog-min-height: 100svh;
      --mdc-dialog-max-height: 100vh;
      --mdc-dialog-max-height: 100svh;
      --ha-dialog-max-height: 100vh;
      --ha-dialog-max-height: 100svh;
    }
  }
`;
// \0@oxc-project+runtime@0.164.0/helpers/esm/decorate.js
function s4(e, t, n, r) {
	var i = arguments.length, a = i < 3 ? t : r === null ? r = Object.getOwnPropertyDescriptor(t, n) : r, o;
	if (typeof Reflect == "object" && typeof Reflect.decorate == "function") a = Reflect.decorate(e, t, n, r);
	else for (var s = e.length - 1; s >= 0; s--) (o = e[s]) && (a = (i < 3 ? o(a) : i > 3 ? o(t, n, a) : o(t, n)) || a);
	return i > 3 && a && Object.defineProperty(t, n, a), a;
}
// src/title-card/titleCardEditForm.ts
var c4 = "custom:", l4 = class extends e4 {
	constructor(...e) {
		super(...e), this.large = !1, this._config = {}, this._cardGUIMode = !0, this._cardGUIModeAvailable = !0, this._error = !1;
	}
	async showDialog(e) {
		this._params = e, this._config = e.config ?? {}, this.lovelace = e.lovelace, this.large = !1;
	}
	closeDialog() {
		return this._params = void 0, this._config = {}, this.dispatchEvent(new CustomEvent("dialog-closed", { detail: { dialog: this.localName } })), !0;
	}
	_submit() {
		this._params?.submit?.(this._config), this.closeDialog();
	}
	_cancel() {
		this._params?.cancel?.(), this.closeDialog();
	}
	_enlarge() {
		this.large = !this.large;
	}
	_ignoreKeydown(e) {
		e.stopPropagation();
	}
	render() {
		if (!this._params || !this.hass) return $;
		let e = !this._config.type || this._error || void 0, t = this._params.title ?? "";
		if (this._config.type) {
			let e;
			this._config.type.startsWith(c4) ? (e = ((e) => window.customCards?.find((t) => t.type === e))(this._config.type.replace(c4, ""))?.name, e?.toLowerCase().endsWith(" card") && (e = e.substring(0, e.length - 5))) : e = this.hass.localize(`ui.panel.lovelace.editor.card.${this._config.type}.name`), t = `${t} - ${this.hass.localize("ui.panel.lovelace.editor.edit_card.typed_header", { type: e })}`;
		}
		return t2`
        <ha-dialog
            open
            scrimClickAction
            escapeKeyAction
            @keydown=${this._ignoreKeydown.bind(this)}
            @closed=${this._cancel.bind(this)}
            .heading=${t}
            .width=${this.large ? "full" : "large"}
        >
            <ha-dialog-header slot="header">
                <ha-icon-button
                    slot="navigationIcon"
                    dialogAction="cancel"
                    .label=${this.hass.localize("ui.common.close")}
                >
                    <ha-icon .icon=${"mdi:close"}></ha-icon>
                </ha-icon-button>
                <span slot="title" @click=${this._enlarge.bind(this)}>${t}</span>
            </ha-dialog-header>
            ${this._renderCardEditor()}
            <ha-dialog-footer slot="footer">
                <div slot="primaryAction" @click=${this._submit.bind(this)}>
                    <ha-button
                        appearance="plain"
                        size="s"
                        @click=${this._cancel.bind(this)}
                        dialogInitialFocus
                    >
                        ${this._params.cancelText || this.hass.localize("ui.common.cancel")}
                    </ha-button>
                    <ha-button
                        size="s"
                        @click=${this._submit.bind(this)} 
                        disabled=${e ?? $}
                    >
                        ${this._params.submitText || this.hass.localize("ui.common.save")}
                    </ha-button>
                </div>
                ${this._renderCardEditorActions()}
            </ha-dialog-footer>
        </ha-dialog>
        `;
	}
	_toggleCardMode() {
		this._cardEditorEl?.toggleMode();
	}
	_deleteCard() {
		this._config = {};
	}
	_cardConfigChanged(e) {
		e.stopPropagation(), this._config = { ...e.detail.config }, this._error = e.detail.error, this._cardGUIModeAvailable = e.detail.guiModeAvailable;
	}
	_cardGUIModeChanged(e) {
		e.stopPropagation(), this._cardGUIMode = e.detail.guiMode, this._cardGUIModeAvailable = e.detail.guiModeAvailable;
	}
	_renderCardEditorActions() {
		if (!this._config.type) return $;
		let e = this.hass.localize(!this._cardEditorEl || this._cardGUIMode ? "ui.panel.lovelace.editor.edit_card.show_code_editor" : "ui.panel.lovelace.editor.edit_card.show_visual_editor");
		return t2`
            <div slot="secondaryAction">
                <ha-button
                appearance="plain"
                size="s"
                @click=${this._toggleCardMode.bind(this)}
                .disabled=${!this._cardGUIModeAvailable}
                >
                    ${e}
                </ha-button>
                <ha-button
                appearance="plain"
                size="s"
                @click=${this._deleteCard.bind(this)}
                >
                    Change card
                </ha-button>
            </div>
        `;
	}
	_renderCardEditor() {
		let e = this._error ? "blur" : "", t = this._error ? t2` <ha-spinner aria-label="Can't update card"></ha-spinner> ` : "";
		return t2`
        ${this._config.type ? t2`
            <div class="content">
                <div class="element-editor">
                    <hui-card-element-editor
                        .hass=${this.hass}
                        .lovelace=${this.lovelace}
                        .value=${this._config}
                        @config-changed=${this._cardConfigChanged.bind(this)}
                        @GUImode-changed=${this._cardGUIModeChanged.bind(this)}
                    ></hui-card-element-editor>
                </div>
                <div class="element-preview">
                    <hui-card
                        .hass=${this.hass}
                        .config=${this._config}
                        preview
                        class=${e}
                    ></hui-card>
                    ${t}
                </div>
            </div>
            ` : t2`
            <hui-card-picker
                .hass=${this.hass}
                .lovelace=${this.lovelace}
                @config-changed=${this._cardConfigChanged.bind(this)}
            ></hui-card-picker>
            `}
        `;
	}
	static {
		this.styles = [
			a4,
			o4,
			_0`
            :host {
                --code-mirror-max-height: calc(100vh - 176px);
            }

            ha-dialog {
                --dialog-z-index: 6;
                --dialog-content-padding: var(--ha-space-2);
            }

            .content {
                width: 100%;
                max-width: 100%;
            }

            @media all and (max-width: 450px), all and (max-height: 500px) {
            /* overrule the ha-style-dialog max-height on small screens */
                .content {
                    width: 100%;
                    max-width: 100%;
                }
            }

            @media all and (min-width: 451px) and (min-height: 501px) {
                :host([large]) .content {
                    max-width: none;
                }
            }

            .center {
                margin-left: auto;
                margin-right: auto;
            }

            .content {
                display: flex;
                flex-direction: column;
            }

            .content hui-card {
                display: block;
                padding: 4px;
                margin: 0 auto;
                max-width: 390px;
            }
            .content hui-section {
                display: block;
                padding: 4px;
                margin: 0 auto;
                max-width: var(--ha-view-sections-column-max-width, 500px);
            }
            .content .element-editor {
                margin: 0 10px;
            }

            @media (min-width: 1000px) {
                .content {
                    flex-direction: row;
                }
                .content > * {
                    flex-basis: 0;
                    flex-grow: 1;
                    flex-shrink: 1;
                    min-width: 0;
                }
                .content hui-card {
                    padding: 8px 10px;
                    margin: auto 0px;
                    max-width: 500px;
                }
                .content hui-section {
                    padding: 8px 10px;
                    margin: auto 0px;
                    max-width: var(--ha-view-sections-column-max-width, 500px);
                }
            }
            .hidden {
                display: none;
            }
            .element-editor {
                margin-bottom: 8px;
            }
            .blur {
                filter: blur(2px) grayscale(100%);
            }
            .element-preview {
                position: relative;
                height: max-content;
                background: var(--primary-background-color);
                padding: 4px;
                border-radius: var(--ha-border-radius-sm);
                position: sticky;
                top: 0;
            }
            .element-preview ha-spinner {
                top: calc(50% - 24px);
                left: calc(50% - 24px);
                position: absolute;
                z-index: 10;
            }
            hui-card {
                padding-top: 8px;
                margin-bottom: 4px;
                display: block;
                width: 100%;
                box-sizing: border-box;
            }

            [slot="primaryAction"] {
                gap: var(--ha-space-2);
                display: flex;
            }
            [slot="secondaryAction"] {
                gap: var(--ha-space-2);
                display: flex;
                margin-left: 0px;
                margin-right: auto;
                margin-inline-end: auto;
                margin-inline-start: initial;
            }
            [slot="navigationIcon"] {
                --ha-icon-display: block;
            }
        `
		];
	}
};
s4([r4({ attribute: !1 })], l4.prototype, "hass", void 0), s4([r4({
	type: Boolean,
	reflect: !0
})], l4.prototype, "large", void 0), s4([r4({ attribute: !1 })], l4.prototype, "lovelace", void 0), s4([i4()], l4.prototype, "_params", void 0), s4([i4()], l4.prototype, "_config", void 0), s4([i4()], l4.prototype, "_cardGUIMode", void 0), s4([i4()], l4.prototype, "_cardGUIModeAvailable", void 0), s4([i4()], l4.prototype, "_error", void 0), s4([(
// node_modules/.pnpm/@lit+reactive-element@2.1.2/node_modules/@lit/reactive-element/decorators/query.js
function(e, t) {
	return (t, n, r) => ((e, t, n) => (n.configurable = !0, n.enumerable = !0, Reflect.decorate && typeof t != "object" && Object.defineProperty(e, t, n), n))(t, n, { get() {
		return ((t) => t.renderRoot?.querySelector(e) ?? null)(this);
	} });
})("hui-card-element-editor")], l4.prototype, "_cardEditorEl", void 0), l4 = s4([((e) => (t, n) => {
	n === void 0 ? customElements.define(e, t) : n.addInitializer(() => {
		customElements.define(e, t);
	});
})("expander-card-title-card-edit-form")], l4), console.info("%c  Expander-Card \n%c Version 7.5.2", "color: orange; font-weight: bold; background: black", "color: white; font-weight: bold; background: dimgray"), window.customCards = window.customCards || [], window.customCards.push({
	type: "expander-card",
	name: "Expander Card",
	preview: !0,
	description: "Expander card"
}), customElements.get("expander-card-title-card-edit-form") || customElements.define("expander-card-title-card-edit-form", l4);
export { u0 as default };

//# sourceMappingURL=expander-card.js.map