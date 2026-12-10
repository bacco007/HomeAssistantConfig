var e = 1024, t = 2048, n = 4096, r = 8192, i = 32768, a = 1 << 25, o = 65536, s = 1 << 19, c = 1 << 20, l = 1 << 25, u = 1 << 21, d = 1 << 22, f = 1 << 23, p = 1 << 26, m = Symbol("$state"), h = Symbol("component"), g = Symbol("legacy props"), _ = Symbol("attributes"), v = Symbol("class"), y = Symbol("style"), b = Symbol("text");
new class extends Error {
	name = "StaleReactionError";
	message = "The reaction that called `getAbortSignal()` was re-run or destroyed";
}();
var x = !!globalThis.document?.contentType && /* @__PURE__ */ globalThis.document.contentType.includes("xml"), S = {}, C = Symbol("uninitialized"), ee = "http://www.w3.org/2000/svg", te = "http://www.w3.org/1998/Math/MathML";
function ne() {
	console.warn("https://svelte.dev/e/derived_inert");
}
function re(e) {
	console.warn("https://svelte.dev/e/hydration_mismatch");
}
function ie() {
	console.warn("https://svelte.dev/e/svelte_boundary_reset_noop");
}
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/hydration.js
var w = !1;
function T(e) {
	w = e;
}
var E;
function D(e) {
	if (e === null) throw re(), S;
	return E = e;
}
function ae() {
	return D(/* @__PURE__ */ Dr(E));
}
function oe(e) {
	if (w) {
		if (/* @__PURE__ */ Dr(E) !== null) throw re(), S;
		E = e;
	}
}
function se(e = !0) {
	for (var t = 0, n = E;;) {
		if (Br(n) === 8) {
			var r = Zr(n) ?? "";
			if (r === "]") {
				if (t === 0) return n;
				--t;
			} else (r === "[" || r === "[!" || r.startsWith("[?") || r[0] === "[" && !isNaN(Number(r.slice(1)))) && (t += 1);
		}
		var i = /* @__PURE__ */ Dr(n);
		e && qr(n), n = i;
	}
}
function ce(e) {
	if (!e || Br(e) !== 8) throw re(), S;
	return Zr(e) ?? "";
}
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/shared/utils.js
var le = Array.isArray, ue = Array.prototype.indexOf, de = Array.prototype.includes, fe = Array.from, pe = Object.keys, me = Object.defineProperty, he = Object.getOwnPropertyDescriptor, ge = Object.getOwnPropertyDescriptors, _e = Object.prototype, ve = Array.prototype, ye = Object.getPrototypeOf, be = Object.isExtensible, xe = () => {};
function Se(e) {
	for (var t = 0; t < e.length; t++) e[t]();
}
function Ce() {
	var e, t;
	return {
		promise: new Promise((n, r) => {
			e = n, t = r;
		}),
		resolve: e,
		reject: t
	};
}
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/error-handling.js
function we(e) {
	var t = z;
	if (t === null) return e;
	if (!(t.f & 32768) && !(t.f & 4)) throw e;
	Te(e, t);
}
function Te(e, t) {
	if (e === S) throw e;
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
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/shared/errors.js
function Ee(e) {
	throw Error("https://svelte.dev/e/lifecycle_outside_component");
}
function De(e, t, n) {
	throw Error("https://svelte.dev/e/each_key_duplicate");
}
function Oe(e) {
	throw Error("https://svelte.dev/e/effect_in_teardown");
}
function ke() {
	throw Error("https://svelte.dev/e/effect_in_unowned_derived");
}
function Ae(e) {
	throw Error("https://svelte.dev/e/effect_orphan");
}
function je() {
	throw Error("https://svelte.dev/e/effect_update_depth_exceeded");
}
function Me() {
	throw Error("https://svelte.dev/e/hydration_failed");
}
function Ne() {
	throw Error("https://svelte.dev/e/invalid_bundler_config");
}
function Pe(e) {
	throw Error("https://svelte.dev/e/props_invalid_value");
}
function Fe() {
	throw Error("https://svelte.dev/e/state_descriptors_fixed");
}
function Ie() {
	throw Error("https://svelte.dev/e/state_prototype_fixed");
}
function Le() {
	throw Error("https://svelte.dev/e/state_unsafe_mutation");
}
function Re() {
	throw Error("https://svelte.dev/e/svelte_boundary_reset_onerror");
}
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/context.js
var O = null;
function ze(e) {
	O = e;
}
function Be(e, t = !1, n) {
	O = {
		p: O,
		i: !1,
		c: null,
		e: null,
		s: e,
		x: null,
		r: z,
		l: null
	};
}
function Ve(e) {
	var t = O, n = t.e;
	if (n !== null) {
		t.e = null;
		for (var r of n) nn(r);
	}
	return e !== void 0 && (t.x = e), t.i = !0, O = t.p, He(e);
}
function He(e = {}) {
	return me(e, h, { value: !0 }), e;
}
function Ue() {
	return !0;
}
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/task.js
var We = [];
function Ge() {
	var e = We;
	We = [], Se(e);
}
function Ke(e) {
	if (We.length === 0 && !jt) {
		var t = We;
		queueMicrotask(() => {
			t === We && Ge();
		});
	}
	We.push(e);
}
function qe() {
	for (; We.length > 0;) Ge();
}
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/reactivity/equality.js
function Je(e) {
	return e === this.v;
}
function Ye(e, t) {
	return e == e ? e !== t || typeof e == "object" && !!e || typeof e == "function" : t == t;
}
function Xe(e) {
	return !Ye(e, this.v);
}
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/custom-renderer/state.js
var Ze = null;
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/reactivity/async.js
function Qe(e, t, n, r) {
	r(t.map(Ue() ? nt : at));
}
function $e(e) {
	for (; e.merged !== null;) e = e.merged;
	return e;
}
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/reactivity/status.js
var et = ~(t | n | e);
function k(e, t) {
	e.f = e.f & et | t;
}
function tt(t) {
	t.f & 512 || t.edges === null ? k(t, e) : k(t, n);
}
/*#__NO_SIDE_EFFECTS__*/
function nt(e) {
	var n = 2 | t;
	return z !== null && (z.f |= s), {
		ctx: O,
		deps: null,
		dv: null,
		edges: null,
		effects: null,
		equals: Je,
		f: n,
		fn: e,
		reactions: null,
		rv: 0,
		v: C,
		wv: 0,
		parent: z,
		ac: null
	};
}
var rt = Symbol("obsolete");
/*#__NO_SIDE_EFFECTS__*/
function it(e) {
	let t = /* @__PURE__ */ nt(e);
	return jn(t), t;
}
/*#__NO_SIDE_EFFECTS__*/
function at(e) {
	let t = /* @__PURE__ */ nt(e);
	return t.equals = Xe, t;
}
function ot(e) {
	var t = e.effects;
	if (t !== null) {
		e.effects = null;
		for (var n = 0; n < t.length; n += 1) L(t[n]);
	}
}
function st(e) {
	var t = z, n = e.parent;
	if (!Cn && n !== null && e.v !== C && n.f & 24576) return ne(), tt(e), e.v;
	kn(n);
	try {
		return ot(e), tr(e);
	} finally {
		kn(t);
	}
}
function ct(e) {
	var t = e;
	if (Yn(t)) {
		var n = F?.records, r = n?.get(t);
		r !== void 0 && Kn(r.deps, r.dv) ? (n.delete(t), cr(t, r)) : st(t);
	}
}
function lt(e) {
	var t = Ot, n = t.get(e);
	if (n !== void 0 || U !== null && !(e.f & 512) && (n = Hn(e), n !== void 0)) return n;
	var r = zn, i = F, a = P.get(e), o = a ?? e, s = a === void 0 ? (e.f & p) !== 0 : a.assigned, c = i.get_record(e);
	return s && !qn((c ?? e).deps, o.wv) ? n = o : c !== void 0 && Kn(c.deps, c.dv) ? n = c : a === void 0 && !s && e.dv !== null && Kn(e.deps, e.dv) ? n = e : (st(e), n = i.records?.get(e) ?? e), e.f & 512 ? t.set(e, n) : U !== null && Un(e, n, r), n;
}
function ut(e) {
	if (e.effects !== null) for (let t of e.effects) (t.teardown || t.f & 0x8000000) && (t.teardown?.(), t.fn !== null && (t.teardown = xe), pr(t), pn(t));
}
function dt(e) {
	if (e.effects !== null) for (let t of e.effects) t.teardown && t.fn !== null && mr(t);
}
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dev/tracing.js
var ft = /* @__PURE__ */ new Set(), pt = 0;
function mt(e, t) {
	return {
		f: 0,
		v: e,
		reactions: null,
		equals: Je,
		rv: 0,
		wv: 0
	};
}
/*#__NO_SIDE_EFFECTS__*/
function A(e, t) {
	let n = mt(e, t);
	return jn(n), n;
}
/*#__NO_SIDE_EFFECTS__*/
function ht(e, t = !1, n = !0) {
	let r = mt(e);
	return t || (r.equals = Xe), r;
}
function gt(e) {
	R !== null && (!Dn || R.f & 131072) && Ue() && R.f & 4325394 && (An === null || !An.has(e)) && Le();
}
function j(e, t, n = !1) {
	return gt(e), _t(e, t, n);
}
function _t(e, t, n = !1) {
	return vt(e, n ? K(t) : t, Nt);
}
function vt(e, t, n = null) {
	var r = e.equals(t) && !(e.f & 8388608), i = P?.get(e);
	if (!r || i !== void 0 && (i.e || !e.equals.call(i, t))) {
		var a = zt.ensure();
		(e.f & 67110914) == 2050 && st(e), a.capture(e, t, r, !1, n), Ue() && z !== null && z.f & 1024 && !(z.f & 96) && (H === null ? Nn([e]) : H.push(e));
	} else Cn && Dt(e);
	return t;
}
function yt() {
	Yt(bt);
}
function bt() {
	for (let e of ft) {
		e.f & 1024 && k(e, n);
		let t;
		try {
			t = Yn(e);
		} catch {
			t = !0;
		}
		t && mr(e);
	}
	ft.clear();
}
function xt(e) {
	_t(e, e.v + 1);
}
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/reactivity/batch.js
var St = null, Ct = null, M = null, wt = null, N = null;
function Tt(e) {
	N = e;
}
function Et(e) {
	var t = N = {
		reverted_values: new Map(N?.reverted_values),
		derived_cache: /* @__PURE__ */ new Map(),
		parent: N
	};
	for (let [n, r] of e ?? []) t.reverted_values.set(n, r);
	return t;
}
function Dt(e) {
	for (var t = N; t !== null; t = t.parent) t.reverted_values.delete(e), t.derived_cache.clear();
}
var P = null, Ot = null, F = null, kt = null, At = /* @__PURE__ */ new Set(), jt = !1, Mt = null, Nt = null, Pt = 0, Ft = null, It = 0, Lt = 1, Rt = null, zt = class r {
	id = Lt++;
	started = !1;
	linked = !0;
	prev = null;
	next = null;
	async_deriveds = /* @__PURE__ */ new Map();
	current = /* @__PURE__ */ new Map();
	previous = /* @__PURE__ */ new Map();
	records = null;
	folded = [];
	#e = /* @__PURE__ */ new Map();
	#t = /* @__PURE__ */ new Map();
	#n = /* @__PURE__ */ new Map();
	#r = [];
	#i = null;
	#a = /* @__PURE__ */ new Map();
	#o = [];
	#s = /* @__PURE__ */ new Set();
	#c = /* @__PURE__ */ new Set();
	is_fork = !1;
	merged = null;
	merge_requests = /* @__PURE__ */ new Set();
	#l = !1;
	constructor() {
		Ct === null ? St = Ct = this : (Ct.next = this, this.prev = Ct), Ct = this;
	}
	#u() {
		return !1;
	}
	#d(e) {
		return this.#s.has(e) || !!(e.f & 33554432) && !this.#c.has(e);
	}
	is_skipped(e) {
		for (var t = e; t !== null; t = t.parent) if (this.#d(t)) return !0;
		return !1;
	}
	is_blocked_by(e, t = null) {
		return !1;
	}
	is_boundary_ready(e) {
		return !0;
	}
	skip_effect(e) {
		this.#s.add(e), this.#c.delete(e);
	}
	unskip_effect(e) {
		(this.#s.delete(e) || !this.#c.has(e) && (e.f & 33554432 || this.folded.some((t) => t.#s.has(e)))) && this.revalidate_branch(e), this.#c.add(e);
	}
	unskip_new_effect(e) {
		this.#c.add(e);
	}
	revalidate_branch(e) {
		for (var t = e.first; t !== null; t = t.next) {
			var r = t.f;
			!(r & 24576) && !this.#d(t) && (!(r & 131168) && t.fn !== null && this.schedule(t, n), this.revalidate_branch(t));
		}
	}
	#f() {
		var t = [];
		for (let a of this.#o) if (!(a.f & 16384 || !(a.f & 6144))) {
			for (var n = a, r = !1; n.parent !== null;) {
				n = n.parent;
				var i = n.f;
				if (i & 96) {
					if (!(i & 1024)) {
						r = !0;
						break;
					}
					n.f ^= e;
				}
			}
			r || t.push(n);
		}
		return this.#o = [], t;
	}
	#p() {
		for (var e = this; e !== null;) e = e.#m();
	}
	#m() {
		if (M = wt = this, this.#r.length > 0) {
			for (let t of this.#r) {
				var e = this.#n.get(t) ?? 0;
				e <= 1 ? this.#n.delete(t) : this.#n.set(t, e - 1);
			}
			this.#r.length = 0;
		}
		if (N?.derived_cache.clear(), this.started = !0, Rt = this.id, this.#a.size > 0) {
			for (let [e, t] of this.#a) this.#S(e, t);
			this.#a.clear();
		}
		this.activate();
		for (var t = Mt = [], i = [], a = Nt = []; this.#o.length > 0;) {
			Pt++ > 1e3 && (this.#w(), Bt());
			for (let e of this.#f()) try {
				this.#h(e, t, i);
			} catch (t) {
				throw Xt(e, !0), this.#u() || this.discard(), t;
			}
			if (this.#o.length > 0) {
				for (let e of i) this.#o.push(e);
				for (let e of t) this.#o.push(e);
				i.length = 0, t.length = 0;
			}
		}
		if (M = null, a.length > 0) {
			var o = r.ensure();
			for (let e of a) e.f & 1024 || o.schedule(e, n);
		}
		if (Mt = null, Nt = null, this.merge_requests.size > 0) {
			let e = Array.from(this.merge_requests, $e).filter((e) => e !== this && e.linked && !e.is_fork).sort((e, t) => e.id - t.id);
			if (this.merge_requests.clear(), e.length > 0) {
				this.#b(i), this.#b(t);
				for (var s = this, c = e.length; c--;) {
					var l = e[c];
					l !== s && (l.#v(s), s = l);
				}
				return s;
			}
		}
		if (this.#u()) {
			this.#b(i), this.#b(t);
			for (let e of this.#s) Xt(e);
			return a.length > 0 ? M : null;
		}
		let u = this.#g();
		if (u) return this.#b(i), this.#b(t), u.#v(this), u;
		this.#C(!0), this.#x(this.#e);
		var d = Vt, f = Ht;
		try {
			Vt = !0, Kt(t, Kt(i));
		} finally {
			Vt = d, Ht = f;
		}
		this.#i?.resolve();
		var p = M;
		if (this.#n.size === 0 && (this.#o.length === 0 || p !== null) && this.#w(), p !== null && N !== null) for (let [e, t] of N.reverted_values) p.previous.get(e)?.wv !== t.wv && N.reverted_values.delete(e);
		return p;
	}
	#h(t, n, r) {
		t.f ^= e;
		for (var i = t.first; i !== null;) {
			var a = i.f, o = !!(a & 96);
			if (!(o && a & 1024 || a & 139264 || this.#d(i)) && i.fn !== null) {
				o ? i.f ^= e : a & 4 ? n.push(i) : Yn(i) && mr(i);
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
	#g() {
		for (var e = this.prev; e !== null; e = e.prev) if (!e.is_fork && this.#_(e)) return e;
		return null;
	}
	#_(e) {
		for (let t of this.current.keys()) if (e.current.has(t)) return !0;
		return !1;
	}
	#v(e) {
		for (let t of e.merge_requests) this.merge_requests.add(t);
		e.merge_requests.clear();
		for (let [t, n] of e.current) {
			if (!this.previous.has(t)) {
				let n = e.previous.get(t);
				n && this.previous.set(t, n);
			}
			this.current.set(t, n);
		}
		for (let [t, n] of e.async_deriveds) {
			let e = this.async_deriveds.get(t);
			e && e !== n && n.promise.then(e.resolve, e.reject), this.async_deriveds.set(t, n);
		}
		for (let [t, n] of e.records ?? []) t.f & 16 || (this.records?.get(t), (this.records ??= /* @__PURE__ */ new Map()).set(t, n), e.records?.delete(t));
		if (e.async_deriveds.clear(), e.#n.size > 0) {
			for (let [t, n] of e.#n) this.#n.set(t, (this.#n.get(t) ?? 0) + n);
			e.#n.clear();
		}
		if (e.#r.length > 0) {
			for (let t of e.#r) this.#r.push(t);
			e.#r.length = 0;
		}
		if (e.#a.size > 0) {
			for (let [t, n] of e.#a) this.#y(t, n);
			e.#a.clear();
		}
		let t = () => e.discard();
		this.oncommit(t), this.ondiscard(t), e.merged = this, e.#w();
	}
	#y(e, t) {
		(t === 2048 || this.#a.get(e) !== 2048) && this.#a.set(e, t);
	}
	#b(r) {
		for (var i = 0; i < r.length; i += 1) {
			var a = r[i], o = a.f & (t | n);
			o !== 0 && (this.#y(a, a.dv === null ? n : o), k(a, e));
		}
	}
	capture(e, n, r, i = !1, a = null) {
		var o = this.previous.get(e), s = qt(this, e);
		o === void 0 && (o = s?.previous.get(e), o !== void 0 || e.v === C && e.f & 4194306 || (o = {
			v: e.v,
			wv: e.wv,
			e: (e.f & f) !== 0,
			assigned: (e.f & p) !== 0
		}), o !== void 0 && this.previous.set(e, o)), Cn ? Dt(e) : o !== void 0 && (N?.reverted_values.set(e, o), N?.derived_cache.clear());
		var c = {
			v: n,
			wv: r ? e.wv : Wn(),
			e: i,
			assigned: !!(e.f & 2),
			async: (e.f & d) !== 0
		};
		this.current.set(e, c), Vt && (Ht ??= /* @__PURE__ */ new Set()).add(e), P?.set(e, c), r && Bn(), Ot?.delete(e), !this.is_fork && s !== null && s.previous.set(e, c), !this.is_fork && !r && s === null && Jt(e, c), r || (Ft = null, It = 0, this.mark(e, t, a), Ft = null, rn && ft.size > 0 && pt === 0 && yt());
	}
	deactivate() {
		M = wt = P = Ot = F = null;
	}
	flush() {
		var e = Et(this.previous);
		try {
			if (this.#p(), At.size > 0) for (let e of At) At.delete(e), e.linked && !e.#l && e.#p();
		} finally {
			Pt = 0, kt = null, Mt = null, Nt = null, N = e.parent, this.deactivate();
		}
	}
	discard() {
		this.#x(this.#t);
		for (let e of this.async_deriveds.values()) e.reject(rt);
		this.#w(), this.#i?.resolve();
	}
	commit_writes() {}
	increment(e) {}
	decrement(e) {}
	oncommit(e) {
		this.#e.set(e, Wt?.size ? Wt : null);
	}
	ondiscard(e) {
		this.#t.set(e, Wt?.size ? Wt : null);
	}
	#x(e) {
		G(() => {
			for (let [n, r] of e) if (r === null) n(this);
			else {
				var t = Et();
				for (let [e, n] of r) t.reverted_values.has(e) && t.reverted_values.set(e, n);
				try {
					n(this);
				} finally {
					N = t.parent;
				}
			}
		}), e.clear();
	}
	settled() {
		return (this.#i ??= Ce()).promise;
	}
	static ensure() {
		if (M === null) {
			let e = M = new r();
			wt === null && !jt && Ke(() => {
				e.started || e.flush();
			});
		}
		return M;
	}
	activate() {
		M = this, F = this, Rt !== this.id && (Rt = null), P = Ot = null;
	}
	get_record(e) {
		for (var t = this.records?.get(e), n = this.folded.length; t === void 0 && n--;) t = this.folded[n].records?.get(e);
		return t;
	}
	mark(e, r, i = null) {
		var a = e.reactions;
		if (a !== null) {
			var o = Ue(), s = a.length;
			if (It += s, It > 1e5 && Ft === null && (Ft = /* @__PURE__ */ new Set()), Ft !== null) {
				if (Ft.has(e)) return;
				Ft.add(e);
			}
			for (var c = 0; c < s; c++) {
				var l = a[c], u = l.f;
				if (o || l !== z) {
					var d = (u & t) === 0;
					if (rn && u & 131072) this.is_fork || (d && k(l, r), ft.add(l));
					else if (u & 2) {
						d && k(l, r);
						var f = l;
						Ot?.delete(f), this.mark(f, n, i);
					} else if (d) {
						var p = l;
						u & 16 && Ut !== null && (k(p, r), Ut.add(p)), i === null ? this.schedule(p, r) : (k(p, r), i.push(p));
					}
				}
			}
		}
	}
	schedule(e, t) {
		if (kt = e, F !== null && F !== this && e !== R) this.#y(e, e.f & 2097152 ? t : n);
		else {
			if (wt !== this && R === null) {
				if (this.prev !== null || this.next !== null || this.is_fork) {
					this.#y(e, n);
					return;
				}
				t = n;
			}
			this.#S(e, t);
		}
	}
	#S(e, t) {
		e.f & 2048 || k(e, t), this.#o.push(e);
	}
	#C(e = !1) {
		var t = this.records;
		if (t !== null) {
			this.records = null;
			for (let [r, i] of t) if (!(r.f & 16386)) {
				var n = !!(r.f & 4194304) && Qn(i) && !Qn(r);
				if (e && !n && (cr(r, i), r.f & 4194304)) for (let e = St; e !== null; e = e.next) e !== this && !e.records?.has(r) && e.async_deriveds.get(r)?.reject(rt);
				ur(r);
			}
		}
	}
	#w() {
		if (this.linked) {
			var e = this.prev, t = this.next;
			e === null ? St = t : e.next = t, t === null ? Ct = e : t.prev = e, this.linked = !1, this.#C();
		}
	}
};
function I(e) {
	var t = jt, n = F === M ? null : F;
	jt = !0;
	try {
		var r;
		for (e && (I(), r = e());;) {
			if (qe(), M === null) return r;
			M.flush();
		}
	} finally {
		jt = t, F = n;
	}
}
function Bt() {
	try {
		je();
	} catch (e) {
		Te(e, kt);
	}
}
var Vt = !1, Ht = null, Ut = null, Wt = null;
function Gt(e) {
	if ((e.f & 32772) != 4) return !1;
	for (var t = e.b; t !== null; t = t.parent) if (t.is_pending) return t.defer_effect(e), !0;
	return !1;
}
function Kt(e, t = null) {
	var n = e.length;
	if (n === 0) return t;
	for (var r = 0; r < n;) {
		var i = e[r++];
		if (!(i.f & 24576) && !M?.is_skipped(i) && !Gt(i) && Yn(i)) {
			Ut = /* @__PURE__ */ new Set();
			var a = Pn;
			if (mr(i), i.edges === null && i.first === null && i.nodes === null && i.teardown === null && i.ac === null && gn(i), Ut?.size > 0) {
				var o = N;
				t !== null && Et(t);
				var s = Wt;
				Wt = new Map(t);
				try {
					for (let e of Ut) {
						if (e.f & 24576 || M?.is_skipped(e)) continue;
						let t = [e], n = e.parent;
						for (; n !== null;) Ut.has(n) && (Ut.delete(n), t.push(n)), n = n.parent;
						for (let e = t.length - 1; e >= 0; e--) {
							let n = t[e];
							n.f & 24576 || M?.is_skipped(n) || mr(n);
						}
					}
				} finally {
					Wt = s, Ut?.clear(), N = o;
				}
			}
			if (Pn !== a && M !== null && Ht !== null) for (let e of Ht) {
				var c = M.current.get(e);
				c !== void 0 && c.wv > a && (t ??= /* @__PURE__ */ new Map()).set(e, c);
			}
		}
		Ht?.clear();
	}
	return Ut = null, t;
}
function qt(e, t) {
	for (var n = e.next; n !== null && (n.is_fork || !n.current.has(t));) n = n.next;
	return n;
}
function Jt(e, t) {
	Bn(), e.v = t.v, e.wv = t.wv, e.f = t.e ? e.f | f : e.f & ~f, e.f & 2 && (e.f |= p, tt(e));
}
function Yt(e) {
	var t = P, n = Ot, r = F;
	P = Ot = F = null;
	try {
		e();
	} finally {
		P = t, Ot = n, F = r;
	}
}
function Xt(t, n = !1) {
	if (!(!n && t.f & 32 && t.f & 1024)) {
		k(t, e);
		for (var r = t.first; r !== null;) Xt(r, n), r = r.next;
	}
}
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/reactivity/effects.js
function Zt(e) {
	z === null && (R === null && Ae(e), ke()), Cn && Oe(e);
}
function Qt(e, t) {
	var n = t.last;
	n === null ? t.last = t.first = e : (n.next = e, e.prev = n, t.last = e);
}
function $t(e, n) {
	var i = z;
	i !== null && i.f & 8192 && (e |= r);
	var a = {
		ctx: O,
		deps: null,
		dv: null,
		edges: null,
		nodes: null,
		f: e | t | 512,
		first: null,
		fn: n,
		last: null,
		next: null,
		parent: i,
		b: i && i.b,
		prev: null,
		teardown: null,
		wv: 0,
		ac: null,
		r: Ze
	}, s = a;
	if (e & 4) Mt === null ? zt.ensure().schedule(a, t) : Mt.push(a);
	else if (n !== null) {
		try {
			mr(a);
		} catch (e) {
			throw L(a), e;
		}
		s.edges === null && s.teardown === null && s.nodes === null && s.first === s.last && !(s.f & 524288) && (s = s.first, e & 16 && e & 65536 && s !== null && (s.f |= o));
	}
	if (s !== null && (s.parent = i, i !== null && Qt(s, i), R !== null && R.f & 2 && !(e & 64))) {
		var c = R;
		(c.effects ??= []).push(s);
	}
	return a;
}
function en() {
	return R !== null && !Dn;
}
function tn(e) {
	Zt("$effect");
	var t = z.f;
	if (!R && t & 32 && O !== null && !O.i) {
		var n = O;
		(n.e ??= []).push(e);
	} else return nn(e);
}
function nn(e) {
	return $t(4 | c, e);
}
var rn = !1;
function an(e) {
	zt.ensure();
	let t = $t(64 | s, e);
	return () => {
		L(t);
	};
}
function on(e) {
	zt.ensure();
	let t = $t(64 | s, e);
	return (e = {}) => new Promise((n) => {
		e.outro ? _n(t, () => {
			L(t), n(void 0);
		}) : (L(t), n(void 0));
	});
}
function sn(e) {
	return $t(4, e);
}
function cn(e, t = 0) {
	return $t(8 | t, e);
}
function ln(e, t = [], n = [], r = []) {
	Qe(r, t, n, (t) => {
		$t(8, () => {
			e(...t.map(W));
		});
	});
}
function un(e, t = 0) {
	return $t(16 | t, e);
}
function dn(e) {
	return $t(32 | s, e);
}
function fn(e) {
	var t = e.teardown;
	if (t !== null) {
		let n = Cn, r = wn, i = N, a = R;
		Tn(!0), On(null);
		try {
			t.call(null);
		} catch (t) {
			Te(t, e.parent);
		} finally {
			Tn(n, r), Tt(i), On(a);
		}
	}
}
function pn(e, t = !1) {
	var n = e.first;
	for (e.first = e.last = null; n !== null;) {
		var r = n.next;
		n.f & 64 ? n.parent = null : L(n, t), n = r;
	}
}
function mn(e) {
	for (var t = e.first; t !== null;) {
		var n = t.next;
		t.f & 32 || L(t), t = n;
	}
}
function L(e, t = !0) {
	var n = !1;
	try {
		(t || e.f & 262144) && e.nodes !== null && e.nodes.end !== null && (hn(e.nodes.start, e.nodes.end), n = !0), e.f |= a, pn(e, t && !n), pr(e);
		var r = e.nodes && e.nodes.t;
		if (r !== null) for (let e of r) e.stop();
		fn(e);
	} finally {}
	e.f ^= a, e.f |= 16384;
	var i = e.parent;
	i !== null && i.first !== null && gn(e), e.next = e.prev = e.teardown = e.ctx = e.deps = e.dv = e.edges = e.fn = e.nodes = e.ac = e.b = e.r = null;
}
function hn(e, t) {
	for (; e !== null;) {
		var n = e === t ? null : /* @__PURE__ */ Dr(e);
		qr(e), e = n;
	}
}
function gn(e) {
	var t = e.parent, n = e.prev, r = e.next;
	n !== null && (n.next = r), r !== null && (r.prev = n), t !== null && (t.first === e && (t.first = r), t.last === e && (t.last = n));
}
function _n(e, t, n = !0) {
	var r = [];
	e.f |= 256, vn(e, r, !0);
	var i = () => {
		n && L(e), t && t();
	}, a = r.length;
	if (a > 0) {
		var o = N, s = () => {
			if (!--a) {
				var e = N;
				try {
					o && (o.derived_cache.clear(), Tt(o)), i();
				} finally {
					o && Tt(e);
				}
			}
		};
		for (var c of r) c.out(s);
	} else i();
}
function vn(e, t, n) {
	if (!(e.f & 8192)) {
		e.f ^= r;
		var i = e.nodes && e.nodes.t;
		if (i !== null) for (let e of i) (e.is_global || n) && t.push(e);
		for (var a = e.first; a !== null;) {
			var o = a.next;
			if (!(a.f & 64)) {
				var s = !!(a.f & 65536) || !!(a.f & 32) && !!(e.f & 16);
				vn(a, t, s ? n : !1);
			}
			a = o;
		}
	}
}
function yn(e) {
	e.f &= -257, bn(e, !0);
}
function bn(e, t) {
	if (!(e.f & 256) && e.f & 8192) {
		e.f ^= r, e.f & 1024 || zt.ensure().schedule(e, n);
		for (var i = e.first; i !== null;) {
			var a = i.next, o = !!(i.f & 65536) || !!(i.f & 32);
			bn(i, o ? t : !1), i = a;
		}
		var s = e.nodes && e.nodes.t;
		if (s !== null) for (let e of s) (e.is_global || t) && e.in();
	}
}
function xn(e, t) {
	if (e.nodes) try {
		for (var n = e.nodes.start, r = e.nodes.end; n !== null;) {
			var i = n === r ? null : /* @__PURE__ */ Dr(n);
			Wr(t, n), n = i;
		}
	} finally {}
}
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/legacy.js
var Sn = null, Cn = !1, wn = 0;
function Tn(e, t = Pn) {
	Cn = e, wn = t;
}
var En = {
	v: void 0,
	wv: 0,
	e: !1,
	assigned: !1
}, R = null, Dn = !1;
function On(e) {
	R = e;
}
var z = null;
function kn(e) {
	z = e;
}
var An = null;
function jn(e) {
	R !== null && (R.f & 2097152 || R.f & 2) && (An ??= /* @__PURE__ */ new Set()).add(e);
}
var B = null, V = 0, Mn = null, H = null;
function Nn(e) {
	H = e;
}
var Pn = 1, Fn = 0, In = Fn;
function Ln(e) {
	In = e;
}
var Rn = 0, U = null, zn = 0;
function Bn() {
	Rn !== 0 && (U?.clear(), zn++);
}
function Vn() {
	Rn = 0, U = null;
}
function Hn(e) {
	if (U !== null) {
		var t = U.get(e);
		if (t && t.entry.wv === t.wv) return t.entry;
	}
}
function Un(e, t, n) {
	U !== null && n === zn && U.set(e, {
		entry: t,
		wv: t.wv
	});
}
function Wn(e = !1) {
	return e || Bn(), ++Pn;
}
function Gn(e) {
	return P === null ? (ct(e), e.wv) : e.f & 2 ? lt(e).wv : (P.get(e) ?? e).wv;
}
function Kn(e, t) {
	if (e !== null) {
		Rn !== 0 && P !== null && (Rn += t.length, Rn > 1e5 && (U ??= /* @__PURE__ */ new Map()));
		for (var n = 0; n < t.length; n++) if (Gn(e[n]) !== t[n]) return !1;
	}
	return !0;
}
function qn(e, t, n = null) {
	if (e !== null) for (var r = 0; r < e.length; r++) {
		var i = e[r];
		if (i.f & 2) {
			var a = i;
			if (P === null ? ct(i) : a = lt(i), a.wv > t) {
				if (a === i ? i.f & 67108864 : !("dv" in a)) return !0;
				if (n === null) n = /* @__PURE__ */ new Set();
				else if (n.has(a)) continue;
				if (qn(a.deps, t, n)) return !0;
				n.add(a);
			}
		} else if (Gn(i) > t) return !0;
	}
	return !1;
}
function Jn(e) {
	return !!(e.f & 4194320) && F?.get_record(e) || e;
}
function Yn(t) {
	var n = t.f;
	if (!(n & 6144)) return !1;
	if (n & 67108864) {
		if (qn(t.deps, t.wv)) return !0;
	} else if (n & 2048) return !0;
	else {
		var r = Jn(t), i = r.deps, a = r.dv;
		if (a === null) return !0;
		if (P === null) {
			var o = Rn !== 0, s = zn;
			if (o && (Rn += a.length, Rn > 1e5 && (U ??= /* @__PURE__ */ new Map(), !(n & 512) && U.get(t) === null))) return !1;
			for (var c = 0, l = a.length; c < l; c++) {
				var u = i[c];
				if (ct(u), u.wv !== a[c]) return !0;
			}
			o && (n & 514) == 2 && s === zn && U?.set(t, null);
		} else if (!Kn(i, a)) return !0;
	}
	return n & 512 && k(t, e), !1;
}
function Xn(e, r, i) {
	var a = e.reactions;
	if (a !== null && !(An !== null && An.has(e))) for (var o = 0; o < a.length; o++) {
		var s = a[o];
		if (s.f & 2) {
			var c = s;
			if (i ??= /* @__PURE__ */ new Set(), i.has(c)) continue;
			i.add(c), Xn(c, r, i);
		} else r === s && M.schedule(r, i === void 0 ? t : n);
	}
}
var Zn = null;
function Qn({ deps: e, dv: t }) {
	return t === null || t.some((t, n) => e[n].wv !== t);
}
function $n(e, t) {
	return e !== null && !e.is_fork && !t.is_fork && t.id < e.id && (P === null || t.previous.size === 0 || e.folded.includes(t));
}
function er(e) {
	return !(e & 4194304) && (e & 32784) != 32784 ? !1 : F !== null && F === M;
}
function tr(e) {
	var t = B, n = V, r = Mn, a = H, o = R, s = An, c = O, l = Dn, d = In, f = e.f;
	B = null, V = 0, Mn = null, H = null, R = f & 96 ? null : e, An = null, ze(e.ctx), Dn = !1, In = ++Fn;
	var p = Zn;
	Zn = null;
	try {
		e.f |= u;
		var m = (0, e.fn)();
		if (e.f |= i, nr(e, f, m, !1), Ue() && H !== null && !Dn && (B !== null || V > 0) && !(e.f & 6146)) for (var h = 0; h < H.length; h++) Xn(H[h], e);
		if (o !== null && o !== e) {
			if (Fn++, o.deps !== null) for (let e = 0; e < n; e += 1) o.deps[e].rv = Fn;
			if (t !== null) for (let e of t) e.rv = Fn;
			H !== null && (a === null ? a = H : a.push(...H));
		}
		return m;
	} catch (t) {
		var g = t;
		try {
			g = we(t);
		} finally {
			nr(e, f, g, g === t);
		}
		return g;
	} finally {
		Zn?.signal, e.f ^= u, B = t, V = n, Mn = r, H = a, R = o, An = s, ze(c), Dn = l, In = d, Zn = p;
	}
}
function nr(e, t, n, r) {
	var i = e.deps, a = V + (B === null ? 0 : B.length), o = e.dv;
	if (!(e.f & 16384)) {
		if (t & 2 && Cn) {
			for (var s = 0, c = 0; c < a; c++) {
				var l = c < V ? i[c] : B[c - V];
				s = Math.max(s, vr(l));
			}
			En = {
				v: n,
				wv: s,
				e: r,
				assigned: (t & p) !== 0
			};
		} else if (t & 2 && P === null && St !== null && St.next !== null && ar(e, t), B === null && P === null && o !== null && a === i?.length && e.edges === i && !(t & 4194320)) {
			for (var u = 0; u < a; u++) o[u] = i[u].wv;
			o.length !== a && (o.length = a), t & 2 && rr(e, n, r);
		} else ir(e, t, a, n, r);
	}
}
function rr(e, t, n) {
	var r = e.f & ~p;
	(n || r & 8388608 || !e.equals(t)) && (e.v = t, e.wv = Wn(!0), r = n ? r | f : r & ~f), e.f = r, tt(e);
}
function ir(e, t, n, r, i) {
	var a = er(t);
	if (P !== null && t & 2) {
		var o = P.get(e);
		o !== void 0 && o.wv !== e.wv && (a = !0);
	}
	var s = e.deps, c = s;
	(B !== null || V !== s?.length) && (c = V === 0 ? B : s.slice(0, V).concat(B ?? []));
	for (var l = !a && P === null && e.dv !== null ? e.dv : [], u = 0; u < n; u++) {
		var d = c[u];
		l[u] = or(d), P !== null && t & 2 && (l[u] !== d.wv || (d.f & 1026) == 2) && (a = !0);
	}
	l.length !== n && (l.length = n), !a && P !== null && t & 2 && ar(e, t);
	var f = a || lr(e), p = en() && !!(e.f & 512), m = e.edges;
	if (a && m !== null) {
		if (B !== null) {
			e.edges = m = m.slice();
			for (d of B) de.call(m, d) || (m.push(d), p && (d.reactions ??= []).push(e));
		}
	} else if (!f && m === s) {
		if (m !== null) for (u = V; u < m.length; u++) fr(e, m[u]);
		if (p && B !== null) for (d of B) (d.reactions ??= []).push(e);
		e.edges = c;
	} else {
		var h = new Set(c);
		if (f) for (var g = St; g !== null; g = g.next) for (d of g.records?.get(e)?.deps ?? []) h.add(d);
		var _ = f ? Array.from(h) : c;
		for (d of m ?? []) h.delete(d) || fr(e, d);
		if (p) for (d of h) (d.reactions ??= []).push(e);
		e.edges = _;
	}
	if (a) {
		var v = F;
		(v.records ??= /* @__PURE__ */ new Map()).set(e, t & 2 ? {
			deps: c,
			dv: l,
			v: r,
			e: i,
			wv: sr(e, v, r, i),
			ac: Zn
		} : {
			deps: c,
			dv: l,
			ac: Zn
		});
	} else e.deps = c, e.dv = l, t & 2 && (rr(e, r, i), F?.records?.delete(e));
}
function ar(e, t) {
	var n = e.dv;
	if (!(n === null || n.length === 0 || t & 67108864)) {
		for (var r, i = null, a = i !== null && M !== null && M.is_fork && !i.signal.aborted, o = St; o !== null; o = o.next) o !== F && !o.records?.has(e) && (i === null || a || $n(M, o)) && (r ??= {
			deps: e.deps,
			dv: n.slice(),
			v: e.v,
			wv: e.wv,
			e: (t & f) !== 0
		}, (o.records ??= /* @__PURE__ */ new Map()).set(e, r));
		a && r !== void 0 && (r.ac = i, e.ac = null);
	}
}
function or(e) {
	if (P === null) return e.wv;
	if (e.f & 2) {
		var t = Ot.get(e);
		return t === void 0 ? Mn?.get(e) ?? -1 : t.wv;
	}
	return (P.get(e) ?? e).wv;
}
function sr(e, t, n, r) {
	if (!r) {
		var i = t.get_record(e);
		if (i !== void 0 && !i.e && e.equals.call(i, n)) return i.wv;
		if (!(e.f & 8388608) && e.equals(n)) return e.wv;
	}
	return Wn(!0);
}
function cr(e, t) {
	if (e.deps = t.deps, e.dv = e.f & 2 ? t.dv.slice() : t.dv, e.f & 2) {
		var n = e;
		n.v = t.v, n.wv = t.wv, n.f = (t.e ? n.f | f : n.f & ~f) & ~p, tt(n);
	}
	e.ac = t.ac ?? null, t.ac = null;
}
function lr(e) {
	for (var t = St; t !== null; t = t.next) if (t.records?.has(e)) return !0;
	return !1;
}
function ur(e) {
	var t = e.edges, n = e.deps;
	if (!(t === n || lr(e))) {
		for (var r of t) n !== null && de.call(n, r) || fr(e, r);
		e.edges = n;
	}
}
function dr(e, t) {
	var n = e.reactions ??= [];
	de.call(n, t) || n.push(t);
}
function fr(e, t) {
	let n = t.reactions;
	if (n !== null) {
		var r = ue.call(n, e);
		if (r !== -1) {
			var i = n.length - 1;
			i === 0 ? n = t.reactions = null : (n[r] = n[i], n.pop());
		}
	}
	if (n === null && t.f & 2 && (B === null || !de.call(B, t))) {
		var a = t;
		a.f & 512 && (a.f ^= 512, Ot?.delete(a)), a.v !== C && tt(a), ut(a), pr(a);
	}
}
function pr(e) {
	var t = e.edges;
	if (t !== null) for (var n = 0; n < t.length; n++) fr(e, t[n]);
}
function mr(t) {
	var n = t.f;
	if (!(n & 16384)) {
		k(t, e);
		var r = z;
		z = t;
		try {
			n & 16777232 ? mn(t) : pn(t), fn(t);
			var i = tr(t);
			t.teardown = typeof i == "function" ? i : null, t.wv = Pn;
		} finally {
			z = r;
		}
	}
}
function W(e) {
	var t = e.f, n = !!(t & 2), r = !1;
	Sn?.add(e);
	var a = null;
	if (R !== null && !Dn && !(z !== null && z.f & 16384) && (An === null || !An.has(e))) {
		r = n && !(e.f & 512) && !!(R.f & 512);
		var o = R.deps;
		if (R.f & 2097152) e.rv < Fn && (e.rv = Fn, B === null && o !== null && o[V] === e ? V++ : B === null ? B = [e] : B.push(e));
		else {
			a = R;
			var s = R.edges;
			s !== null && de.call(s, e) || (R.edges = s === null ? [e] : [...s, e]), dr(e, R);
		}
	}
	if (Cn) {
		var c = _r(e);
		if (c !== void 0) {
			if (c.e) throw c.v;
			return c.v;
		}
	}
	var l;
	if (n) {
		var u = e, d = !(u.f & i);
		if (r && (u.f |= 512), !(t & 512) && !d && Rn === 0) {
			Rn = 1;
			try {
				P === null ? ct(u) : l = lt(u);
			} finally {
				Vn();
			}
		} else P === null ? ct(u) : l = lt(u);
		if (l !== void 0 && !(u.f & 512) && R !== null && !Dn && R.f & 2097152) {
			var f = (Mn ??= /* @__PURE__ */ new Map()).get(u);
			Mn.set(u, f === void 0 || f === l.wv ? l.wv : -1);
		}
		r && !d && (dt(u), gr(u));
	} else P !== null && (l = P.get(e));
	if (a !== null && hr(a, e, l === void 0 ? e.wv : l.wv), l !== void 0 && l !== e) {
		if (l.e) throw l.v;
		return l.v;
	}
	if (e.f & 8388608) throw e.v;
	return e.v;
}
function hr(e, t, n) {
	var r = Jn(e), i = r.deps;
	r.dv === null || i !== null && de.call(i, t) || (r.deps = i === null ? [t] : [...i, t], r.dv.push(n));
}
function gr(e) {
	if (e.f |= 512, e.edges !== null) for (let t of e.edges) dr(t, e), t.f & 2 && !(t.f & 512) && (dt(t), gr(t));
}
function _r(e) {
	var t = e.wv > wn ? void 0 : N?.reverted_values.get(e);
	if (!(e.f & 2)) return t;
	var n = e, r = (N ?? Et()).derived_cache, i = r.get(n);
	if (i !== void 0) return i;
	var a = t ?? P?.get(n), o = a === void 0 ? (n.f & p) !== 0 : a.assigned, s = a === void 0 && !o ? n.dv : null, c = n.deps ?? [], l = o || s !== null, u = s?.length ?? c.length;
	a ??= {
		v: n.v,
		wv: n.wv,
		e: (n.f & f) !== 0,
		assigned: (n.f & p) !== 0
	};
	for (var d = 0; l && d < u; d++) {
		var m = vr(c[d]);
		l = s === null ? m <= a.wv : m === s[d];
	}
	return l ? i = a : (st(n), i = En, a.wv < i.wv && !a.e && !i.e && n.equals.call(a, i.v) && (i.wv = a.wv)), r.set(n, i), i;
}
function vr(e) {
	return (_r(e) ?? P?.get(e) ?? e).wv;
}
function G(e) {
	var t = Dn;
	try {
		return Dn = !0, e();
	} finally {
		Dn = t;
	}
}
function yr(e) {
	return (P?.get(e) ?? e).v;
}
function br(e) {
	return ((Cn && e.wv <= wn ? N?.reverted_values.get(e) : void 0) ?? P?.get(e) ?? e).v;
}
function K(e) {
	if (typeof e != "object" || !e || m in e || h in e) return e;
	let t = ye(e);
	if (t !== _e && t !== ve) return e;
	var n = /* @__PURE__ */ new Map(), r = le(e), i = /* @__PURE__ */ A(0), a = null, o = In, s = (e) => {
		if (In === o) return e();
		var t = R, n = In;
		On(null), Ln(o);
		var r = e();
		return On(t), Ln(n), r;
	};
	r && n.set("length", /* @__PURE__ */ A(e.length, a));
	var c = (e, t) => s(() => {
		var e = t?.writable ? t.value : C, n = /* @__PURE__ */ A(e, a);
		try {
			n.v = K(e);
		} catch {}
		return n;
	});
	return new Proxy(e, {
		defineProperty(e, t, r) {
			"value" in r && r.configurable !== !1 && r.enumerable !== !1 && r.writable !== !1 || Fe(), gt(i);
			var o = n.get(t);
			return o === void 0 ? s(() => {
				var e = /* @__PURE__ */ A(r.value, a);
				return n.set(t, e), e;
			}) : _t(o, r.value, !0), !0;
		},
		deleteProperty(e, t) {
			gt(i);
			var r = n.get(t);
			return r === void 0 && t in e && (r = c(t, he(e, t)), n.set(t, r)), r !== void 0 && (_t(r, C), xt(i)), !0;
		},
		get(t, r, i) {
			if (r === m) return e;
			var o = n.get(r), c = r in t;
			if (o === void 0 && (!c || he(t, r)?.writable) && (o = s(() => /* @__PURE__ */ A(K(c ? t[r] : C), a)), n.set(r, o)), o !== void 0) {
				var l = W(o);
				return l === C ? void 0 : l;
			}
			return Reflect.get(t, r, i);
		},
		getOwnPropertyDescriptor(e, t) {
			this.has?.(e, t);
			var r = Reflect.getOwnPropertyDescriptor(e, t), i = n.get(t);
			if (i !== void 0) {
				var a = W(i);
				if (a === C) return;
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
		has(e, t) {
			if (t === m) return !0;
			var r = n.get(t), i = r === void 0 && Reflect.has(e, t);
			return r !== void 0 || (z !== null || R !== null) && (!i || he(e, t)?.writable) ? (r === void 0 && (r = s(() => /* @__PURE__ */ A(i ? K(e[t]) : C, a)), n.set(t, r)), W(r) !== C) : i;
		},
		set(e, t, a, o) {
			gt(i);
			var l = n.get(t), u = t in e;
			if (r && t === "length") for (var d = a; d < yr(l); d += 1) {
				var f = n.get(d + "");
				f === void 0 && d in e && (f = c(d + "", he(e, d)), n.set(d + "", f)), f !== void 0 && _t(f, C);
			}
			var p = he(e, t);
			if (l === void 0) (!u || p?.writable) && (l = c(t, p), _t(l, K(a)), n.set(t, l));
			else {
				u = yr(l) !== C;
				var m = s(() => K(a));
				_t(l, m);
			}
			if (p?.set && p.set.call(o, a), !u) {
				if (r && typeof t == "string") {
					var h = n.get("length"), g = Number(t);
					Number.isInteger(g) && g >= yr(h) && _t(h, g + 1);
				}
				xt(i);
			}
			return !0;
		},
		ownKeys(e) {
			W(i);
			var t = Reflect.ownKeys(e).filter((e) => {
				var t = n.get(e);
				return t === void 0 || br(t) !== C;
			});
			for (var [r, a] of n) br(a) !== C && !(r in e) && t.push(r);
			return t;
		},
		setPrototypeOf() {
			Ie();
		}
	});
}
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/operations.js
var xr, Sr = Ne, Cr = Ne;
function wr() {
	if (xr === void 0) {
		xr = window;
		var e = Element.prototype, t = Node.prototype, n = Text.prototype;
		Sr = he(t, "firstChild").get, Cr = he(t, "nextSibling").get, be(e) && (e[v] = void 0, e[_] = null, e[y] = void 0, e.__e = void 0), be(n) && (n[b] = void 0);
	}
}
function Tr() {
	return document.createTextNode("");
}
function Er() {
	return document.createTextNode("");
}
/*@__NO_SIDE_EFFECTS__*/
function q(e) {
	return Sr.call(e);
}
/*@__NO_SIDE_EFFECTS__*/
function Dr(e) {
	return Cr.call(e);
}
function Or(e, t) {
	if (!w) return /* @__PURE__ */ q(e);
	var n = /* @__PURE__ */ q(E);
	if (n === null) n = Wr(E, Tr());
	else if (t && Br(n) !== 3) {
		var r = Tr();
		return Gr(n, r), D(r), r;
	}
	return t && Rr(n), D(n), n;
}
function kr(e, t = !1) {
	if (!w) {
		var n = /* @__PURE__ */ q(e);
		return zr(n) && Zr(n) === "" ? /* @__PURE__ */ Dr(n) : n;
	}
	if (t) {
		if (Br(E) !== 3) {
			var r = Tr();
			return E && Gr(E, r), D(r), r;
		}
		Rr(E);
	}
	return E;
}
function Ar(e, t = !1) {
	if (!w) return /* @__PURE__ */ q(e);
	var n = Or(e, t);
	return oe(e), n;
}
function jr(e, t = 1, n = !1) {
	let r = w ? E : e;
	for (var i; t--;) i = r, r = /* @__PURE__ */ Dr(r);
	if (!w) return r;
	if (n) {
		if (Br(r) !== 3) {
			var a = Tr();
			return r === null ? i && Kr(i, a) : Gr(r, a), D(a), a;
		}
		Rr(r);
	}
	return D(r), r;
}
function Mr(e) {
	e.textContent = "";
}
function Nr() {
	return Wt !== null && !!(z.f & i);
}
function Pr(e, t, n) {
	return t == null || t === "http://www.w3.org/1999/xhtml" ? n ? document.createElement(e, { is: n }) : document.createElement(e) : n ? document.createElementNS(t, e, { is: n }) : document.createElementNS(t, e);
}
function Fr() {
	return document.createDocumentFragment();
}
function Ir(e = "") {
	return document.createComment(e);
}
function Lr(e, t, n = "") {
	if (t.startsWith("xlink:")) e.setAttributeNS("http://www.w3.org/1999/xlink", t, n);
	else return e.setAttribute(t, n);
}
function Rr(e) {
	if (e.nodeValue.length < 65536) return;
	let t = e.nextSibling;
	for (; t !== null && Br(t) === 3;) t.remove(), e.nodeValue += t.nodeValue, t = e.nextSibling;
}
function zr(e) {
	return e instanceof Comment;
}
function Br(e) {
	if (e != null) return e.nodeType;
}
function Vr(e) {
	return e.nodeName;
}
function Hr(e) {
	return e.lastChild;
}
function Ur(e) {
	return e.parentNode;
}
function Wr(e, t) {
	return e.appendChild(t);
}
function Gr(e, t) {
	e.before(t);
}
function Kr(e, t) {
	e.after(t);
}
function qr(e) {
	e.remove();
}
function Jr(e, t) {
	return e.removeChild(t);
}
function Yr(e, t) {
	e.textContent = t;
}
function Xr(e, t) {
	e.nodeValue = t;
}
function Zr(e) {
	return e.nodeValue;
}
function Qr(e, t) {
	return e.getAttribute(t);
}
function $r(e, t) {
	e.removeAttribute(t);
}
function ei(e, t) {
	e.innerHTML = t;
}
function ti(e, t) {
	return document.importNode(e, t);
}
function ni(e, t, n, r) {
	e.style.setProperty(t, n, r);
}
function ri(e, t) {
	e.style.removeProperty(t);
}
function ii(e, t) {
	e.style.cssText = t;
}
function ai(e, t, n) {
	e.classList.toggle(t, n);
}
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/disclose-version.js
wr(), typeof window < "u" && ((globalThis.__svelte ??= {}).v ??= /* @__PURE__ */ new Set()).add("5");
// src/editortype.ts
var oi = {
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
}, si = [
	"expanded",
	"icon",
	"arrow-color",
	"title",
	"style"
], ci = /* @__PURE__ */ function(e) {
	return e.CSS = "css", e.Object = "object", e;
}({}), li = {
	name: "style",
	label: "CSS text",
	selector: { text: { multiline: !0 } }
}, ui = {
	name: "style",
	label: "CSS structured object",
	selector: { object: {} }
}, di = { icon: {} }, fi = { text: {} }, pi = { boolean: {} }, mi = (e) => ({ number: { unit_of_measurement: e } }), hi = (e, t) => ({
	name: e,
	label: t,
	selector: di
}), J = (e, t) => ({
	name: e,
	label: t,
	selector: fi
}), gi = (e, t) => ({
	name: e,
	label: t,
	selector: pi
}), _i = (e, t, n) => ({
	name: e,
	label: t,
	selector: mi(n)
}), vi = [{
	type: "expandable",
	label: "Expander Card Settings",
	icon: "mdi:arrow-down-bold-box-outline",
	schema: [
		{ ...J("title", "Title") },
		{ ...hi("icon", "Icon") },
		{
			type: "expandable",
			label: "Expander control",
			icon: "mdi:cog-outline",
			schema: [{
				type: "grid",
				schema: [
					{ ...gi("expanded", "Start expanded") },
					{ ...gi("animation", "Enable animation") },
					{ ..._i("auto-close", "Auto-close delay (0 disables)", "s") },
					{ ...gi("auto-close-reset-on-interaction", "Restart auto-close timer on interaction") },
					{ ...gi("auto-close-pause-on-hover", "Pause auto-close while the mouse is over the card") },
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
					{ ..._i("min-width-expanded", "Min width expanded", "px") },
					{ ..._i("max-width-expanded", "Max width expanded", "px") },
					{ ...J("storage-id", "Storage ID") },
					{ ...J("expander-card-id", "Expander card ID") }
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
					{ ...J("arrow-color", "Icon color") },
					{ ...J("icon-rotate-degree", "Icon rotate degree") },
					{ ...J("header-color", "Header color") },
					{ ...J("button-background", "Button background color") },
					{ ...J("expander-card-background", "Background") },
					{ ...J("expander-card-background-expanded", "Background when expanded") },
					{ ...J("expander-card-display", "Expander card display") },
					{ ...gi("clear", "Clear border and background") },
					{ ...J("gap", "Gap") },
					{ ...J("padding", "Padding") }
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
					{ ...J("expanded-gap", "Card gap") },
					{ ...J("child-padding", "Card padding") },
					{ ...J("child-margin-top", "Card margin top") },
					{ ...gi("clear-children", "Clear card border and background") }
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
					{ ...gi("title-card-clickable", "Make title card clickable to expand/collapse") },
					{ ...gi("title-card-button-overlay", "Overlay expand button on title card") },
					{ ...J("overlay-margin", "Overlay margin") },
					{ ...J("title-card-padding", "Title card padding") }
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
}], yi = (e, t) => new Promise((n) => {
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
}), bi = window, xi = bi.cardHelpers, Si = new Promise((e) => {
	xi && e(), bi.loadCardHelpers && bi.loadCardHelpers().then((t) => {
		xi = t, bi.cardHelpers = xi, e();
	});
});
async function Ci() {
	let e = document.querySelector("home-assistant")?.hass;
	if (e) return (await e.callWS({ type: "config/auth/list" })).filter((e) => !e.system_generated).map((e) => e.name);
}
var wi = async () => {
	let e = await Si.then(() => xi.createCardElement({
		type: "vertical-stack",
		cards: []
	})), t = await customElements.whenDefined("hui-vertical-stack-card").then(() => e.constructor.getConfigElement()), n = await Ci();
	return class extends t.constructor {
		constructor() {
			super(), this.showDialogCallback = (e) => {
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
					await yi(this, t);
				}));
			}, this._computeLabelCallback = (e) => e.label ?? e.name ?? "", this._valueChanged = (e) => {
				let t = e.detail.value, n = Object.entries(oi);
				for (let [e, r] of n) typeof r == "object" && Array.isArray(r) && Array.isArray(t[e]) ? JSON.stringify(t[e]) === JSON.stringify(r) && delete t[e] : t[e] === r && delete t[e];
				this._config = t, this.dispatchEvent(new CustomEvent("config-changed", { detail: { config: this._config } }));
			}, this._users = n;
		}
		setConfig(e) {
			this._config = e;
		}
		get _schema() {
			let e = JSON.stringify(vi), t = this._users.map((e) => e.replace(/\\/g, "\\\\").replace(/"/g, "\\\"")).join("\",\""), n = e.replace(/\[\[users\]\]/g, t);
			n = n.replace(/\[\[templates\]\]/g, si.filter((e) => !this._config.templates?.some((t) => t.template === e)).join("\",\""));
			let r = (this._config.style && typeof this._config.style == "object" ? ci.Object : ci.CSS) === ci.CSS ? JSON.stringify(li) : JSON.stringify(ui);
			return n = n.replace(/"\[\[style\]\]"/g, r), JSON.parse(n);
		}
		set _schema(e) {}
		connectedCallback() {
			super.connectedCallback(), this.addEventListener("show-dialog", this.showDialogCallback.bind(this), !0);
		}
		disconnectedCallback() {
			super.disconnectedCallback(), this.removeEventListener("show-dialog", this.showDialogCallback.bind(this), !0);
		}
	};
}, Ti = (async () => {
	for (; customElements.get("home-assistant") === void 0;) await new Promise((e) => bi.setTimeout(e, 100));
	if (!customElements.get("expander-card-editor")) {
		let e = await wi();
		customElements.define("expander-card-editor", e);
	}
});
[.../* @__PURE__ */ "allowfullscreen.async.autofocus.autoplay.checked.controls.default.disabled.formnovalidate.indeterminate.inert.ismap.loop.multiple.muted.nomodule.novalidate.open.playsinline.readonly.required.reversed.seamless.selected.webkitdirectory.defer.disablepictureinpicture.disableremoteplayback".split(".")];
var Ei = ["touchstart", "touchmove"];
function Di(e) {
	return Ei.includes(e);
}
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/elements/events.js
var Oi = Symbol("events"), ki = Symbol("propagation stopped at"), Ai = /* @__PURE__ */ new Set(), ji = /* @__PURE__ */ new Set();
function Mi(e, t, n) {
	(t[Oi] ??= {})[e] = n;
}
function Ni(e) {
	for (var t = 0; t < e.length; t++) Ai.add(e[t]);
	for (var n of ji) n(e);
}
var Pi = /* @__PURE__ */ new Map();
function Fi(e) {
	var t = /* @__PURE__ */ new Set(), n = (n) => {
		for (var r = 0; r < n.length; r++) {
			var i = n[r];
			if (!t.has(i)) {
				t.add(i);
				var a = Di(i);
				for (let t of [e, document]) {
					var o = Pi.get(t);
					o === void 0 && (o = /* @__PURE__ */ new Map(), Pi.set(t, o));
					var s = o.get(i);
					s === void 0 ? (t.addEventListener(i, Ri, { passive: a }), o.set(i, 1)) : o.set(i, s + 1);
				}
			}
		}
	};
	return n(fe(Ai)), ji.add(n), () => {
		for (var r of t) for (let t of [e, document]) {
			var i = Pi.get(t), a = i.get(r);
			--a == 0 ? (t.removeEventListener(r, Ri), i.delete(r), i.size === 0 && Pi.delete(t)) : i.set(r, a);
		}
		ji.delete(n);
	};
}
var Ii = null, Li = !1;
function Ri(e) {
	var t = this, n = e.cancelBubble;
	if (!(n && e[ki] === t)) {
		n || delete e[ki];
		var r = t.ownerDocument, i = e.type, a = e.composedPath?.() || [], o = a[0] || e.target;
		Ii = e, Li || (Li = !0, setTimeout(() => {
			Li = !1, Ii = null;
		}));
		var s = 0, c = Ii === e && e[Oi];
		if (c) {
			var l = a.indexOf(c);
			if (l !== -1 && (t === document || t === window)) {
				e[Oi] = t;
				return;
			}
			var u = a.indexOf(t);
			if (u === -1) return;
			l <= u && (s = l);
		}
		if (o = a[s] || e.target, o !== t) {
			me(e, "currentTarget", {
				configurable: !0,
				get() {
					return o || r;
				}
			});
			var d = R, f = z;
			On(null), kn(null);
			try {
				for (var p, m = []; o !== null && o !== t;) {
					try {
						var h = o[Oi]?.[i];
						h == null || o.disabled && e.target !== o || h.call(o, e);
					} catch (e) {
						p ? m.push(e) : p = e;
					}
					if (e.cancelBubble) {
						n || (e[ki] = t);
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
				o = null, e[Oi] = t, delete e.currentTarget, On(d), kn(f);
			}
		}
	}
}
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/reconciler.js
var zi = globalThis?.window?.trustedTypes && /* @__PURE__ */ globalThis.window.trustedTypes.createPolicy("svelte-trusted-html", { createHTML: (e) => e });
function Bi(e) {
	return zi?.createHTML(e) ?? e;
}
function Vi(e) {
	var t = Pr("template");
	return ei(t, Bi(e.replaceAll("<!>", "<!---->"))), t.content;
}
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/template.js
function Hi(e, t) {
	var n = z;
	n.nodes === null && (n.nodes = {
		start: e,
		end: t,
		a: null,
		t: null
	});
}
/*#__NO_SIDE_EFFECTS__*/
function Ui(e, t) {
	var n = !!(t & 1), r, i = !e.startsWith("<!>");
	return () => {
		if (w) return Hi(E, null), E;
		r === void 0 && (r = Vi(i ? e : "<!>" + e), n || (r = /* @__PURE__ */ q(r)));
		var t = ti(r, !0);
		return n ? Hi(/* @__PURE__ */ q(t), Hr(t)) : Hi(t, t), t;
	};
}
function Wi() {
	if (w) return Hi(E, null), E;
	var e = Fr(), t = Ir(""), n = Er();
	return Wr(e, t), Wr(e, n), Hi(t, n), e;
}
function Y(e, t) {
	if (w) {
		var n = z;
		n.f & 32768 && n.nodes.end !== null || (n.nodes.end = E), ae();
	} else e !== null && Gr(e, t);
}
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/blocks/boundary.js
var Gi = o | s, Ki = class {
	parent;
	is_pending = !1;
	transform_error;
	#e;
	#t = w ? E : null;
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
			var t = z;
			t.b = this, t.f |= 128, n(e);
		}, this.parent = z.b, this.transform_error = r ?? this.parent?.transform_error ?? ((e) => e), this.#i = un(() => {
			if (w) {
				let e = ce(this.#t);
				if (ae(), e.startsWith("[?")) {
					let t = JSON.parse(e.slice(2));
					this.#d(t);
				} else this.#u();
			} else this.#m();
		}, Gi), w && (this.#e = E);
	}
	#u() {
		var e = w;
		try {
			this.#a = dn(() => this.#r(this.#e));
		} catch (t) {
			e && T(!0), this.error(t);
		}
	}
	#d(e) {
		let t = this.#n.failed, { reset: n, invoke_onerror: r } = this.#f(e);
		Ke(r), t && (this.#s = dn(() => {
			t(this.#e, () => e, () => n);
		}));
	}
	#f(e) {
		var t = !1, n = !1;
		let r = () => {
			this.#p() || (t ? ie() : (t = !0, n && Re(), this.#s !== null && _n(this.#s, () => {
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
					Te(e, this.#i && this.#i.parent);
				}
			}
		};
	}
	#p() {
		return !!(this.#i.f & 33570816);
	}
	#m() {
		try {
			this.local_pending_count = 0, this.#a = dn(() => {
				this.#r(this.#e);
			}), zt.ensure();
		} catch (e) {
			this.error(e);
		}
	}
	defer_effect(e) {
		this.#l.push(e);
	}
	#h(e) {
		var t = z, n = R, r = O;
		kn(this.#i), On(this.#i), ze(this.#i.ctx);
		try {
			return zt.ensure(), e();
		} finally {
			kn(t), On(n), ze(r);
		}
	}
	is_ready(e) {
		return e.is_boundary_ready(this.#a);
	}
	reveal() {
		if (this.is_pending = !1, this.#o && _n(this.#o, () => {
			this.#o = null;
		}), this.#c) try {
			Gr(this.#e, this.#c), this.#c = null;
		} finally {}
	}
	queue_effects(e) {
		for (let n of this.#l) k(n, t), e.push(n);
		this.#l.length = 0;
	}
	update_effect_pending(e) {}
	error(e) {
		throw e;
	}
};
function qi(e, t) {
	var n = t == null ? "" : typeof t == "object" ? `${t}` : t;
	n !== (e[b] ??= Zr(e)) && (e[b] = n, Xr(e, `${n}`));
}
function Ji(e, t) {
	return Xi(e, t);
}
function Yi(e, t) {
	t.intro = t.intro ?? !1;
	let n = t.target, r = w, i = E;
	try {
		for (var a = /* @__PURE__ */ q(n); a && (Br(a) !== 8 || Zr(a) !== "[");) a = /* @__PURE__ */ Dr(a);
		if (!a) throw S;
		T(!0), D(a);
		let r = Xi(e, {
			...t,
			anchor: a
		});
		return T(!1), r;
	} catch (r) {
		if (r instanceof Error && r.message.split("\n").some((e) => e.startsWith("https://svelte.dev/e/"))) throw r;
		return r !== S && console.warn("Failed to hydrate: ", r), t.recover === !1 && Me(), Mr(n), T(!1), Ji(e, t);
	} finally {
		T(r), D(i);
	}
}
function Xi(e, t) {
	return Zi(e, t);
}
function Zi(e, { target: t, anchor: n, props: r = {}, events: i, context: a, intro: o = !0, transformError: s, renderer: c }) {
	var l = void 0, u = on(() => {
		var o = n ?? Wr(t, Er());
		new Ki(o, { pending: () => {} }, (t) => {
			Be({});
			var n = O;
			if (a && (n.c = a), i && (r.$$events = i), w && Hi(t, null), l = e(t, r) || He(), w && (z.nodes.end = E, E === null || Br(E) !== 8 || Zr(E) !== "]")) throw re(), S;
			Ve();
		}, s);
		var u = c ? null : Fi(t);
		return () => {
			if (u?.(), o !== n) {
				var e = Ur(o);
				e && Jr(e, o);
			}
		};
	});
	return Qi.set(l, u), l;
}
var Qi = /* @__PURE__ */ new WeakMap();
function $i(e, t) {
	let n = Qi.get(e);
	return n ? (Qi.delete(e), n(t)) : Promise.resolve();
}
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/blocks/branches.js
var ea = class {
	anchor;
	#e = /* @__PURE__ */ new Map();
	#t = /* @__PURE__ */ new Map();
	#n = /* @__PURE__ */ new Map();
	#r = /* @__PURE__ */ new Set();
	#i = !0;
	#a = null;
	constructor(e, t = !0) {
		this.anchor = e, this.#i = t, this.#a = Ze;
	}
	#o = (e) => {
		if (this.#e.has(e)) try {
			var t = this.#e.get(e), n = this.#t.get(t);
			if (n) yn(n), this.#r.delete(t);
			else {
				var r = this.#n.get(t);
				r && (yn(r.effect), this.#t.set(t, r.effect), this.#n.delete(t), qr(Hr(r.fragment)), Gr(this.anchor, r.fragment), n = r.effect, n.f &= ~l);
			}
			this.#s(e);
			for (let [e, r] of this.#t) {
				if (e === t || this.#r.has(e)) continue;
				let i = () => {
					if (Array.from(this.#e.values()).includes(e)) {
						var t = Fr();
						xn(r, t), Wr(t, Er()), this.#n.set(e, {
							effect: r,
							fragment: t
						});
					} else L(r);
					this.#r.delete(e), this.#t.delete(e);
				};
				this.#i || !n ? (this.#r.add(e), _n(r, i, !1)) : i();
			}
		} finally {}
	};
	#s = (e) => {
		for (let t of this.#e.keys()) t !== e && t.linked || this.#e.delete(t);
		let t = Array.from(this.#e.values());
		for (let [e, n] of this.#n) t.includes(e) || (L(n.effect), this.#n.delete(e));
	};
	ensure(e, t) {
		var n = M, r = Nr();
		if (t && !this.#t.has(e) && !this.#n.has(e)) {
			if (r) {
				var i = Fr(), a = Er();
				Wr(i, a);
				var o = dn(() => t(a));
				o.f |= l, n.unskip_new_effect(o), this.#n.set(e, {
					effect: o,
					fragment: i
				});
			} else this.#t.set(e, dn(() => t(this.anchor)));
		}
		if (this.#e.set(n, e), r) {
			for (let [t, r] of this.#t) t === e ? n.unskip_effect(r) : n.skip_effect(r);
			for (let [t, r] of this.#n) t === e ? n.unskip_effect(r.effect) : n.skip_effect(r.effect);
			n.oncommit(this.#o), n.ondiscard(this.#s);
		} else w && (this.anchor = E), this.#o(n);
	}
};
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/index-client.js
function ta(e) {
	O === null && Ee("onMount"), tn(() => {
		let t = G(e);
		if (typeof t == "function") return t;
	});
}
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/blocks/if.js
function na(e, t, n = !1) {
	var r;
	w && (r = E, ae());
	var i = new ea(e), a = n ? o : 0;
	function s(e, t) {
		if (w) {
			var n = ce(r);
			if (e !== parseInt(n.substring(1))) {
				var a = se();
				D(a), i.anchor = a, T(!1), i.ensure(e, t), T(!0);
				return;
			}
		}
		i.ensure(e, t);
	}
	un(() => {
		var e = !1;
		t((t, n = 0) => {
			e = !0, s(n, t);
		}), e || s(-1, null);
	}, a);
}
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/shared/attributes.js
var ra = [..." 	\n\r\f\xA0\v﻿"];
function ia(e, t, n) {
	var r = e == null ? "" : "" + e;
	if (t && (r = r ? r + " " + t : t), n) {
		for (var i of Object.keys(n)) if (n[i]) r = r ? r + " " + i : i;
		else if (r.length) for (var a = i.length, o = 0; (o = r.indexOf(i, o)) >= 0;) {
			var s = o + a;
			(o === 0 || ra.includes(r[o - 1])) && (s === r.length || ra.includes(r[s])) ? r = (o === 0 ? "" : r.substring(0, o)) + r.substring(s + 1) : o = s;
		}
	}
	return r === "" ? null : r;
}
function aa(e, t = !1) {
	var n = t ? " !important;" : ";", r = "";
	for (var i of Object.keys(e)) {
		var a = e[i];
		a != null && a !== "" && (r += " " + i + ": " + a + n);
	}
	return r;
}
function oa(e) {
	return e[0] !== "-" || e[1] !== "-" ? e.toLowerCase() : e;
}
function sa(e, t) {
	if (t) {
		var n = "", r, i;
		if (Array.isArray(t) ? (r = t[0], i = t[1]) : r = t, e) {
			e = String(e).replaceAll(/\/\*.*?\*\//g, "").trim();
			var a = !1, o = 0, s = !1, c = [];
			r && c.push(...Object.keys(r).map(oa)), i && c.push(...Object.keys(i).map(oa));
			var l = 0, u = -1;
			let t = e.length;
			for (var d = 0; d < t; d++) {
				var f = e[d];
				if (s ? f === "/" && e[d - 1] === "*" && (s = !1) : a ? a === f && (a = !1) : f === "/" && e[d + 1] === "*" ? s = !0 : f === "\"" || f === "'" ? a = f : f === "(" ? o++ : f === ")" && o--, !s && a === !1 && o === 0) {
					if (f === ":" && u === -1) u = d;
					else if (f === ";" || d === t - 1) {
						if (u !== -1) {
							var p = oa(e.substring(l, u).trim());
							if (!c.includes(p)) {
								f !== ";" && d++;
								var m = e.substring(l, d).trim();
								n += " " + m + ";";
							}
						}
						l = d + 1, u = -1;
					}
				}
			}
		}
		return r && (n += aa(r)), i && (n += aa(i, !0)), n = n.trim(), n === "" ? null : n;
	}
	return e == null ? null : String(e);
}
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/blocks/each.js
function ca(e, t, n) {
	for (var r = [], i = t.length, a, o = 0; o < i; o++) {
		let n = t[o];
		_n(n, () => {
			if (a) {
				if (a.pending.delete(n), a.done.add(n), a.pending.size === 0) {
					var t = e.outrogroups;
					ua(e, fe(a.done)), t.delete(a), t.size === 0 && (e.outrogroups = null);
				}
			} else r.push(n);
		}, !1);
	}
	if (r.length === i) {
		var s = n !== null && e.pending.size === 0;
		if (s) {
			var c = n, l = Ur(c);
			Mr(l), Wr(l, c), e.items.clear();
		}
		ua(e, t, !s);
	} else {
		a = {
			pending: new Set(t),
			done: new Set(r)
		};
		for (let e of r) a.pending.delete(e);
		(e.outrogroups ??= /* @__PURE__ */ new Set()).add(a);
	}
}
function la(e) {
	var t = /* @__PURE__ */ new Set();
	for (let n of e.pending.values()) for (let r of n) t.add(e.items.get(r).e);
	return t;
}
function ua(e, t, n = !0) {
	for (var r = e.pending.size > 0 ? la(e) : void 0, i = 0; i < t.length; i++) {
		var a = t[i];
		r?.has(a) ? (a.f |= l, xn(a, Fr()), a !== e.effect.last && (ba(e, a.prev, a.next), ba(e, e.effect.last, a), ba(e, a, null))) : L(t[i], n);
	}
}
function da(e, t) {
	if (e.outrogroups !== null) {
		for (let n of e.outrogroups) if (n.pending.has(t) || n.done.has(t)) return !0;
	}
	return !1;
}
var fa = /* @__PURE__ */ new WeakMap(), pa = {};
function ma() {
	var e = fa.get(Ze ?? pa);
	if (e) return e;
	var t = Er();
	return fa.set(Ze ?? pa, t), t;
}
function ha(e, t, n, r, i, a = null) {
	var o = e, s = /* @__PURE__ */ new Map();
	if (t & 4) {
		var c = e;
		o = w ? D(/* @__PURE__ */ q(c)) : Wr(c, Er());
	}
	w && ae();
	var u = null, d = /* @__PURE__ */ at(() => {
		var e = n();
		return le(e) ? e : e == null ? [] : fe(e);
	}), f = /* @__PURE__ */ new Map(), p = !0;
	function m(e) {
		if (!(_.effect.f & 16384)) {
			try {
				_.pending.delete(e);
				var n = W(d);
				_.fallback = u, _a(_, n, o, t, r), u !== null && (n.length === 0 ? u.f & 33554432 ? (u.f ^= l, ya(u, null, o)) : yn(u) : _n(u, () => {
					u = null;
				}));
			} finally {}
			g();
		}
	}
	function h(e) {
		_.pending.delete(e), _.effect.f & 16384 || g();
	}
	function g() {
		for (var e, t = _.effect.last; t !== null;) {
			var n = t.prev;
			if (t.f & 32 && t !== u) {
				if (!(t.f & 33554432)) break;
				e ??= la(_), !e.has(t) && !da(_, t) && L(t);
			}
			t = n;
		}
	}
	var _ = {
		effect: un(() => {
			var e = W(d), c = e.length;
			let g = !1;
			w && ce(o) === "[!" != (c === 0) && (o = se(), D(o), T(!1), g = !0);
			for (var _ = /* @__PURE__ */ new Set(), v = M, y = Nr(), b = 0; b < c; b += 1) {
				w && Br(E) === 8 && Zr(E) === "]" && (o = E, g = !0, T(!1));
				var x = e[b], S = r(x, b), C = p ? null : s.get(S);
				C ? (C.v && vt(C.v, x), C.i && vt(C.i, b), y && v.unskip_effect(C.e)) : (C = va(s, p ? o : ma(), x, S, b, i, t, n), p || (C.e.f |= l, y && v.unskip_new_effect(C.e)), s.set(S, C)), _.add(S);
			}
			if (c === 0 && a && !u && (p ? u = dn(() => a(o)) : (u = dn(() => a(ma())), u.f |= l, y && v.unskip_new_effect(u))), y && u !== null && (c === 0 ? v.unskip_effect(u) : v.skip_effect(u)), c > _.size && De("", "", ""), w && c > 0 && D(se()), !p) {
				if (f.set(v, _), y) {
					for (let [e, t] of s) _.has(e) || v.skip_effect(t.e);
					v.oncommit(m), v.ondiscard(h);
				} else m(v);
			}
			g && T(!0), W(d);
		}),
		flags: t,
		items: s,
		pending: f,
		outrogroups: null,
		fallback: u
	};
	p = !1, w && (o = E);
}
function ga(e) {
	for (; e !== null && !(e.f & 32);) e = e.next;
	return e;
}
function _a(e, t, n, r, i) {
	var a = !!(r & 8), o = t.length, s = e.items, c = ga(e.effect.first), u, d = null, f, p = [], m = [], h, g, _, v;
	if (a) for (v = 0; v < o; v += 1) h = t[v], g = i(h, v), _ = s.get(g).e, _.f & 33554432 || (_.nodes?.a?.measure(), (f ??= /* @__PURE__ */ new Set()).add(_));
	for (v = 0; v < o; v += 1) {
		if (h = t[v], g = i(h, v), _ = s.get(g).e, e.outrogroups !== null) for (let t of e.outrogroups) t.pending.delete(_), t.done.delete(_);
		if (_.f & 8192 && (yn(_), a && (_.nodes?.a?.unfix(), (f ??= /* @__PURE__ */ new Set()).delete(_))), _.f & 33554432) {
			if (_.f ^= l, _ === c) ya(_, null, n);
			else {
				var y = d ? d.next : c;
				_ === e.effect.last && (e.effect.last = _.prev), _.prev && (_.prev.next = _.next), _.next && (_.next.prev = _.prev), ba(e, d, _), ba(e, _, y), ya(_, y, n), d = _, p = [], m = [], c = ga(d.next);
				continue;
			}
		}
		if (_ !== c) {
			if (u !== void 0 && u.has(_)) {
				if (p.length < m.length) {
					var b = m[0], x;
					d = b.prev;
					var S = p[0], C = p[p.length - 1];
					for (x = 0; x < p.length; x += 1) ya(p[x], b, n);
					for (x = 0; x < m.length; x += 1) u.delete(m[x]);
					ba(e, S.prev, C.next), ba(e, d, S), ba(e, C, b), c = b, d = C, --v, p = [], m = [];
				} else u.delete(_), ya(_, c, n), ba(e, _.prev, _.next), ba(e, _, d === null ? e.effect.first : d.next), ba(e, d, _), d = _;
				continue;
			}
			for (p = [], m = []; c !== null && c !== _;) (u ??= /* @__PURE__ */ new Set()).add(c), m.push(c), c = ga(c.next);
			if (c === null) continue;
		}
		_.f & 33554432 || p.push(_), d = _, c = ga(_.next);
	}
	if (e.outrogroups !== null) {
		for (let t of e.outrogroups) t.pending.size === 0 && (ua(e, fe(t.done)), e.outrogroups?.delete(t));
		e.outrogroups.size === 0 && (e.outrogroups = null);
	}
	if (c !== null || u !== void 0) {
		var ee = [];
		if (u !== void 0) for (_ of u) _.f & 8192 || ee.push(_);
		for (; c !== null;) !(c.f & 8192) && c !== e.fallback && ee.push(c), c = ga(c.next);
		var te = ee.length;
		if (te > 0) {
			var ne = r & 4 && o === 0 ? n : null;
			if (a) {
				for (v = 0; v < te; v += 1) {
					var re = ee[v].nodes?.a;
					re?.measure(), re?.capture_size();
				}
				for (v = 0; v < te; v += 1) ee[v].nodes?.a?.set_position();
				for (v = 0; v < te; v += 1) ee[v].nodes?.a?.set_transform();
			}
			ca(e, ee, ne);
		}
	}
	a && Ke(() => {
		if (f !== void 0) for (_ of f) _.nodes?.a?.apply();
	});
}
function va(e, t, n, r, i, a, o, s) {
	var c = o & 1 ? o & 16 ? mt(n) : /* @__PURE__ */ ht(n, !1, !1) : null, l = o & 2 ? mt(i) : null;
	return {
		v: c,
		i: l,
		e: dn(() => (a(t, c ?? n, l ?? i, s), () => {
			e.delete(r);
		}))
	};
}
function ya(e, t, n) {
	if (e.nodes) for (var r = e.nodes.start, i = e.nodes.end, a = t && !(t.f & 33554432) ? t.nodes.start : n; r !== null;) {
		var o = /* @__PURE__ */ Dr(r);
		if (Gr(a, r), r === i) return;
		r = o;
	}
}
function ba(e, t, n) {
	t === null ? e.effect.first = n : t.next = n, n === null ? e.effect.last = t : n.prev = t;
}
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/blocks/html.js
function xa(e, t, n = !1, r = !1, i = !1, a = !1, o) {
	var s = e, c = "";
	if (n) {
		var l = e;
		w && (s = D(/* @__PURE__ */ q(l)));
	}
	ln(() => {
		var e = z;
		if (c === (c = t() ?? "")) w && ae();
		else if (n && !w) e.nodes = null, ei(l, c), c !== "" && Hi(/* @__PURE__ */ q(l), Hr(l));
		else if (e.nodes !== null && (hn(e.nodes.start, e.nodes.end), e.nodes = null), c !== "") {
			if (w) {
				Zr(E);
				for (var a = ae(), o = a; a !== null && (Br(a) !== 8 || Zr(a) !== "");) o = a, a = /* @__PURE__ */ Dr(a);
				if (a === null) throw re(), S;
				Hi(E, o), s = D(a);
			} else {
				var u = Pr(r ? "svg" : i ? "math" : "template", r ? ee : i ? te : void 0);
				ei(u, c);
				var d = r || i ? u : u.content;
				if (Hi(/* @__PURE__ */ q(d), Hr(d)), r || i) for (; /* @__PURE__ */ q(d);) Gr(s, /* @__PURE__ */ q(d));
				else Gr(s, d);
			}
		}
	});
}
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/css.js
function Sa(e, t) {
	sn(() => {
		e = z?.parent?.nodes?.start ?? e;
		var n = e.getRootNode(), r = n.host ? n : n.head ?? n.ownerDocument.head;
		if (!r.querySelector("#" + t.hash)) {
			let e = Pr("style");
			e.id = t.hash, Yr(e, t.code), Wr(r, e);
		}
	});
}
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/elements/class.js
function Ca(e, t, n, r, i, a) {
	var o = e[v];
	if (w || o !== n || o === void 0) {
		var s = ia(n, r, a);
		w && s === Qr(e, "class") || (s == null ? $r(e, "class") : t ? e.className = s : Lr(e, "class", s)), e[v] = n;
	} else if (a && i !== a) for (var c in a) {
		var l = !!a[c];
		(i == null || l !== !!i[c]) && ai(e, c, l);
	}
	return a;
}
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/elements/style.js
function wa(e, t = {}, n, r) {
	for (var i in n) {
		var a = n[i];
		t[i] !== a && (n[i] == null ? ri(e, i) : ni(e, i, a, r));
	}
}
function Ta(e, t, n, r) {
	var i = e[y];
	if (w || i !== t) {
		var a = sa(t, r);
		w && a === Qr(e, "style") || (a == null ? $r(e, "style") : ii(e, a)), e[y] = t;
	} else r && (Array.isArray(r) ? (wa(e, n?.[0], r[0]), wa(e, n?.[1], r[1], "important")) : wa(e, n, r));
	return r;
}
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/elements/attributes.js
var Ea = Symbol("is custom element"), Da = Symbol("is html"), Oa = x ? "link" : "LINK";
function ka(e, t, n, r) {
	var i = ja(e);
	if (!(w && (i[t] = Qr(e, t), t === "src" || t === "srcset" || t === "href" && Vr(e) === Oa))) {
		var a = i[t];
		a !== (i[t] = n) && (n == null ? $r(e, t) : typeof n != "string" && Na(e).has(t) ? e[t] = n : (!w || typeof n != "number" && typeof n != "boolean" || a !== String(n)) && Lr(e, t, n));
	}
}
function Aa(e, t, n) {
	var r = R, i = z;
	let a = w;
	w && T(!1), On(null), kn(null);
	try {
		t !== "style" && (Ma.has(Qr(e, "is") || Vr(e)) || !customElements || customElements.get(Qr(e, "is") || Vr(e).toLowerCase()) ? Na(e).has(t) : n && typeof n == "object") ? e[t] = n : ka(e, t, n == null ? n : String(n));
	} finally {
		On(r), kn(i), a && T(!0);
	}
}
function ja(e) {
	return e[_] ??= {
		[Ea]: Vr(e).includes("-"),
		[Da]: Ze == null && e.namespaceURI === "http://www.w3.org/1999/xhtml"
	};
}
var Ma = /* @__PURE__ */ new Map();
function Na(e) {
	var t = Qr(e, "is"), n = t || Vr(e), r = Ma.get(n);
	if (r) return r;
	r = /* @__PURE__ */ new Set(), customElements && (t || n.includes("-")) && !customElements.get(t || n.toLowerCase()) || Ma.set(n, r);
	for (var i, a = e, o = Element.prototype; o !== a;) {
		for (var s in i = ge(a), i) i[s].set && s !== "innerHTML" && s !== "textContent" && s !== "innerText" && r.add(s);
		a = ye(a);
	}
	return r;
}
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/elements/bindings/this.js
function Pa(e, t) {
	return e === t || e?.[m] === t;
}
function Fa(e = He(), t, n, r) {
	var i = O.r, a = z;
	return sn(() => {
		var o, s;
		return cn(() => {
			o = s, s = r?.() || [], G(() => {
				Pa(n(...s), e) || (t(e, ...s), o && Pa(n(...o), e) && t(null, ...o));
			});
		}), () => {
			let r = a;
			for (; r !== i && r.parent !== null && r.parent.f & 33554432;) r = r.parent;
			let o = () => {
				s && Pa(n(...s), e) && t(null, ...s);
			}, c = r.teardown;
			r.teardown = () => {
				o(), c?.();
			};
		};
	}), e;
}
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/reactivity/store.js
var Ia = !1;
function La(e) {
	var t = Ia;
	try {
		return Ia = !1, [e(), Ia];
	} finally {
		Ia = t;
	}
}
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/reactivity/props.js
function Ra(e, t, n, r) {
	var i = !0, a = !!(n & 8), o = !!(n & 16), s = r, c = !0, l = void 0, u = () => o && i ? (l ??= /* @__PURE__ */ nt(r), W(l)) : (c && (c = !1, s = o ? G(r) : r), s);
	let d;
	if (a) {
		var f = m in e || g in e;
		d = he(e, t)?.set ?? (f && t in e ? (n) => e[t] = n : void 0);
	}
	var p, h = !1;
	a ? [p, h] = La(() => e[t]) : p = e[t], p === void 0 && r !== void 0 && (p = u(), d && (i && Pe(t), d(p)));
	var _ = i ? () => {
		var n = e[t];
		return n === void 0 ? u() : (c = !0, n);
	} : () => {
		var n = e[t];
		return n !== void 0 && (s = void 0), n === void 0 ? s : n;
	};
	if (i && !(n & 4)) return _;
	if (d) {
		var v = e.$$legacy;
		return (function(e, t) {
			return arguments.length > 0 ? ((!i || !t || v || h) && d(t ? _() : e), e) : _();
		});
	}
	var y = !1, b = (n & 1 ? nt : at)(() => (y = !1, _()));
	a && W(b);
	var x = z;
	return (function(e, t) {
		if (arguments.length > 0) {
			let n = t ? W(b) : i && a ? K(e) : e;
			return j(b, n), y = !0, s !== void 0 && (s = n), e;
		}
		return Cn && y || x.f & 16384 ? b.v : W(b);
	});
}
// node_modules/.pnpm/svelte@5.60.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/legacy/legacy-client.js
function za(e) {
	return new Ba(e);
}
var Ba = class {
	#e;
	#t;
	constructor(e) {
		var t = /* @__PURE__ */ new Map(), n = (e, n) => {
			var r = /* @__PURE__ */ ht(n, !1, !1);
			return t.set(e, r), r;
		};
		let r = new Proxy({
			...e.props || {},
			$$events: {}
		}, {
			get(e, r) {
				return W(t.get(r) ?? n(r, Reflect.get(e, r)));
			},
			has(e, r) {
				return r === g || (W(t.get(r) ?? n(r, Reflect.get(e, r))), Reflect.has(e, r));
			},
			set(e, r, i) {
				return j(t.get(r) ?? n(r, i), i), Reflect.set(e, r, i);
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
		this.#t = e.hydrate ? Yi(e.component, i) : Ji(e.component, i), e?.props?.$$host && e.sync !== !1 || I(), this.#e = r.$$events;
		for (let e of Object.keys(this.#t)) e !== "$set" && e !== "$destroy" && e !== "$on" && me(this, e, {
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
			$i(this.#t);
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
}, Va;
typeof HTMLElement == "function" && (Va = class extends HTMLElement {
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
					let n = Pr("slot");
					e !== "default" && (n.name = e), Y(t, n);
				};
			}
			let t = {}, n = Ua(this);
			for (let r of this.$$s) r in n && (r === "default" && !this.$$d.children ? (this.$$d.children = e(r), t.default = !0) : t[r] = e(r));
			for (let e of this.attributes) {
				let t = this.$$g_p(e.name);
				t in this.$$d || (this.$$d[t] = Ha(t, e.value, this.$$p_d, "toProp"));
			}
			for (let e in this.$$p_d) !(e in this.$$d) && this[e] !== void 0 && (this.$$d[e] = this[e], delete this[e]);
			this.$$c = za({
				component: this.$$ctor,
				target: this.$$shadowRoot || this,
				props: {
					...this.$$d,
					$$slots: t,
					$$host: this
				}
			}), this.$$me = an(() => {
				cn(() => {
					this.$$r = !0;
					for (let e of pe(this.$$c)) {
						if (!this.$$p_d[e]?.reflect) continue;
						this.$$d[e] = this.$$c[e];
						let t = Ha(e, this.$$d[e], this.$$p_d, "toAttribute");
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
		this.$$r || (e = this.$$g_p(e), this.$$d[e] = Ha(e, n, this.$$p_d, "toProp"), this.$$c?.$set({ [e]: this.$$d[e] }));
	}
	disconnectedCallback() {
		this.$$cn = !1, Promise.resolve().then(() => {
			!this.$$cn && this.$$c && (this.$$c.$destroy(), this.$$me(), this.$$c = void 0);
		});
	}
	$$g_p(e) {
		return pe(this.$$p_d).find((t) => this.$$p_d[t].attribute === e || !this.$$p_d[t].attribute && t.toLowerCase() === e) || e;
	}
});
function Ha(e, t, n, r) {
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
function Ua(e) {
	let t = {};
	return e.childNodes.forEach((e) => {
		t[e.slot || "default"] = !0;
	}), t;
}
function Wa(e, t, n, r, i, a) {
	let o = class extends Va {
		constructor() {
			super(e, n, i), this.$$p_d = t;
		}
		static get observedAttributes() {
			return pe(t).map((e) => (t[e].attribute || e).toLowerCase());
		}
	};
	return pe(t).forEach((e) => {
		me(o.prototype, e, {
			get() {
				return this.$$c && e in this.$$c ? this.$$c[e] : this.$$d[e];
			},
			set(n) {
				n = Ha(e, n, t), this.$$d[e] = n;
				var r = this.$$c;
				r && (he(r, e)?.get ? r[e] = n : r.$set({ [e]: n }));
			}
		});
	}), r.forEach((e) => {
		me(o.prototype, e, { get() {
			return this.$$c?.[e];
		} });
	}), a && (o = a(o)), e.element = o, o;
}
// src/helpers/promise-timeout.ts
var Ga = class e extends Error {
	constructor(t, ...n) {
		super(...n), Error.captureStackTrace && Error.captureStackTrace(this, e), this.name = "TimeoutError", this.timeout = t, this.message = `Timed out in ${t} ms.`;
	}
}, Ka = (e, t) => {
	let n = new Promise((t, n) => {
		setTimeout(() => {
			n(new Ga(e));
		}, e);
	});
	return Promise.race([t, n]);
}, qa = (e) => {
	if (typeof e.getCardSize == "function") try {
		return Ka(500, e.getCardSize()).catch(() => 1);
	} catch {
		return 1;
	}
	return customElements.get(e.localName) ? 1 : customElements.whenDefined(e.localName).then(() => qa(e));
}, Ja = /* @__PURE__ */ Ui("<span class=\"loading svelte-lv9s7p\">Loading...</span>"), Ya = /* @__PURE__ */ Ui("<div><!></div>"), Xa = {
	hash: "svelte-lv9s7p",
	code: ".loading.svelte-lv9s7p {padding:1em;display:block;}.animation.svelte-lv9s7p {hui-card {display:flex;flex-direction:column;}}.outer-container.animation.svelte-lv9s7p {transition:margin-bottom 0.35s ease;}.outer-container.animation.open.svelte-lv9s7p,\n  .outer-container.animation.opening.svelte-lv9s7p {margin-bottom:inherit;}.outer-container.animation.close.svelte-lv9s7p,\n  .outer-container.animation.closing.svelte-lv9s7p {margin-bottom:var(--expander-animation-height, -100%);}.outer-container.animation.opening.svelte-lv9s7p {\n    animation: svelte-lv9s7p-fadeInOpacity 0.5s forwards ease;\n    -webkit-animation: svelte-lv9s7p-fadeInOpacity 0.5s forwards ease;}.outer-container.animation.closing.svelte-lv9s7p {\n      animation: svelte-lv9s7p-fadeOutOpacity 0.5s forwards ease;\n      -webkit-animation: svelte-lv9s7p-fadeOutOpacity 0.5s forwards ease;}.outer-container.svelte-lv9s7p > hui-card {margin-top:var(--child-card-margin-top, 0px);}\n  @keyframes svelte-lv9s7p-fadeInOpacity {\n      0% {\n          opacity: 0;\n      }\n      100% {\n          opacity: 1;\n      }\n  }\n  @-webkit-keyframes svelte-lv9s7p-fadeInOpacity {\n      0% {\n          opacity: 0;\n      }\n      100% {\n          opacity: 1;\n      }\n  }\n    @keyframes svelte-lv9s7p-fadeOutOpacity {\n      0% {\n          opacity: 1;\n      }\n      100% {\n          opacity: 0;\n      }\n  }\n  @-webkit-keyframes svelte-lv9s7p-fadeOutOpacity {\n      0% {\n          opacity: 1;\n      }\n      100% {\n          opacity: 0;\n      }\n  }"
};
function Za(e, t) {
	Be(t, !0), Sa(e, Xa);
	let n = Ra(t, "config", 7), r = Ra(t, "hass", 7), i = Ra(t, "preview", 7), a = Ra(t, "marginTop", 7, "0px"), o = Ra(t, "open", 7), s = Ra(t, "animation", 7, !0), c = Ra(t, "animationState", 7), l = Ra(t, "clearCardCss", 7, !1), u = null, d = /* @__PURE__ */ A(null), f = /* @__PURE__ */ A(!0), p = /* @__PURE__ */ A(0), m = G(() => JSON.parse(JSON.stringify(n())));
	tn(() => {
		W(d) && (W(d).hass = r());
	}), tn(() => {
		W(d) && i() !== void 0 && (W(d).preview = i());
	}), tn(() => {
		W(d) && (m.disabled = !o(), W(d)._element?.dispatchEvent(new CustomEvent("card-visibility-changed", {
			detail: { value: o() },
			bubbles: !0,
			composed: !1
		})));
	}), ta(async () => {
		let e = document.createElement("hui-card");
		e.hass = r(), e.preview = i(), m.disabled = !o(), e.config = m, e.load(), u?.appendChild(e), j(d, e, !0), j(f, !1), W(d).addEventListener("ll-upgrade", (e) => {
			e.stopPropagation(), W(d)?._element && r() && (W(d)._element.hass = r());
		}, { capture: !0 }), l() && (e.style.setProperty("--ha-card-background", "transparent"), e.style.setProperty("--ha-card-box-shadow", "none"), e.style.setProperty("--ha-card-border-color", "transparent"), e.style.setProperty("--ha-card-border-width", "0px"), e.style.setProperty("--ha-card-backdrop-filter", "none")), s() && (j(p, await qa(e) * 56), u && j(p, W(p) + (window.getComputedStyle(u).marginTop ? parseFloat(window.getComputedStyle(u).marginTop) : 0)), new ResizeObserver((e) => {
			for (let t of e) if (t.contentBoxSize) {
				let e = Array.isArray(t.contentBoxSize) ? t.contentBoxSize[0] : t.contentBoxSize;
				e.blockSize && (j(p, e.blockSize, !0), W(d) && j(p, W(p) + (window.getComputedStyle(W(d)).marginTop ? parseFloat(window.getComputedStyle(W(d)).marginTop) : 0)));
			} else t.contentRect && (j(p, t.contentRect.height, !0), W(d) && j(p, W(p) + (window.getComputedStyle(W(d)).marginTop ? parseFloat(window.getComputedStyle(W(d)).marginTop) : 0)));
		}).observe(e));
	});
	var h = {
		get config() {
			return n();
		},
		set config(e) {
			n(e), I();
		},
		get hass() {
			return r();
		},
		set hass(e) {
			r(e), I();
		},
		get preview() {
			return i();
		},
		set preview(e) {
			i(e), I();
		},
		get marginTop() {
			return a();
		},
		set marginTop(e = "0px") {
			a(e), I();
		},
		get open() {
			return o();
		},
		set open(e) {
			o(e), I();
		},
		get animation() {
			return s();
		},
		set animation(e = !0) {
			s(e), I();
		},
		get animationState() {
			return c();
		},
		set animationState(e) {
			c(e), I();
		},
		get clearCardCss() {
			return l();
		},
		set clearCardCss(e = !1) {
			l(e), I();
		}
	}, g = Ya(), _ = Or(g), v = (e) => {
		Y(e, Ja());
	};
	return na(_, (e) => {
		W(f) && e(v);
	}), oe(g), Fa(g, (e) => u = e, () => u), ln(() => {
		Ca(g, 1, `outer-container${o() ? " open" : " close"}${s() ? " animation " + c() : ""}`, "svelte-lv9s7p"), Ta(g, `--child-card-margin-top: ${(o() ? a() : "0px") ?? ""};${W(p) ? ` --expander-animation-height: -${W(p)}px;` : ""}`);
	}), Y(e, g), Ve(h);
}
customElements.define("expander-sub-card", Wa(Za, {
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
var Qa = (e, t) => {
	e.dispatchEvent?.(new CustomEvent("haptic", {
		detail: t,
		bubbles: !0,
		composed: !0
	}));
}, $a = 10, eo = 10, to = (e, t, n = {}) => {
	let { retries: r = $a, delay: i = eo, shouldReject: a = !0, signal: o } = n, s = n.rejectMessage ?? "Could not get the result after {{ retries }} retries";
	return new Promise((n, c) => {
		let l = 0, u = () => {
			let o = e();
			t(o) ? n(o) : (l++, l < r ? setTimeout(u, i) : a ? c(Error(s.replace(/\{\{\s*retries\s*\}\}/g, `${r}`))) : n(o));
		};
		o?.throwIfAborted(), o?.addEventListener("abort", () => {
			c(o.reason);
		}, { once: !0 }), u();
	});
}, no = "[home-assistant-javascript-templates]", ro = /^(?!ref\.)([a-z_]+)\.(\w+)$/, io, ao, oo, so;
(function(e) {
	e.UNKNOWN = "unknown", e.UNAVAILABLE = "unavailable";
})(io ||= {}), function(e) {
	e.AREA_ID = "area_id", e.NAME = "name";
}(ao ||= {}), function(e) {
	e.PANEL_URL = "panel_url", e.LANG = "lang";
}(oo ||= {}), function(e) {
	e.LOCATION_CHANGED = "location-changed", e.TRANSLATIONS_UPDATED = "translations-updated", e.POPSTATE = "popstate", e.SUBSCRIBE_ENTITIES = "subscribe_entities";
}(so ||= {});
var co = "refs", lo = (e) => e.reduce((e, t) => {
	let [n, r] = t;
	return e[n.replace(ro, "$2")] = r, e;
}, {}), uo = (e) => e.includes("."), fo = "ref", po = "value", mo = "toJSON", ho = (e) => `${fo}.${e}`;
function go(e, t, n) {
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
			if (uo(t)) return f(t), m(e.hass.states[t], n);
			throw SyntaxError(`${no}: states method cannot be used with a domain, use it as an object instead.`);
		}, { get(t, n) {
			if (uo(n)) return f(n), h(e.hass.states[n]);
			let r = Object.entries(e.hass.states).filter(([e]) => e.startsWith(n));
			return r.length || u(n), new Proxy(lo(r), { get: (e, t) => (f(`${n}.${t}`), h(e[t])) });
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
			return this.states(e) ? !(this.is_state(e, io.UNKNOWN) || this.is_state(e, io.UNAVAILABLE)) : (l(e), !1);
		},
		entities: new Proxy((t) => {
			if (t === void 0) return e.hass.entities;
			if (uo(t)) return f(t), e.hass.entities[t];
			let n = a().filter(([e]) => e.startsWith(t));
			return n.length || u(t), new Proxy(lo(n), { get: (e, n) => (f(`${t}.${n}`), e[n]) });
		}, { get: (e, t) => e(t) }),
		entity_prop(t, n) {
			return f(t), e.hass.entities[t]?.[n];
		},
		is_entity_prop(e, t, n) {
			return this.entity_prop(e, t) === n;
		},
		devices: new Proxy((t) => {
			if (t === void 0) return e.hass.devices;
			if (uo(t)) throw SyntaxError(`${no}: devices method cannot be used with an entity id, you should use a device id instead.`);
			return e.hass.devices[t];
		}, { get(t, n) {
			if (uo(n)) throw SyntaxError(`${no}: devices cannot be accesed using an entity id, you should use a device id instead.`);
			return e.hass.devices[n];
		} }),
		device_attr(t, n) {
			if (uo(t)) {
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
			return uo(t) ? (f(t), e.hass.entities[t]?.device_id) : i().find((e) => e[1].name === t)?.[0];
		},
		device_name(t) {
			if (uo(t)) {
				f(t);
				let n = e.hass.entities[t]?.device_id;
				return e.hass.devices[n]?.name ?? void 0;
			}
			return e.hass.devices[t]?.name ?? void 0;
		},
		areas: () => r().map(([, e]) => e.area_id),
		area_id(t) {
			if (t in e.hass.devices) return this.device_attr(t, ao.AREA_ID);
			let n = e.hass.entities[t]?.device_id;
			return n ? this.device_attr(n, ao.AREA_ID) : r().find(([, e]) => e.name === t)?.[1]?.area_id;
		},
		area_name(t) {
			let n;
			t in e.hass.devices && (n = this.device_attr(t, ao.AREA_ID));
			let i = e.hass.entities[t]?.device_id;
			return i && (n = this.device_attr(i, ao.AREA_ID)), r().find(([, e]) => e.area_id === t || e.area_id === n)?.[1]?.name;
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
			let r = ho(t);
			if (s.has(t)) return s.get(t);
			let i = new Proxy({
				[po]: n,
				[mo]() {
					return this[po];
				}
			}, {
				get(e, t, n) {
					if (t === po || t === mo) return p(r), Reflect.get(e, t, n);
					d(`${t} is not a valid ${fo} property. A ${fo} only exposes a "${po}" property`);
				},
				set: (t, n, i) => n === po ? (t[po] = i, e({ c: { [r]: {} } }), !0) : (d(`property "${n}" cannot be set in a ${fo}`), !1)
			});
			return s.set(t, i), i;
		},
		unref(e, t) {
			let n = ho(t);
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
			switch (Object.values(oo).includes(r) && p(r), r) {
				case oo.PANEL_URL: return window.location.pathname;
				case oo.LANG: return e.hass.language;
			}
			n && console.warn(`clientSideProxy should only be used to access these variables: ${Object.values(oo).join(", ")}`);
		} })
	};
}
function _o(e, t, n, r) {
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
			e.done ? i(e.value) : (t = e.value, t instanceof n ? t : new n(function(e) {
				e(t);
			})).then(o, s);
		}
		c((r = r.apply(e, t || [])).next());
	});
}
var vo = class {
	constructor(e) {
		this._clientSideEntities = Object.values(oo), this._updateSubscriptionsTimeoutTimer = void 0, this._updateSubscriptionsTimeoutDelay = 1, this._callback = e, this._subscriptions = /* @__PURE__ */ new Map(), this._panelUrlCallbackBinded = this._panelUrlCallback.bind(this), this._langCallbackBinded = this._langCallback.bind(this);
	}
	_buildSubscribeEntityEvent(e) {
		return { c: { [e]: {} } };
	}
	_isHomeAssistantEntity(e) {
		return ro.test(e);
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
		this._callback(this._buildSubscribeEntityEvent(oo.PANEL_URL));
	}
	_langCallback() {
		this._callback(this._buildSubscribeEntityEvent(oo.LANG));
	}
	_updateWebSocketSubscription(e) {
		let t = () => _o(this, void 0, void 0, function* () {
			try {
				if (e.length > 0) return yield (yield window.hassConnection).conn.subscribeMessage((e) => this._callback(e), {
					type: so.SUBSCRIBE_ENTITIES,
					entity_ids: e
				});
			} catch (e) {
				console.error(`${no}: ${e}`);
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
		e.includes(oo.PANEL_URL) ? (window.addEventListener(so.LOCATION_CHANGED, this._panelUrlCallbackBinded), window.addEventListener(so.POPSTATE, this._panelUrlCallbackBinded)) : (window.removeEventListener(so.LOCATION_CHANGED, this._panelUrlCallbackBinded), window.removeEventListener(so.POPSTATE, this._panelUrlCallbackBinded)), e.includes(oo.LANG) ? window.addEventListener(so.TRANSLATIONS_UPDATED, this._langCallbackBinded) : window.removeEventListener(so.TRANSLATIONS_UPDATED, this._langCallbackBinded);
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
}, yo = class {
	constructor(e, t) {
		let { throwErrors: n = !1, throwWarnings: r = !0, variables: i = {}, refs: a = {}, refsVariableName: o = co, autoReturn: s = !0 } = t;
		this._templateSubscriber = new vo(this._entityWatchCallback.bind(this)), this._throwErrors = n, this._throwWarnings = r, this._variables = i, this._refsVariableName = o, this._autoReturn = s, this._clientSideEntitiesRegExp = RegExp(`(^|[ \\?(+:\\{\\[><,])(${Object.values(oo).join("|")})($|[ \\?)+:\\}\\]><.,])`, "gm"), this._scopped = go(e, n, r), this.refs = a;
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
}, bo = class {
	constructor(e, t = {}) {
		this._renderer = to(() => e.hass, (e) => !!(e && e.areas && e.devices && e.entities && e.states && e.user), {
			retries: 100,
			delay: 50,
			rejectMessage: "The provided element doesn't contain a proper or initialised hass object"
		}).then(() => new yo(e, t));
	}
	getRenderer() {
		return this._renderer;
	}
};
// src/helpers/templates.ts
function xo(e = {}, t = {}) {
	return new bo(document.querySelector("home-assistant"), {
		autoReturn: !1,
		variables: e,
		refs: t,
		refsVariableName: "variables"
	}).getRenderer();
}
function So(e) {
	return !e || typeof e != "string" ? !1 : String(e).trim().startsWith("[[[") && String(e).trim().endsWith("]]]");
}
function Co(e, t, n, r = {}) {
	if (!So(n)) throw Error("Not a valid JS template");
	return n = String(n).trim().slice(3, -3), e.then((e) => e.trackTemplate(n, t, { variables: r }));
}
function wo(e, t, n) {
	e.then((e) => {
		e.refs[t] = n;
	});
}
function To(e, t) {
	e.then((e) => {
		let n = t.detail;
		Object.keys(n).forEach((t) => {
			let r = n[t].property, i = n[t].value, a = `${t}_${r}`;
			e.refs[a] = i;
		});
	});
}
function Eo(e, t) {
	let n = To.bind(null, e);
	return document.addEventListener(t, n), () => {
		document.removeEventListener(t, n);
	};
}
// node_modules/.pnpm/shadow-dom-selector@6.2.4_get-promisable-result@2.1.1/node_modules/shadow-dom-selector/dist/esm/index.js
function Do(e, t, n, r) {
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
			e.done ? i(e.value) : (t = e.value, t instanceof n ? t : new n(function(e) {
				e(t);
			})).then(o, s);
		}
		c((r = r.apply(e, t || [])).next());
	});
}
var Oo = "$", ko = ":host", Ao = "invalid selector", jo = 10, Mo = 10, No = !1, Po = "Wrong parameters have been provided.", Fo = () => `You can not select a shadowRoot (${Oo}) of the document.`, Io = () => `You can not select a shadowRoot (${Oo}) of a shadowRoot.`, Lo = (e) => typeof e == "string", Ro = (e) => !!e && (e instanceof Document || e instanceof Element || e instanceof ShadowRoot), zo = (e) => {
	return t = e, Object.prototype.toString.call(t) === "[object Object]" && (Object.keys(e).length === 0 || [
		"retries",
		"delay",
		"shouldReject"
	].some((t) => t in e));
	var t;
}, Bo = (e, t, n) => {
	if (Lo(e)) return zo(t) ? [
		document,
		e,
		t.retries ?? jo,
		t.delay ?? Mo,
		t.shouldReject ?? No
	] : [
		document,
		e,
		jo,
		Mo,
		No
	];
	if (Ro(e) && Lo(t)) return zo(n) ? [
		e,
		t,
		n.retries ?? jo,
		n.delay ?? Mo,
		n.shouldReject ?? No
	] : [
		e,
		t,
		jo,
		Mo,
		No
	];
	throw TypeError(Po);
};
function Vo(e, t) {
	return function(e) {
		return e.split(",").map((e) => e.trim());
	}(e).map((e) => t(function(e) {
		return e.split(Oo).map((e) => e.trim());
	}(e)));
}
function Ho(e, t) {
	return `${e} cannot be used with a selector ending in a shadowRoot (${Oo}).${t ? ` If you want to select a shadowRoot, use ${t} instead.` : ""}`;
}
function Uo(e) {
	return e instanceof Promise ? e : Promise.resolve(e);
}
function Wo(e, t) {
	let n = null, r = e.length;
	for (let i = 0; i < r; i++) {
		if (i === 0) {
			if (e[i].length) n = t.querySelector(e[i]);
			else {
				if (t instanceof Document) throw SyntaxError(Fo());
				if (t instanceof ShadowRoot) throw SyntaxError(Io());
				n = t.shadowRoot?.querySelector(e[++i]) || null;
			}
		} else n = n.shadowRoot?.querySelector(`${ko} ${e[i]}`) || null;
		if (n === null) return null;
	}
	return n;
}
function Go(e, t) {
	let n = [...e], r = n.pop();
	return n.length ? (Wo(n, t)?.shadowRoot)?.querySelectorAll(`${ko} ${r}`) || null : t.querySelectorAll(r);
}
function Ko(e, t) {
	if (e.length === 1 && !e[0].length) {
		if (t instanceof Document) throw SyntaxError(Fo());
		if (t instanceof ShadowRoot) throw SyntaxError(Io());
		return t.shadowRoot;
	}
	return Wo(e, t)?.shadowRoot || null;
}
function qo(e, t, n = "querySelector", r = "shadowRootQuerySelector") {
	let i = Vo(t, (e) => {
		if (!e[e.length - 1].length) throw SyntaxError(Ho(n, r));
		return e;
	}), a = i.length;
	for (let t = 0; t < a; t++) {
		let n = Wo(i[t], e);
		if (n) return n;
	}
	return null;
}
function Jo(e, t, n = "querySelectorAll") {
	let r = Vo(t, (e) => {
		if (!e[e.length - 1].length) throw SyntaxError(Ho(n));
		return e;
	}), i = r.length;
	for (let t = 0; t < i; t++) {
		let n = Go(r[t], e);
		if (n?.length) return n;
	}
	return document.querySelectorAll(Ao);
}
function Yo(e, t, n = "shadowRootQuerySelector", r = "querySelector") {
	let i = Vo(t, (e) => {
		if (e.pop().length) throw SyntaxError(function(e, t) {
			return `${e} must be used with a selector ending in a shadowRoot (${Oo}). If you don't want to select a shadowRoot, use ${t} instead.`;
		}(n, r));
		return e;
	}), a = i.length;
	for (let t = 0; t < a; t++) {
		let n = Ko(i[t], e);
		if (n) return n;
	}
	return null;
}
var Xo = (e, t) => {
	let n = e.querySelectorAll(t);
	if (n.length) return n;
	if (e instanceof Element && e.shadowRoot) {
		let n = Xo(e.shadowRoot, t);
		if (n.length) return n;
	}
	let r = Array.from(e.querySelectorAll("*"));
	for (let e of r) {
		let n = Xo(e, t);
		if (n.length) return n;
	}
	return document.querySelectorAll(Ao);
}, Zo = (e, t, n, r, i) => to(() => Xo(e, t), (e) => !!e.length, {
	retries: n,
	delay: r,
	shouldReject: i
});
function Qo(e, t, n) {
	return Do(this, void 0, void 0, function* () {
		return yield function(e, t, n, r, i) {
			return Do(this, void 0, void 0, function* () {
				return to(() => qo(e, t, "asyncQuerySelector", "asyncShadowRootQuerySelector"), (e) => !!e, {
					retries: n,
					delay: r,
					shouldReject: i
				});
			});
		}(...Bo(e, t, n));
	});
}
function $o(e, t, n) {
	return Do(this, void 0, void 0, function* () {
		return function(e, t, n, r, i) {
			return Do(this, void 0, void 0, function* () {
				return to(() => Jo(e, t, "asyncQuerySelectorAll"), (e) => !!e.length, {
					retries: n,
					delay: r,
					shouldReject: i
				});
			});
		}(...Bo(e, t, n));
	});
}
function es(e, t, n) {
	return Do(this, void 0, void 0, function* () {
		return function(e, t, n, r, i) {
			return Do(this, void 0, void 0, function* () {
				return to(() => Yo(e, t, "asyncShadowRootQuerySelector", "asyncQuerySelector"), (e) => !!e, {
					retries: n,
					delay: r,
					shouldReject: i
				});
			});
		}(...Bo(e, t, n));
	});
}
var ts = class e {
	constructor(e, t) {
		e instanceof Node || e instanceof Promise ? (this._element = e, this._asyncParams = Object.assign({
			retries: jo,
			delay: Mo,
			shouldReject: No
		}, t || {})) : (this._element = document, this._asyncParams = Object.assign({
			retries: jo,
			delay: Mo,
			shouldReject: No
		}, e || {}));
	}
	get element() {
		return Uo(this._element).then((e) => {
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
		let t = Uo(this._element).then((e) => {
			if (e instanceof Document || e instanceof ShadowRoot || e === null || e instanceof NodeList && e.length === 0) {
				if (!this._asyncParams.shouldReject) return null;
				throw SyntaxError("The \"$\" method can only be called in an element with a ShadowRoot.");
			}
			return e instanceof NodeList ? es(e[0], Oo, this._asyncParams) : es(e, Oo, this._asyncParams);
		});
		return new e(t, this._asyncParams);
	}
	get all() {
		return Uo(this._element).then((e) => {
			if (e instanceof NodeList) {
				if (e.length === 0 && this._asyncParams.shouldReject) throw SyntaxError("The \"all\" method can only be called in a valid element.");
				return e;
			}
			if (!this._asyncParams.shouldReject) return document.querySelectorAll(Ao);
			throw SyntaxError("The \"all\" method can only be called in a NodeList element.");
		});
	}
	get asyncParams() {
		return this._asyncParams;
	}
	eq(e) {
		return Do(this, void 0, void 0, function* () {
			return Uo(this._element).then((t) => {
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
		let n = Uo(this._element).then((e) => {
			if (e === null || e instanceof NodeList && e.length === 0) {
				if (!this._asyncParams.shouldReject) return null;
				throw SyntaxError("The \"query\" method can only be called from a defined element.");
			}
			return e instanceof NodeList ? $o(e[0], t, this._asyncParams) : $o(e, t, this._asyncParams);
		});
		return new e(n, this._asyncParams);
	}
	deepQuery(t) {
		let n = Uo(this._element).then((e) => {
			if (e === null || e instanceof NodeList && e.length === 0) {
				if (!this._asyncParams.shouldReject) return null;
				throw SyntaxError("The \"deepQuery\" method can only be called from a defined element.");
			}
			return e instanceof NodeList ? Promise.race(Array.from(e).map((e) => Zo(e, t, this._asyncParams.retries, this._asyncParams.delay, this._asyncParams.shouldReject))) : Zo(e, t, this._asyncParams.retries, this._asyncParams.delay, this._asyncParams.shouldReject);
		});
		return new e(n, this._asyncParams);
	}
};
// node_modules/.pnpm/home-assistant-query-selector@8.0.0_shadow-dom-selector@6.2.4_get-promisable-result@2.1.1_/node_modules/home-assistant-query-selector/dist/esm/index.js
function ns(e, t, n, r) {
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
			e.done ? i(e.value) : (t = e.value, t instanceof n ? t : new n(function(e) {
				e(t);
			})).then(o, s);
		}
		c((r = r.apply(e, t || [])).next());
	});
}
var rs = "$", is = {
	retries: 100,
	delay: 50,
	shouldReject: !1
}, as, os, X, ss, Z;
(function(e) {
	e.HOME_ASSISTANT = "HOME_ASSISTANT", e.HOME_ASSISTANT_MAIN = "HOME_ASSISTANT_MAIN", e.HA_DRAWER = "HA_DRAWER", e.HA_SIDEBAR = "HA_SIDEBAR", e.PARTIAL_PANEL_RESOLVER = "PARTIAL_PANEL_RESOLVER";
})(as ||= {}), function(e) {
	e.HA_PANEL_LOVELACE = "HA_PANEL_LOVELACE", e.HUI_ROOT = "HUI_ROOT", e.HEADER = "HEADER", e.HUI_VIEW = "HUI_VIEW";
}(os ||= {}), function(e) {
	e.HA_MORE_INFO_DIALOG = "HA_MORE_INFO_DIALOG", e.HA_DIALOG = "HA_DIALOG", e.HA_DIALOG_CONTENT = "HA_DIALOG_CONTENT", e.HA_MORE_INFO_DIALOG_INFO = "HA_MORE_INFO_DIALOG_INFO", e.HA_DIALOG_MORE_INFO_HISTORY_AND_LOGBOOK = "HA_DIALOG_MORE_INFO_HISTORY_AND_LOGBOOK", e.HA_DIALOG_MORE_INFO_SETTINGS = "HA_DIALOG_MORE_INFO_SETTINGS";
}(X ||= {}), function(e) {
	e.ON_LISTEN = "onListen", e.ON_PANEL_LOAD = "onPanelLoad", e.ON_LOVELACE_PANEL_LOAD = "onLovelacePanelLoad", e.ON_MORE_INFO_DIALOG_OPEN = "onMoreInfoDialogOpen", e.ON_HISTORY_AND_LOGBOOK_DIALOG_OPEN = "onHistoryAndLogBookDialogOpen", e.ON_SETTINGS_DIALOG_OPEN = "onSettingsDialogOpen";
}(ss ||= {}), function(e) {
	e.HOME_ASSISTANT = "home-assistant", e.HOME_ASSISTANT_MAIN = "home-assistant-main", e.HA_DRAWER = "ha-drawer", e.HA_SIDEBAR = "ha-sidebar", e.PARTIAL_PANEL_RESOLVER = "partial-panel-resolver", e.HA_PANEL_LOVELACE = "ha-panel-lovelace", e.HUI_ROOT = "hui-root", e.HEADER = ".header", e.HUI_VIEW = "hui-view", e.HA_MORE_INFO_DIALOG = "ha-more-info-dialog", e.HA_DIALOG = "ha-dialog", e.HA_ADAPTATIVE_DIALOG = "ha-adaptive-dialog", e.HA_DIALOG_CONTENT = ".content", e.HA_MORE_INFO_DIALOG_INFO = "ha-more-info-info", e.HA_DIALOG_MORE_INFO_HISTORY_AND_LOGBOOK = "ha-more-info-history-and-logbook", e.HA_DIALOG_MORE_INFO_SETTINGS = "ha-more-info-settings", e.DIV = "div", e.FIRST_CHILD = ":scope > *";
}(Z ||= {});
var cs = { [as.HOME_ASSISTANT]: {
	selector: Z.HOME_ASSISTANT,
	children: { shadowRoot: {
		selector: rs,
		children: { [as.HOME_ASSISTANT_MAIN]: {
			selector: Z.HOME_ASSISTANT_MAIN,
			children: { shadowRoot: {
				selector: rs,
				children: { [as.HA_DRAWER]: {
					selector: Z.HA_DRAWER,
					children: {
						[as.HA_SIDEBAR]: {
							selector: Z.HA_SIDEBAR,
							children: { shadowRoot: { selector: rs } }
						},
						[as.PARTIAL_PANEL_RESOLVER]: { selector: Z.PARTIAL_PANEL_RESOLVER }
					}
				} }
			} }
		} }
	} }
} }, ls = { [os.HA_PANEL_LOVELACE]: {
	selector: Z.HA_PANEL_LOVELACE,
	children: { shadowRoot: {
		selector: rs,
		children: { [os.HUI_ROOT]: {
			selector: Z.HUI_ROOT,
			children: { shadowRoot: {
				selector: rs,
				children: {
					[os.HEADER]: { selector: Z.HEADER },
					[os.HUI_VIEW]: { selector: Z.HUI_VIEW }
				}
			} }
		} }
	} }
} }, us = { shadowRoot: {
	selector: rs,
	children: { [X.HA_MORE_INFO_DIALOG]: {
		selector: Z.HA_MORE_INFO_DIALOG,
		children: { shadowRoot: {
			selector: rs,
			children: { [X.HA_DIALOG]: {
				selector: `${Z.HA_ADAPTATIVE_DIALOG}, ${Z.HA_DIALOG}`,
				children: { [X.HA_DIALOG_CONTENT]: {
					selector: Z.HA_DIALOG_CONTENT,
					children: {
						[X.HA_MORE_INFO_DIALOG_INFO]: { selector: Z.HA_MORE_INFO_DIALOG_INFO },
						[X.HA_DIALOG_MORE_INFO_HISTORY_AND_LOGBOOK]: { selector: Z.HA_DIALOG_MORE_INFO_HISTORY_AND_LOGBOOK },
						[X.HA_DIALOG_MORE_INFO_SETTINGS]: { selector: Z.HA_DIALOG_MORE_INFO_SETTINGS }
					}
				} }
			} }
		} }
	} }
} }, ds = (e, t, n, r = !1) => Object.entries(t || {}).reduce((t, i) => {
	let [a, o] = i;
	if (o.selector === rs && n) return o.children ? Object.assign(Object.assign({}, t), ds(e, o.children, n, !0)) : t;
	let s = n ? n.then((t) => {
		return t ? Qo(t, (n = o.selector, r ? "$ " + n : n), e) : null;
		var n;
	}) : Qo(o.selector, e);
	return t[a] = {
		element: s,
		children: ds(e, o.children, s),
		selector: new ts(s, e)
	}, t;
}, {}), fs = (e, t) => {
	let n = Object.entries(t);
	for (let t of n) {
		if (t[0] === e) return t[1];
		{
			let n = fs(e, t[1].children);
			if (n) return n;
		}
	}
}, ps = (e, t) => Object.keys(e).reduce((e, n) => {
	let r = fs(n, t);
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
}, {}), ms = class {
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
}, hs = new class extends ms {
	constructor(e = {}) {
		super(), this._config = Object.assign(Object.assign({}, is), e);
	}
	_dispatchEvent(e, t) {
		return ns(this, void 0, void 0, function* () {
			this.dispatchEvent(new CustomEvent(e, { detail: t }));
		});
	}
	_updateDialogElements() {
		return ns(this, arguments, void 0, function* (e = X.HA_MORE_INFO_DIALOG_INFO) {
			let t = {
				[X.HA_MORE_INFO_DIALOG_INFO]: ss.ON_MORE_INFO_DIALOG_OPEN,
				[X.HA_DIALOG_MORE_INFO_HISTORY_AND_LOGBOOK]: ss.ON_HISTORY_AND_LOGBOOK_DIALOG_OPEN,
				[X.HA_DIALOG_MORE_INFO_SETTINGS]: ss.ON_SETTINGS_DIALOG_OPEN
			};
			this._dialogTree = ds(this._config, us, this._haRootElements.HOME_ASSISTANT.element);
			let n = ps(X, this._dialogTree);
			this._haDialogElements = ((e, t) => [
				X.HA_MORE_INFO_DIALOG,
				X.HA_DIALOG,
				X.HA_DIALOG_CONTENT,
				t
			].reduce((t, n) => (t[n] = e[n], t), {}))(n, e);
			let r = yield n.HA_DIALOG_CONTENT.element, i = yield n.HA_MORE_INFO_DIALOG.element;
			i && (this._dialogsChildrenObserver.disconnect(), this._dialogsChildrenObserver.observe(i.shadowRoot, { childList: !0 })), r && (this._dialogsContentObserver.disconnect(), this._dialogsContentObserver.observe(r, { childList: !0 })), this._dispatchEvent(t[e], this._haDialogElements);
		});
	}
	_updateRootElements() {
		this._homeAssistantRootTree = ds(this._config, cs), this._haRootElements = ps(as, this._homeAssistantRootTree), this._haRootElements[as.HOME_ASSISTANT].selector.$.element.then((e) => {
			this._dialogsObserver.disconnect(), this._dialogsObserver.observe(e, { childList: !0 });
		}), this._haRootElements[as.PARTIAL_PANEL_RESOLVER].element.then((e) => {
			this._panelResolverObserver.disconnect(), e && this._panelResolverObserver.observe(e, {
				subtree: !0,
				childList: !0
			});
		}), this._dispatchEvent(ss.ON_LISTEN, this._haRootElements), this._dispatchEvent(ss.ON_PANEL_LOAD, this._haRootElements);
	}
	_updateLovelaceElements() {
		return ns(this, void 0, void 0, function* () {
			this._homeAssistantResolverTree = ds(this._config, ls, this._haRootElements[as.HA_DRAWER].element), this._haResolverElements = ps(os, this._homeAssistantResolverTree);
			let e = yield this._haResolverElements[os.HA_PANEL_LOVELACE].element;
			yield this._haResolverElements[os.HUI_ROOT].element, e && (this._lovelaceObserver.observe(e.shadowRoot, { childList: !0 }), this._dispatchEvent(ss.ON_LOVELACE_PANEL_LOAD, Object.assign(Object.assign({}, this._haRootElements), this._haResolverElements)));
		});
	}
	_watchDialogs(e) {
		e.forEach(({ addedNodes: e }) => {
			e.forEach((e) => {
				e instanceof Element && e.localName === Z.HA_MORE_INFO_DIALOG && this._updateDialogElements();
			});
		});
	}
	_watchDialogsChildren(e) {
		e.forEach(({ addedNodes: e }) => {
			e.forEach((e) => {
				let t = [`${Z.HA_DIALOG}`, `${Z.HA_ADAPTATIVE_DIALOG}`];
				e instanceof Element && t.includes(e.localName) && this._updateDialogElements();
			});
		});
	}
	_watchDialogsContent(e) {
		e.forEach(({ addedNodes: e }) => {
			e.forEach((e) => {
				let t = {
					[Z.HA_MORE_INFO_DIALOG_INFO]: X.HA_MORE_INFO_DIALOG_INFO,
					[Z.HA_DIALOG_MORE_INFO_HISTORY_AND_LOGBOOK]: X.HA_DIALOG_MORE_INFO_HISTORY_AND_LOGBOOK,
					[Z.HA_DIALOG_MORE_INFO_SETTINGS]: X.HA_DIALOG_MORE_INFO_SETTINGS
				};
				if (e instanceof Element && e.localName) {
					if (e.localName === Z.DIV) {
						let n = e.querySelector(Z.FIRST_CHILD);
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
				this._dispatchEvent(ss.ON_PANEL_LOAD, this._haRootElements), e instanceof Element && e.localName === Z.HA_PANEL_LOVELACE && this._updateLovelaceElements();
			});
		});
	}
	_watchLovelace(e) {
		e.forEach(({ addedNodes: e }) => {
			e.forEach((e) => {
				e instanceof Element && e.localName === Z.HUI_ROOT && this._updateLovelaceElements();
			});
		});
	}
	listen() {
		this._watchDialogsBinded = this._watchDialogs.bind(this), this._watchDialogsChildrenBinded = this._watchDialogsChildren.bind(this), this._watchDialogsContentBinded = this._watchDialogsContent.bind(this), this._watchDashboardsBinded = this._watchDashboards.bind(this), this._watchLovelaceBinded = this._watchLovelace.bind(this), this._dialogsObserver = new MutationObserver(this._watchDialogsBinded), this._dialogsChildrenObserver = new MutationObserver(this._watchDialogsChildrenBinded), this._dialogsContentObserver = new MutationObserver(this._watchDialogsContentBinded), this._panelResolverObserver = new MutationObserver(this._watchDashboardsBinded), this._lovelaceObserver = new MutationObserver(this._watchLovelaceBinded), this._updateRootElements(), this._updateLovelaceElements();
	}
	addEventListener(e, t, n) {
		super.addEventListener(e, t, n);
	}
}(), gs = {};
hs.addEventListener("onLovelacePanelLoad", ({ detail: e }) => {
	e.HUI_ROOT.element.then((e) => {
		let t = e?.lovelace;
		t?.config && (gs = t.config["expander-card"] || {});
	}).catch(() => {
		gs = {};
	}).finally(() => {
		document.body.dispatchEvent(new CustomEvent("expander-card-raw-config-updated", {
			detail: { rawConfig: gs },
			bubbles: !0,
			composed: !0
		}));
	});
}), hs.listen();
var _s = () => gs, vs = (e) => e ? typeof e == "string" ? e : Object.entries(e).map(([e, t]) => Array.isArray(t) ? `${e} {\n${t.map((e) => {
	if (typeof e == "string") return `  ${e};`;
	let [t, n] = Object.entries(e)[0];
	return `  ${t}: ${n};`;
}).join("\n")}\n}` : null).filter((e) => e !== null).join("\n") : null, ys = {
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
}, bs = /* @__PURE__ */ Ui("<ha-ripple></ha-ripple>"), xs = /* @__PURE__ */ Ui("<button aria-label=\"Toggle button\"><ha-icon></ha-icon> <!></button>"), Ss = /* @__PURE__ */ Ui("<div id=\"id1\"><div id=\"id2\"><!></div> <!> <!></div>"), Cs = /* @__PURE__ */ Ui("<button><div> </div> <ha-icon></ha-icon> <ha-ripple></ha-ripple></button>"), ws = /* @__PURE__ */ Ui("<div><div></div></div>"), Ts = /* @__PURE__ */ Ui("<ha-card><!> <!> <!></ha-card>"), Es = {
	hash: "svelte-1jqiztq",
	code: ".expander-card.svelte-1jqiztq {display:var(--expander-card-display,block);gap:var(--gap);padding:var(--padding);background:var(--card-background,#fff);-webkit-tap-highlight-color:transparent;}.expander-card.animation.svelte-1jqiztq {transition:gap 0.35s ease, background-color var(--background-animation-duration, 0) ease;}.children-wrapper.svelte-1jqiztq {display:flex;flex-direction:column;}.children-wrapper.animation.opening.svelte-1jqiztq,\n    .children-wrapper.animation.closing.svelte-1jqiztq {overflow:hidden;}.children-container.animation.svelte-1jqiztq {transition:padding 0.35s ease, gap 0.35s ease;}.children-container.svelte-1jqiztq {padding:var(--child-padding);display:var(--expander-card-display,block);gap:var(--gap);}.clear.svelte-1jqiztq {background:none !important;background-color:transparent !important;border-style:none !important;box-shadow:none !important;}.title-card-header.svelte-1jqiztq {display:flex;align-items:center;justify-content:space-between;flex-direction:row;position:relative;}.title-card-header.clickable.svelte-1jqiztq {cursor:pointer;border-style:none;border-radius:var(--ha-card-border-radius, var(--ha-border-radius-lg));}.title-card-header-overlay.svelte-1jqiztq {display:block;}.title-card-container.svelte-1jqiztq {width:100%;padding:var(--title-padding);}.header.svelte-1jqiztq {display:flex;flex-direction:row;align-items:center;padding:0.85em 0.85em;background:var(--button-background);border-style:none;border-radius:var(--ha-card-border-radius, var(--ha-border-radius-lg));width:var(--header-width,auto);color:var(--header-color,#fff);cursor:pointer;position:relative;font-family:var(--ha-font-family-body);font-size:var(--ha-font-size-m);}.header-overlay.svelte-1jqiztq {position:absolute;top:0;right:0;margin:var(--overlay-margin);height:var(--expander-card-overlay-height, auto);z-index:1;}.title-card-header-overlay.clickable.svelte-1jqiztq  > .header-overlay:where(.svelte-1jqiztq) {width:calc(100% - var(--overlay-margin) * 2);justify-content:flex-end;}.title-card-header-overlay.clickable.svelte-1jqiztq > .title-card-container:where(.svelte-1jqiztq) {width:calc(100% - var(--overlay-margin) * 2);}.title.svelte-1jqiztq {width:100%;text-align:left;}.ico.animation.svelte-1jqiztq {transition-property:transform;transition-duration:0.35s;}.ico.svelte-1jqiztq {color:var(--arrow-color,var(--primary-text-color,#fff));}.flipped.svelte-1jqiztq {transform:rotate(var(--icon-rotate-degree,180deg));}"
};
function Ds(e, t) {
	Be(t, !0), Sa(e, Es);
	let n = Ra(t, "hass", 7), r = Ra(t, "preview", 7), i = Ra(t, "config", 7, ys), a = /* @__PURE__ */ A(!1), o = /* @__PURE__ */ A(null), s = /* @__PURE__ */ A(K(!!G(() => r()))), c = /* @__PURE__ */ A(K(!!G(() => r()))), l = /* @__PURE__ */ A(K(G(() => r() || (D(i()["show-button-users"]) ?? !0)))), u = /* @__PURE__ */ A("idle"), d = /* @__PURE__ */ A(null), f = /* @__PURE__ */ A(0), p = /* @__PURE__ */ A(0), m = /* @__PURE__ */ A(null), h = /* @__PURE__ */ A(null), g = /* @__PURE__ */ A(null), _ = /* @__PURE__ */ A(null), v = {}, y = {}, b = {}, x = /* @__PURE__ */ A(K({})), S = /* @__PURE__ */ A(K(_s())), C = /* @__PURE__ */ it(() => {
		let e = W(x).style, t = i().style, n = null;
		return e === void 0 ? t && (n = vs(t)) : n = typeof e == "string" ? e : typeof e == "object" && e ? vs(e) : String(e), n ? `<style>${n}</style>` : null;
	}), ee = /* @__PURE__ */ it(() => W(x).icon === void 0 ? i().icon : String(W(x).icon)), te = /* @__PURE__ */ it(() => W(x).title === void 0 ? i().title : String(W(x).title)), ne = /* @__PURE__ */ it(() => W(x)["arrow-color"] === void 0 ? i()["arrow-color"] : String(W(x)["arrow-color"])), re = G(() => i()["storage-id"]), ie = "expander-open-" + re;
	tn(() => {
		if (W(x).expanded === void 0 || G(() => r() && W(S)["preview-expanded"] !== !1)) return;
		let e = !!W(x).expanded;
		queueMicrotask(() => {
			e !== W(s) && ce(e);
		});
	}), tn(() => {
		if (r() !== W(c) && r() !== void 0) {
			if (j(c, r(), !0), W(c) && W(S)["preview-expanded"] !== !1) ue(!0), j(l, !0);
			else if (j(l, D(i()["show-button-users"]) ?? !0, !0), T("expanded")) {
				let e = G(() => W(x).expanded);
				e !== void 0 && ce(!!e);
			} else ae();
		}
	});
	let w = /* @__PURE__ */ it(() => W(s) && !r() && W(u) !== "closing");
	tn(() => {
		let e = (i()["auto-close"] ?? ys["auto-close"]) * 1e3;
		if (!Number.isFinite(e) || e <= 0 || e > 0x7fffffff) return;
		let t = W(m);
		if (!t || !W(w)) return;
		let n = i()["auto-close-pause-on-hover"] === !0, r = i()["auto-close-reset-on-interaction"] === !0, a = n || r ? new AbortController() : null, o = n && matchMedia("(hover: hover)").matches && t.matches(":hover"), s, c = () => {
			clearTimeout(s), o || (s = setTimeout(() => {
				t.isConnected && W(w) && ce(!1);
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
	function T(e) {
		let t = i().templates && Array.isArray(i().templates) ? i().templates.find((t) => t.template === e) : void 0;
		if (t && So(t.value_template)) return t;
	}
	function E(e) {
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
	function D(e) {
		if (e !== void 0) return n()?.user?.name !== void 0 && e.includes(n()?.user?.name);
	}
	function ae() {
		if (!T("expanded")) {
			if (D(i()["start-expanded-users"])) le(!0);
			else if (re === void 0) se();
			else try {
				let e = localStorage.getItem(ie);
				if (e === null) {
					se();
					return;
				}
				le(e ? e === "true" : W(s));
			} catch (e) {
				console.error(e), le(!1);
			}
		}
	}
	function se() {
		i().expanded === void 0 ? le(!1) : le(i().expanded);
	}
	function ce(e) {
		W(d) && (clearTimeout(W(d)), j(d, null));
		let t = e === void 0 ? !W(s) : e;
		i().animation ? (E(t), j(u, t ? "opening" : "closing", !0), t ? (ue(!0), j(d, setTimeout(() => {
			j(u, "idle"), j(d, null);
		}, 350), !0)) : j(d, setTimeout(() => {
			ue(!1), j(u, "idle"), j(d, null);
		}, 350), !0)) : le(t);
	}
	function le(e) {
		ue(e), E(e);
	}
	function ue(e) {
		if (j(s, e, !0), !r() && re !== void 0) try {
			localStorage.setItem(ie, W(s) ? "true" : "false");
		} catch (e) {
			console.error(e);
		}
		W(s) && W(f) === 0 && j(f, .35);
	}
	function de(e) {
		let t = e.detail?.rawConfig;
		t && JSON.stringify(t) !== JSON.stringify(W(S)) && j(S, t, !0);
	}
	function fe(e) {
		let t = e.detail?.["expander-card"]?.data;
		if (t?.["expander-card-id"] && t["expander-card-id"] === i()["expander-card-id"]) {
			if (t.action === "open" && !W(s)) {
				ce(!0);
				return;
			}
			if (t.action === "close" && W(s)) {
				ce(!1);
				return;
			}
			t.action === "toggle" && ce();
		}
	}
	function pe(e) {
		e.stopPropagation();
	}
	function me() {
		t.$$host.removeEventListener("card-updated", pe), document.body.removeEventListener("ll-custom", fe), document.body.removeEventListener("expander-card-raw-config-updated", de), Object.entries(b).forEach(([e, t]) => {
			t.then((t) => {
				t(), delete b[e];
			}).catch(() => {});
		}), Object.entries(y).forEach(([e, t]) => {
			t.then((t) => {
				t(), delete y[e];
			}).catch(() => {});
		}), Object.entries(v).forEach(([e, t]) => {
			t(), delete v[e];
		});
	}
	let he = (e) => {
		i().haptic && i().haptic !== "none" && Qa(e, i().haptic);
	}, ge, _e = !1, ve = 0, ye = 0, be = (e) => {
		W(_) && (W(_).disabled = !0), ge = e.target, ve = e.touches[0].clientX, ye = e.touches[0].clientY, _e = !1;
	}, xe = (e) => {
		let t = e.touches[0].clientX, n = e.touches[0].clientY;
		_e = Math.abs(t - ve) > 10 || Math.abs(n - ye) > 10;
	}, Se = () => {
		W(_) && (W(_).disabled = !1), ge = void 0, _e = !1;
	}, Ce = () => {
		W(_) && (W(_).disabled = !1);
	}, we = (e) => {
		!_e && ge === e.target && i()["title-card-clickable"] && (he(ge), ce(), j(a, !0), j(o, window.setTimeout(() => {
			j(a, !1), j(o, null);
		}, 100), !0), W(_) && (W(_).startPressAnimation && W(_).startPressAnimation(), W(_).endPressAnimation && W(_).endPressAnimation(), W(_)._startPress && W(_)._startPress(), W(_)._endPress && W(_)._endPress())), ge = void 0, _e = !1;
	}, Te = (e) => {
		for (let t of Object.values(i().variables ?? {})) So(t.value_template) ? y[t.variable] = Co(e, (n) => {
			wo(e, t.variable, n);
		}, t.value_template, { config: i() }) : wo(e, t.variable, t.value_template);
	}, Ee = (e) => {
		v["expander-card"] = Eo(e, "expander-card");
	}, De = () => {
		if (!i().templates) return;
		let e = Object.values(i().variables || {}).reduce((e, t) => (e[t.variable] = void 0, e), {}), t = xo({
			config: i(),
			expanderCard: {}
		}, e);
		Te(t), Ee(t), Object.values(i().templates || {}).forEach((e) => {
			So(e.value_template) ? b[e.template] = Co(t, (t) => {
				W(x)[e.template] = t;
			}, e.value_template, { config: i() }) : W(x)[e.template] = e.value_template;
		});
	};
	function Oe() {
		if (T("expanded")) return;
		let e = i()["min-width-expanded"], t = i()["max-width-expanded"], n = document.body.offsetWidth;
		e && t ? i().expanded = n >= e && n <= t : e ? i().expanded = n >= e : t && (i().expanded = n <= t);
	}
	function ke() {
		if (r() && W(S)["preview-expanded"] !== !1) ue(!0);
		else if (T("expanded")) {
			let e = G(() => W(x).expanded);
			le(e !== void 0 && !!e);
		} else ae();
	}
	function Ae() {
		if (i()["title-card-clickable"] && !i()["title-card-button-overlay"] && W(h)) return W(h);
		if (W(g)) return W(g);
	}
	ta(() => {
		De(), E(!1), Oe(), ke(), t.$$host.addEventListener("card-updated", pe), document.body.addEventListener("ll-custom", fe), document.body.addEventListener("expander-card-raw-config-updated", de);
		let e = Ae();
		return e && (e.addEventListener("touchstart", be, {
			passive: !0,
			capture: !0
		}), e.addEventListener("touchmove", xe, {
			passive: !0,
			capture: !0
		}), e.addEventListener("touchcancel", Se, {
			passive: !0,
			capture: !0
		}), e.addEventListener("touchend", Ce, {
			passive: !0,
			capture: !0
		}), e.addEventListener("touchend", we, {
			passive: !1,
			capture: !1
		})), i()["title-card-clickable"] && i()["title-card-button-overlay"] && W(h) && new ResizeObserver(() => {
			if (W(g) && W(h) && W(m)) {
				let e = W(h).getBoundingClientRect();
				j(p, e.height - parseFloat(getComputedStyle(W(g)).marginTop) - parseFloat(getComputedStyle(W(g)).marginBottom) + parseFloat(getComputedStyle(W(m)).paddingTop) + parseFloat(getComputedStyle(W(m)).paddingBottom));
			}
		}).observe(W(h)), me;
	});
	let je = (e) => {
		if (!W(a)) he(e.currentTarget), ce();
		else return e.preventDefault(), e.stopImmediatePropagation(), j(a, !1), W(o) && (clearTimeout(W(o)), j(o, null)), !1;
	};
	var Me = {
		get hass() {
			return n();
		},
		set hass(e) {
			n(e), I();
		},
		get preview() {
			return r();
		},
		set preview(e) {
			r(e), I();
		},
		get config() {
			return i();
		},
		set config(e = ys) {
			i(e), I();
		}
	}, Ne = Ts(), Pe = Or(Ne), Fe = (e) => {
		var t = Ss(), a = Or(t);
		Za(Or(a), {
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
		}), oe(a);
		var o = jr(a, 2), c = (e) => {
			var t = xs(), n = Or(t);
			ln(() => Aa(n, "icon", W(ee)));
			var r = jr(n, 2), a = (e) => {
				var t = bs();
				Fa(t, (e) => j(_, e), () => W(_)), Y(e, t);
			};
			na(r, (e) => {
				(!i()["title-card-clickable"] || i()["title-card-button-overlay"]) && e(a);
			}), oe(t), Fa(t, (e) => j(g, e), () => W(g)), ln(() => {
				Ta(t, `--overlay-margin:${i()["overlay-margin"] ?? ""}; --button-background:${i()["button-background"] ?? ""}; --header-color:${i()["header-color"] ?? ""};`), Ca(t, 1, `header ${i()["title-card-button-overlay"] ? " header-overlay" : ""}${W(s) ? " open" : " close"}${i().animation ? " animation " + W(u) : ""}`, "svelte-1jqiztq"), Ta(n, `--arrow-color:${W(ne) ?? ""}`), Ca(n, 1, `ico${W(s) && W(u) !== "closing" ? " flipped open" : " close"}${i().animation ? " animation " + W(u) : ""}`, "svelte-1jqiztq");
			}), Mi("click", t, function(...e) {
				(!i()["title-card-clickable"] || i()["title-card-button-overlay"] ? je : null)?.apply(this, e);
			}), Y(e, t);
		};
		na(o, (e) => {
			W(l) && e(c);
		});
		var d = jr(o, 2), f = (e) => {
			var t = bs();
			Fa(t, (e) => j(_, e), () => W(_)), Y(e, t);
		};
		na(d, (e) => {
			i()["title-card-clickable"] && !i()["title-card-button-overlay"] && e(f);
		}), oe(t), Fa(t, (e) => j(h, e), () => W(h)), ln(() => {
			Ca(t, 1, `title-card-header${i()["title-card-button-overlay"] ? "-overlay" : ""}${W(s) ? " open" : " close"}${i().animation ? " animation " + W(u) : ""}${i()["title-card-clickable"] ? " clickable" : ""}`, "svelte-1jqiztq"), ka(t, "role", i()["title-card-clickable"] && !i()["title-card-button-overlay"] ? "button" : void 0), Ca(a, 1, `title-card-container${W(s) ? " open" : " close"}${i().animation ? " animation " + W(u) : ""}`, "svelte-1jqiztq"), Ta(a, `--title-padding:${(i()["title-card-padding"] ? i()["title-card-padding"] : "0px") ?? ""};`);
		}), Mi("click", t, function(...e) {
			(i()["title-card-clickable"] && !i()["title-card-button-overlay"] ? je : null)?.apply(this, e);
		}), Y(e, t);
	}, Ie = (e) => {
		var t = Wi(), n = kr(t), r = (e) => {
			var t = Cs(), n = Or(t), r = Ar(n, !0), a = jr(n, 2);
			ln(() => Aa(a, "icon", W(ee))), Fa(jr(a, 2), (e) => j(_, e), () => W(_)), oe(t), Fa(t, (e) => j(g, e), () => W(g)), ln(() => {
				Ca(t, 1, `header${W(s) ? " open" : " close"}${i().animation ? " animation " + W(u) : ""}`, "svelte-1jqiztq"), Ta(t, `--header-width:100%; --button-background:${i()["button-background"] ?? ""};--header-color:${i()["header-color"] ?? ""};`), Ca(n, 1, `primary title${W(s) ? " open" : " close"}`, "svelte-1jqiztq"), qi(r, W(te)), Ta(a, `--arrow-color:${W(ne) ?? ""}`), Ca(a, 1, `ico${W(s) && W(u) !== "closing" ? " flipped open" : " close"}${i().animation ? " animation " + W(u) : ""}`, "svelte-1jqiztq");
			}), Mi("click", t, je), Y(e, t);
		};
		na(n, (e) => {
			W(l) && e(r);
		}), Y(e, t);
	};
	na(Pe, (e) => {
		i()["title-card"] ? e(Fe) : e(Ie, -1);
	});
	var Le = jr(Pe, 2), Re = (e) => {
		var t = ws(), a = Or(t);
		ha(a, 20, () => i().cards, (e) => e, (e, t) => {
			{
				let a = /* @__PURE__ */ it(() => W(s) && r());
				Za(e, {
					get hass() {
						return n();
					},
					get preview() {
						return W(a);
					},
					get config() {
						return t;
					},
					get marginTop() {
						return i()["child-margin-top"];
					},
					get open() {
						return W(s);
					},
					get animation() {
						return i().animation;
					},
					get animationState() {
						return W(u);
					},
					get clearCardCss() {
						return i()["clear-children"];
					}
				});
			}
		}), oe(a), oe(t), ln(() => {
			Ca(t, 1, `children-wrapper ${i().animation ? "animation " + W(u) : ""}${W(s) ? " open" : " close"}`, "svelte-1jqiztq"), Ta(a, `--expander-card-display:${i()["expander-card-display"] ?? ""};
                --gap:${(W(s) && W(u) !== "closing" ? i()["expanded-gap"] : i().gap) ?? ""};
                --child-padding:${(W(s) && W(u) !== "closing" ? i()["child-padding"] : "0px") ?? ""};`), Ca(a, 1, `children-container${W(s) ? " open" : " close"}${i().animation ? " animation " + W(u) : ""}`, "svelte-1jqiztq");
		}), Y(e, t);
	};
	na(Le, (e) => {
		i().cards && e(Re);
	});
	var O = jr(Le, 2), ze = (e) => {
		var t = Wi();
		xa(kr(t), () => W(C)), Y(e, t);
	};
	return na(O, (e) => {
		W(C) && e(ze);
	}), oe(Ne), Fa(Ne, (e) => j(m, e), () => W(m)), ln(() => {
		Ca(Ne, 1, `expander-card${i().clear ? " clear" : ""}${W(s) ? " open" : " close"} ${W(u)}${i().animation ? " animation " + W(u) : ""}`, "svelte-1jqiztq"), Ta(Ne, `--expander-card-display:${i()["expander-card-display"] ?? ""};
     --gap:${(W(s) && W(u) !== "closing" ? i()["expanded-gap"] : i().gap) ?? ""}; --padding:${i().padding ?? ""};
     --expander-state:${W(s) ?? ""};
     --icon-rotate-degree:${i()["icon-rotate-degree"] ?? ""};
     --card-background:${(W(s) && W(u) !== "closing" && i()["expander-card-background-expanded"] ? i()["expander-card-background-expanded"] : i()["expander-card-background"]) ?? ""};
     --background-animation-duration:${W(f) ?? ""}s;
     --expander-card-overlay-height:${W(p) ? `${W(p)}px` : "auto"};
    `);
	}), Y(e, Ne), Ve(Me);
}
Ni(["click"]), customElements.define("expander-card", Wa(Ds, {
	hass: {},
	preview: {},
	config: {}
}, [], [], { mode: "open" }, (e) => class extends e {
	config;
	static async getConfigElement() {
		return await Ti(), document.createElement("expander-card-editor");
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
			...ys,
			...e
		};
	}
}));
// package.json
var Os = "7.4.0", ks = globalThis, As = ks.ShadowRoot && (ks.ShadyCSS === void 0 || ks.ShadyCSS.nativeShadow) && "adoptedStyleSheets" in Document.prototype && "replace" in CSSStyleSheet.prototype, js = Symbol(), Ms = /* @__PURE__ */ new WeakMap(), Ns = class {
	constructor(e, t, n) {
		if (this._$cssResult$ = !0, n !== js) throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");
		this.cssText = e, this.t = t;
	}
	get styleSheet() {
		let e = this.o, t = this.t;
		if (As && e === void 0) {
			let n = t !== void 0 && t.length === 1;
			n && (e = Ms.get(t)), e === void 0 && ((this.o = e = new CSSStyleSheet()).replaceSync(this.cssText), n && Ms.set(t, e));
		}
		return e;
	}
	toString() {
		return this.cssText;
	}
}, Ps = (e) => new Ns(typeof e == "string" ? e : e + "", void 0, js), Fs = (e, ...t) => new Ns(e.length === 1 ? e[0] : t.reduce((t, n, r) => t + ((e) => {
	if (!0 === e._$cssResult$) return e.cssText;
	if (typeof e == "number") return e;
	throw Error("Value passed to 'css' function must be a 'css' function result: " + e + ". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.");
})(n) + e[r + 1], e[0]), e, js), Is = (e, t) => {
	if (As) e.adoptedStyleSheets = t.map((e) => e instanceof CSSStyleSheet ? e : e.styleSheet);
	else for (let n of t) {
		let t = document.createElement("style"), r = ks.litNonce;
		r !== void 0 && t.setAttribute("nonce", r), t.textContent = n.cssText, e.appendChild(t);
	}
}, Ls = As ? (e) => e : (e) => e instanceof CSSStyleSheet ? ((e) => {
	let t = "";
	for (let n of e.cssRules) t += n.cssText;
	return Ps(t);
})(e) : e, { is: Rs, defineProperty: zs, getOwnPropertyDescriptor: Bs, getOwnPropertyNames: Vs, getOwnPropertySymbols: Hs, getPrototypeOf: Us } = Object, Ws = globalThis, Gs = Ws.trustedTypes, Ks = Gs ? Gs.emptyScript : "", qs = Ws.reactiveElementPolyfillSupport, Js = (e, t) => e, Ys = {
	toAttribute(e, t) {
		switch (t) {
			case Boolean:
				e = e ? Ks : null;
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
}, Xs = (e, t) => !Rs(e, t), Zs = {
	attribute: !0,
	type: String,
	converter: Ys,
	reflect: !1,
	useDefault: !1,
	hasChanged: Xs
};
Symbol.metadata ??= Symbol("metadata"), Ws.litPropertyMetadata ??= /* @__PURE__ */ new WeakMap();
var Qs = class extends HTMLElement {
	static addInitializer(e) {
		this._$Ei(), (this.l ??= []).push(e);
	}
	static get observedAttributes() {
		return this.finalize(), this._$Eh && [...this._$Eh.keys()];
	}
	static createProperty(e, t = Zs) {
		if (t.state && (t.attribute = !1), this._$Ei(), this.prototype.hasOwnProperty(e) && ((t = Object.create(t)).wrapped = !0), this.elementProperties.set(e, t), !t.noAccessor) {
			let n = Symbol(), r = this.getPropertyDescriptor(e, n, t);
			r !== void 0 && zs(this.prototype, e, r);
		}
	}
	static getPropertyDescriptor(e, t, n) {
		let { get: r, set: i } = Bs(this.prototype, e) ?? {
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
		return this.elementProperties.get(e) ?? Zs;
	}
	static _$Ei() {
		if (this.hasOwnProperty(Js("elementProperties"))) return;
		let e = Us(this);
		e.finalize(), e.l !== void 0 && (this.l = [...e.l]), this.elementProperties = new Map(e.elementProperties);
	}
	static finalize() {
		if (this.hasOwnProperty(Js("finalized"))) return;
		if (this.finalized = !0, this._$Ei(), this.hasOwnProperty(Js("properties"))) {
			let e = this.properties, t = [...Vs(e), ...Hs(e)];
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
			for (let e of n) t.unshift(Ls(e));
		} else e !== void 0 && t.push(Ls(e));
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
		return Is(e, this.constructor.elementStyles), e;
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
			let i = (n.converter?.toAttribute === void 0 ? Ys : n.converter).toAttribute(t, n.type);
			this._$Em = e, i == null ? this.removeAttribute(r) : this.setAttribute(r, i), this._$Em = null;
		}
	}
	_$AK(e, t) {
		let n = this.constructor, r = n._$Eh.get(e);
		if (r !== void 0 && this._$Em !== r) {
			let e = n.getPropertyOptions(r), i = typeof e.converter == "function" ? { fromAttribute: e.converter } : e.converter?.fromAttribute === void 0 ? Ys : e.converter;
			this._$Em = r;
			let a = i.fromAttribute(t, e.type);
			this[r] = a ?? this._$Ej?.get(r) ?? a, this._$Em = null;
		}
	}
	requestUpdate(e, t, n, r = !1, i) {
		if (e !== void 0) {
			let a = this.constructor;
			if (!1 === r && (i = this[e]), n ??= a.getPropertyOptions(e), !((n.hasChanged ?? Xs)(i, t) || n.useDefault && n.reflect && i === this._$Ej?.get(e) && !this.hasAttribute(a._$Eu(e, n)))) return;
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
			e = this.shouldUpdate(t), e ? (this.willUpdate(t), this._$EO?.forEach((e) => e.hostUpdate?.()), this.update(t)) : this._$EM();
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
Qs.elementStyles = [], Qs.shadowRootOptions = { mode: "open" }, Qs[Js("elementProperties")] = /* @__PURE__ */ new Map(), Qs[Js("finalized")] = /* @__PURE__ */ new Map(), qs?.({ ReactiveElement: Qs }), (Ws.reactiveElementVersions ??= []).push("2.1.2");
// node_modules/.pnpm/lit-html@3.3.3/node_modules/lit-html/lit-html.js
var $s = globalThis, ec = (e) => e, tc = $s.trustedTypes, nc = tc ? tc.createPolicy("lit-html", { createHTML: (e) => e }) : void 0, rc = "$lit$", ic = `lit$${Math.random().toFixed(9).slice(2)}$`, ac = "?" + ic, oc = `<${ac}>`, sc = document, cc = () => sc.createComment(""), lc = (e) => e === null || typeof e != "object" && typeof e != "function", uc = Array.isArray, dc = (e) => uc(e) || typeof e?.[Symbol.iterator] == "function", fc = "[ 	\n\f\r]", pc = /<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g, mc = /-->/g, hc = />/g, gc = RegExp(`>|${fc}(?:([^\\s"'>=/]+)(${fc}*=${fc}*(?:[^ \t\n\f\r"'\`<>=]|("|')|))|$)`, "g"), _c = /'/g, vc = /"/g, yc = /^(?:script|style|textarea|title)$/i, bc = ((e) => (t, ...n) => ({
	_$litType$: e,
	strings: t,
	values: n
}))(1), xc = Symbol.for("lit-noChange"), Q = Symbol.for("lit-nothing"), Sc = /* @__PURE__ */ new WeakMap(), Cc = sc.createTreeWalker(sc, 129);
function wc(e, t) {
	if (!uc(e) || !e.hasOwnProperty("raw")) throw Error("invalid template strings array");
	return nc === void 0 ? t : nc.createHTML(t);
}
var Tc = (e, t) => {
	let n = e.length - 1, r = [], i, a = t === 2 ? "<svg>" : t === 3 ? "<math>" : "", o = pc;
	for (let t = 0; t < n; t++) {
		let n = e[t], s, c, l = -1, u = 0;
		for (; u < n.length && (o.lastIndex = u, c = o.exec(n), c !== null);) u = o.lastIndex, o === pc ? c[1] === "!--" ? o = mc : c[1] === void 0 ? c[2] === void 0 ? c[3] !== void 0 && (o = gc) : (yc.test(c[2]) && (i = RegExp("</" + c[2], "g")), o = gc) : o = hc : o === gc ? c[0] === ">" ? (o = i ?? pc, l = -1) : c[1] === void 0 ? l = -2 : (l = o.lastIndex - c[2].length, s = c[1], o = c[3] === void 0 ? gc : c[3] === "\"" ? vc : _c) : o === vc || o === _c ? o = gc : o === mc || o === hc ? o = pc : (o = gc, i = void 0);
		let d = o === gc && e[t + 1].startsWith("/>") ? " " : "";
		a += o === pc ? n + oc : l >= 0 ? (r.push(s), n.slice(0, l) + rc + n.slice(l) + ic + d) : n + ic + (l === -2 ? t : d);
	}
	return [wc(e, a + (e[n] || "<?>") + (t === 2 ? "</svg>" : t === 3 ? "</math>" : "")), r];
}, Ec = class e {
	constructor({ strings: t, _$litType$: n }, r) {
		let i;
		this.parts = [];
		let a = 0, o = 0, s = t.length - 1, c = this.parts, [l, u] = Tc(t, n);
		if (this.el = e.createElement(l, r), Cc.currentNode = this.el.content, n === 2 || n === 3) {
			let e = this.el.content.firstChild;
			e.replaceWith(...e.childNodes);
		}
		for (; (i = Cc.nextNode()) !== null && c.length < s;) {
			if (i.nodeType === 1) {
				if (i.hasAttributes()) for (let e of i.getAttributeNames()) if (e.endsWith(rc)) {
					let t = u[o++], n = i.getAttribute(e).split(ic), r = /([.?@])?(.*)/.exec(t);
					c.push({
						type: 1,
						index: a,
						name: r[2],
						strings: n,
						ctor: r[1] === "." ? jc : r[1] === "?" ? Mc : r[1] === "@" ? Nc : Ac
					}), i.removeAttribute(e);
				} else e.startsWith(ic) && (c.push({
					type: 6,
					index: a
				}), i.removeAttribute(e));
				if (yc.test(i.tagName)) {
					let e = i.textContent.split(ic), t = e.length - 1;
					if (t > 0) {
						i.textContent = tc ? tc.emptyScript : "";
						for (let n = 0; n < t; n++) i.append(e[n], cc()), Cc.nextNode(), c.push({
							type: 2,
							index: ++a
						});
						i.append(e[t], cc());
					}
				}
			} else if (i.nodeType === 8) {
				if (i.data === ac) c.push({
					type: 2,
					index: a
				});
				else {
					let e = -1;
					for (; (e = i.data.indexOf(ic, e + 1)) !== -1;) c.push({
						type: 7,
						index: a
					}), e += ic.length - 1;
				}
			}
			a++;
		}
	}
	static createElement(e, t) {
		let n = sc.createElement("template");
		return n.innerHTML = e, n;
	}
};
function Dc(e, t, n = e, r) {
	if (t === xc) return t;
	let i = r === void 0 ? n._$Cl : n._$Co?.[r], a = lc(t) ? void 0 : t._$litDirective$;
	return i?.constructor !== a && (i?._$AO?.(!1), a === void 0 ? i = void 0 : (i = new a(e), i._$AT(e, n, r)), r === void 0 ? n._$Cl = i : (n._$Co ??= [])[r] = i), i !== void 0 && (t = Dc(e, i._$AS(e, t.values), i, r)), t;
}
var Oc = class {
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
		let { el: { content: t }, parts: n } = this._$AD, r = (e?.creationScope ?? sc).importNode(t, !0);
		Cc.currentNode = r;
		let i = Cc.nextNode(), a = 0, o = 0, s = n[0];
		for (; s !== void 0;) {
			if (a === s.index) {
				let t;
				s.type === 2 ? t = new kc(i, i.nextSibling, this, e) : s.type === 1 ? t = new s.ctor(i, s.name, s.strings, this, e) : s.type === 6 && (t = new Pc(i, this, e)), this._$AV.push(t), s = n[++o];
			}
			a !== s?.index && (i = Cc.nextNode(), a++);
		}
		return Cc.currentNode = sc, r;
	}
	p(e) {
		let t = 0;
		for (let n of this._$AV) n !== void 0 && (n.strings === void 0 ? n._$AI(e[t]) : (n._$AI(e, n, t), t += n.strings.length - 2)), t++;
	}
}, kc = class e {
	get _$AU() {
		return this._$AM?._$AU ?? this._$Cv;
	}
	constructor(e, t, n, r) {
		this.type = 2, this._$AH = Q, this._$AN = void 0, this._$AA = e, this._$AB = t, this._$AM = n, this.options = r, this._$Cv = r?.isConnected ?? !0;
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
		e = Dc(this, e, t), lc(e) ? e === Q || e == null || e === "" ? (this._$AH !== Q && this._$AR(), this._$AH = Q) : e !== this._$AH && e !== xc && this._(e) : e._$litType$ === void 0 ? e.nodeType === void 0 ? dc(e) ? this.k(e) : this._(e) : this.T(e) : this.$(e);
	}
	O(e) {
		return this._$AA.parentNode.insertBefore(e, this._$AB);
	}
	T(e) {
		this._$AH !== e && (this._$AR(), this._$AH = this.O(e));
	}
	_(e) {
		this._$AH !== Q && lc(this._$AH) ? this._$AA.nextSibling.data = e : this.T(sc.createTextNode(e)), this._$AH = e;
	}
	$(e) {
		let { values: t, _$litType$: n } = e, r = typeof n == "number" ? this._$AC(e) : (n.el === void 0 && (n.el = Ec.createElement(wc(n.h, n.h[0]), this.options)), n);
		if (this._$AH?._$AD === r) this._$AH.p(t);
		else {
			let e = new Oc(r, this), n = e.u(this.options);
			e.p(t), this.T(n), this._$AH = e;
		}
	}
	_$AC(e) {
		let t = Sc.get(e.strings);
		return t === void 0 && Sc.set(e.strings, t = new Ec(e)), t;
	}
	k(t) {
		uc(this._$AH) || (this._$AH = [], this._$AR());
		let n = this._$AH, r, i = 0;
		for (let a of t) i === n.length ? n.push(r = new e(this.O(cc()), this.O(cc()), this, this.options)) : r = n[i], r._$AI(a), i++;
		i < n.length && (this._$AR(r && r._$AB.nextSibling, i), n.length = i);
	}
	_$AR(e = this._$AA.nextSibling, t) {
		for (this._$AP?.(!1, !0, t); e !== this._$AB;) {
			let t = ec(e).nextSibling;
			ec(e).remove(), e = t;
		}
	}
	setConnected(e) {
		this._$AM === void 0 && (this._$Cv = e, this._$AP?.(e));
	}
}, Ac = class {
	get tagName() {
		return this.element.tagName;
	}
	get _$AU() {
		return this._$AM._$AU;
	}
	constructor(e, t, n, r, i) {
		this.type = 1, this._$AH = Q, this._$AN = void 0, this.element = e, this.name = t, this._$AM = r, this.options = i, n.length > 2 || n[0] !== "" || n[1] !== "" ? (this._$AH = Array(n.length - 1).fill(/* @__PURE__ */ new String()), this.strings = n) : this._$AH = Q;
	}
	_$AI(e, t = this, n, r) {
		let i = this.strings, a = !1;
		if (i === void 0) e = Dc(this, e, t, 0), a = !lc(e) || e !== this._$AH && e !== xc, a && (this._$AH = e);
		else {
			let r = e, o, s;
			for (e = i[0], o = 0; o < i.length - 1; o++) s = Dc(this, r[n + o], t, o), s === xc && (s = this._$AH[o]), a ||= !lc(s) || s !== this._$AH[o], s === Q ? e = Q : e !== Q && (e += (s ?? "") + i[o + 1]), this._$AH[o] = s;
		}
		a && !r && this.j(e);
	}
	j(e) {
		e === Q ? this.element.removeAttribute(this.name) : this.element.setAttribute(this.name, e ?? "");
	}
}, jc = class extends Ac {
	constructor() {
		super(...arguments), this.type = 3;
	}
	j(e) {
		this.element[this.name] = e === Q ? void 0 : e;
	}
}, Mc = class extends Ac {
	constructor() {
		super(...arguments), this.type = 4;
	}
	j(e) {
		this.element.toggleAttribute(this.name, !!e && e !== Q);
	}
}, Nc = class extends Ac {
	constructor(e, t, n, r, i) {
		super(e, t, n, r, i), this.type = 5;
	}
	_$AI(e, t = this) {
		if ((e = Dc(this, e, t, 0) ?? Q) === xc) return;
		let n = this._$AH, r = e === Q && n !== Q || e.capture !== n.capture || e.once !== n.once || e.passive !== n.passive, i = e !== Q && (n === Q || r);
		r && this.element.removeEventListener(this.name, this, n), i && this.element.addEventListener(this.name, this, e), this._$AH = e;
	}
	handleEvent(e) {
		typeof this._$AH == "function" ? this._$AH.call(this.options?.host ?? this.element, e) : this._$AH.handleEvent(e);
	}
}, Pc = class {
	constructor(e, t, n) {
		this.element = e, this.type = 6, this._$AN = void 0, this._$AM = t, this.options = n;
	}
	get _$AU() {
		return this._$AM._$AU;
	}
	_$AI(e) {
		Dc(this, e);
	}
};
(0, $s.litHtmlPolyfillSupport)?.(Ec, kc), ($s.litHtmlVersions ??= []).push("3.3.3");
var Fc = (e, t, n) => {
	let r = n?.renderBefore ?? t, i = r._$litPart$;
	if (i === void 0) {
		let e = n?.renderBefore ?? null;
		r._$litPart$ = i = new kc(t.insertBefore(cc(), e), e, void 0, n ?? {});
	}
	return i._$AI(e), i;
}, Ic = globalThis, Lc = class extends Qs {
	constructor() {
		super(...arguments), this.renderOptions = { host: this }, this._$Do = void 0;
	}
	createRenderRoot() {
		let e = super.createRenderRoot();
		return this.renderOptions.renderBefore ??= e.firstChild, e;
	}
	update(e) {
		let t = this.render();
		this.hasUpdated || (this.renderOptions.isConnected = this.isConnected), super.update(e), this._$Do = Fc(t, this.renderRoot, this.renderOptions);
	}
	connectedCallback() {
		super.connectedCallback(), this._$Do?.setConnected(!0);
	}
	disconnectedCallback() {
		super.disconnectedCallback(), this._$Do?.setConnected(!1);
	}
	render() {
		return xc;
	}
};
Lc._$litElement$ = !0, Lc.finalized = !0, Ic.litElementHydrateSupport?.({ LitElement: Lc }), (0, Ic.litElementPolyfillSupport)?.({ LitElement: Lc }), (Ic.litElementVersions ??= []).push("4.2.2");
// node_modules/.pnpm/@lit+reactive-element@2.1.2/node_modules/@lit/reactive-element/decorators/custom-element.js
var Rc = (e) => (t, n) => {
	n === void 0 ? customElements.define(e, t) : n.addInitializer(() => {
		customElements.define(e, t);
	});
}, zc = {
	attribute: !0,
	type: String,
	converter: Ys,
	reflect: !1,
	hasChanged: Xs
}, Bc = (e = zc, t, n) => {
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
function Vc(e) {
	return (t, n) => typeof n == "object" ? Bc(e, t, n) : ((e, t, n) => {
		let r = t.hasOwnProperty(n);
		return t.constructor.createProperty(n, e), r ? Object.getOwnPropertyDescriptor(t, n) : void 0;
	})(e, t, n);
}
// node_modules/.pnpm/@lit+reactive-element@2.1.2/node_modules/@lit/reactive-element/decorators/state.js
function Hc(e) {
	return Vc({
		...e,
		state: !0,
		attribute: !1
	});
}
// node_modules/.pnpm/@lit+reactive-element@2.1.2/node_modules/@lit/reactive-element/decorators/base.js
var Uc = (e, t, n) => (n.configurable = !0, n.enumerable = !0, Reflect.decorate && typeof t != "object" && Object.defineProperty(e, t, n), n);
// node_modules/.pnpm/@lit+reactive-element@2.1.2/node_modules/@lit/reactive-element/decorators/query.js
function Wc(e, t) {
	return (n, r, i) => {
		let a = (t) => t.renderRoot?.querySelector(e) ?? null;
		if (t) {
			let { get: e, set: t } = typeof r == "object" ? n : i ?? (() => {
				let e = Symbol();
				return {
					get() {
						return this[e];
					},
					set(t) {
						this[e] = t;
					}
				};
			})();
			return Uc(n, r, { get() {
				let n = e.call(this);
				return n === void 0 && (n = a(this), (n !== null || this.hasUpdated) && t.call(this, n)), n;
			} });
		}
		return Uc(n, r, { get() {
			return a(this);
		} });
	};
}
// node_modules/.pnpm/lit-html@3.3.3/node_modules/lit-html/directives/if-defined.js
var Gc = (e) => e ?? Q, Kc = Fs`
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
`, qc = Fs`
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
// \0@oxc-project+runtime@0.160.0/helpers/esm/decorate.js
function Jc(e, t, n, r) {
	var i = arguments.length, a = i < 3 ? t : r === null ? r = Object.getOwnPropertyDescriptor(t, n) : r, o;
	if (typeof Reflect == "object" && typeof Reflect.decorate == "function") a = Reflect.decorate(e, t, n, r);
	else for (var s = e.length - 1; s >= 0; s--) (o = e[s]) && (a = (i < 3 ? o(a) : i > 3 ? o(t, n, a) : o(t, n)) || a);
	return i > 3 && a && Object.defineProperty(t, n, a), a;
}
// src/title-card/titleCardEditForm.ts
var Yc = "custom:", Xc = (e) => e.startsWith(Yc), Zc = (e) => window.customCards?.find((t) => t.type === e), Qc = (e) => e.replace(Yc, ""), $ = class extends Lc {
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
		if (!this._params || !this.hass) return Q;
		let e = !this._config.type || this._error || void 0, t = this._params.title ?? "";
		if (this._config.type) {
			let e;
			Xc(this._config.type) ? (e = Zc(Qc(this._config.type))?.name, e?.toLowerCase().endsWith(" card") && (e = e.substring(0, e.length - 5))) : e = this.hass.localize(`ui.panel.lovelace.editor.card.${this._config.type}.name`), t = `${t} - ${this.hass.localize("ui.panel.lovelace.editor.edit_card.typed_header", { type: e })}`;
		}
		return bc`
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
                        disabled=${Gc(e)}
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
		if (!this._config.type) return Q;
		let e = this.hass.localize(!this._cardEditorEl || this._cardGUIMode ? "ui.panel.lovelace.editor.edit_card.show_code_editor" : "ui.panel.lovelace.editor.edit_card.show_visual_editor");
		return bc`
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
		let e = this._error ? "blur" : "", t = this._error ? bc` <ha-spinner aria-label="Can't update card"></ha-spinner> ` : "";
		return bc`
        ${this._config.type ? bc`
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
            ` : bc`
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
			Kc,
			qc,
			Fs`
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
Jc([Vc({ attribute: !1 })], $.prototype, "hass", void 0), Jc([Vc({
	type: Boolean,
	reflect: !0
})], $.prototype, "large", void 0), Jc([Vc({ attribute: !1 })], $.prototype, "lovelace", void 0), Jc([Hc()], $.prototype, "_params", void 0), Jc([Hc()], $.prototype, "_config", void 0), Jc([Hc()], $.prototype, "_cardGUIMode", void 0), Jc([Hc()], $.prototype, "_cardGUIModeAvailable", void 0), Jc([Hc()], $.prototype, "_error", void 0), Jc([Wc("hui-card-element-editor")], $.prototype, "_cardEditorEl", void 0), $ = Jc([Rc("expander-card-title-card-edit-form")], $), console.info(`%c  Expander-Card \n%c Version ${Os}`, "color: orange; font-weight: bold; background: black", "color: white; font-weight: bold; background: dimgray"), window.customCards = window.customCards || [], window.customCards.push({
	type: "expander-card",
	name: "Expander Card",
	preview: !0,
	description: "Expander card"
}), customElements.get("expander-card-title-card-edit-form") || customElements.define("expander-card-title-card-edit-form", $);
export { Ds as default };

//# sourceMappingURL=expander-card.js.map