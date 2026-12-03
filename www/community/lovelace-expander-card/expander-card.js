var e = 1024, t = 2048, n = 4096, r = 8192, i = 32768, a = 1 << 25, o = 65536, s = 1 << 19, c = 1 << 20, l = 1 << 25, u = 1 << 21, d = 1 << 22, f = 1 << 23, p = 1 << 27, m = 1 << 26, h = Symbol("$state"), g = Symbol("component"), _ = Symbol("legacy props"), v = Symbol(""), y = Symbol("attributes"), b = Symbol("class"), x = Symbol("style"), S = Symbol("text"), C = new class extends Error {
	name = "StaleReactionError";
	message = "The reaction that called `getAbortSignal()` was re-run or destroyed";
}(), ee = !!globalThis.document?.contentType && /* @__PURE__ */ globalThis.document.contentType.includes("xml"), w = {}, T = Symbol("uninitialized"), te = "http://www.w3.org/2000/svg", ne = "http://www.w3.org/1998/Math/MathML";
function re() {
	console.warn("https://svelte.dev/e/derived_inert");
}
function ie(e) {
	console.warn("https://svelte.dev/e/hydration_mismatch");
}
function ae() {
	console.warn("https://svelte.dev/e/svelte_boundary_reset_noop");
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/hydration.js
var E = !1;
function D(e) {
	E = e;
}
var O;
function k(e) {
	if (e === null) throw ie(), w;
	return O = e;
}
function oe() {
	return k(/* @__PURE__ */ Nr(O));
}
function se(e) {
	if (E) {
		if (/* @__PURE__ */ Nr(O) !== null) throw ie(), w;
		O = e;
	}
}
function ce(e = 1) {
	if (E) {
		for (var t = e, n = O; t--;) n = /* @__PURE__ */ Nr(n);
		O = n;
	}
}
function le(e = !0) {
	for (var t = 0, n = O;;) {
		if (Kr(n) === 8) {
			var r = ri(n) ?? "";
			if (r === "]") {
				if (t === 0) return n;
				--t;
			} else (r === "[" || r === "[!" || r.startsWith("[?") || r[0] === "[" && !isNaN(Number(r.slice(1)))) && (t += 1);
		}
		var i = /* @__PURE__ */ Nr(n);
		e && $r(n), n = i;
	}
}
function ue(e) {
	if (!e || Kr(e) !== 8) throw ie(), w;
	return ri(e) ?? "";
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/shared/utils.js
var de = Array.isArray, fe = Array.prototype.indexOf, pe = Array.prototype.includes, me = Array.from, he = Object.keys, ge = Object.defineProperty, _e = Object.getOwnPropertyDescriptor, ve = Object.getOwnPropertyDescriptors, ye = Object.prototype, be = Array.prototype, xe = Object.getPrototypeOf, Se = Object.isExtensible, Ce = () => {};
function we(e) {
	for (var t = 0; t < e.length; t++) e[t]();
}
function Te() {
	var e, t;
	return {
		promise: new Promise((n, r) => {
			e = n, t = r;
		}),
		resolve: e,
		reject: t
	};
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/error-handling.js
function Ee(e) {
	var t = W;
	if (t === null) return e;
	if (!(t.f & 32768) && !(t.f & 4)) throw e;
	De(e, t);
}
function De(e, t) {
	if (e === w) throw e;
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
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/shared/errors.js
function Oe(e) {
	throw Error("https://svelte.dev/e/lifecycle_outside_component");
}
function ke(e, t, n) {
	throw Error("https://svelte.dev/e/each_key_duplicate");
}
function Ae(e) {
	throw Error("https://svelte.dev/e/effect_in_teardown");
}
function je() {
	throw Error("https://svelte.dev/e/effect_in_unowned_derived");
}
function Me(e) {
	throw Error("https://svelte.dev/e/effect_orphan");
}
function Ne() {
	throw Error("https://svelte.dev/e/effect_update_depth_exceeded");
}
function Pe() {
	throw Error("https://svelte.dev/e/hydration_failed");
}
function Fe(e) {
	throw Error("https://svelte.dev/e/props_invalid_value");
}
function Ie() {
	throw Error("https://svelte.dev/e/state_descriptors_fixed");
}
function Le() {
	throw Error("https://svelte.dev/e/state_prototype_fixed");
}
function Re() {
	throw Error("https://svelte.dev/e/state_unsafe_mutation");
}
function ze() {
	throw Error("https://svelte.dev/e/svelte_boundary_reset_onerror");
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/context.js
var A = null;
function Be(e) {
	A = e;
}
function Ve(e, t = !1, n) {
	A = {
		p: A,
		i: !1,
		c: null,
		e: null,
		s: e,
		x: null,
		r: W,
		l: null
	};
}
function He(e) {
	var t = A, n = t.e;
	if (n !== null) {
		t.e = null;
		for (var r of n) dn(r);
	}
	return e !== void 0 && (t.x = e), t.i = !0, A = t.p, Ue(e);
}
function Ue(e = {}) {
	return ge(e, g, { value: !0 }), e;
}
function We() {
	return !0;
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/task.js
var Ge = [];
function Ke() {
	var e = Ge;
	Ge = [], we(e);
}
function qe(e) {
	if (Ge.length === 0 && !Rt) {
		var t = Ge;
		queueMicrotask(() => {
			t === Ge && Ke();
		});
	}
	Ge.push(e);
}
function Je() {
	for (; Ge.length > 0;) Ke();
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/reactivity/equality.js
function Ye(e) {
	return e === this.v;
}
function Xe(e, t) {
	return e == e ? e !== t || typeof e == "object" && !!e || typeof e == "function" : t == t;
}
function Ze(e) {
	return !Xe(e, this.v);
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/custom-renderer/state.js
var Qe = null;
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/reactivity/async.js
function $e(e, t, n, r) {
	var i = W, a = t.map(We() ? st : ft), s = e.filter((e) => !e.settled);
	if (s.length > 0) {
		var c = et(), l = rt();
		(s.length === 1 ? s[0].promise : Promise.all(s.map((e) => e.promise))).then(() => {
			if (!(i.f & 16384)) {
				c(s[0].run.get_batch());
				try {
					u();
				} catch (e) {
					De(e, i);
				}
				tt();
			}
		}).finally(l);
	} else u();
	function u() {
		if (!e.some((e) => e.failed)) {
			if (n.length === 0) r(a);
			else {
				var t = n.map((e) => /* @__PURE__ */ lt(e)), s = null;
				vn(() => {
					for (var e of t) if (ut(e)) {
						J(e);
						return;
					}
					s === null ? s = B(() => {
						try {
							r([...a, ...t]);
						} catch (e) {
							De(e, i);
						}
					}) : F.revalidate_branch(s);
				}, o);
			}
		}
	}
}
function et() {
	var e = W, t = H, n = A, r = F;
	return function(i = r) {
		In(e), U(t), Be(n), i !== null && !(e.f & 16384) && it(i).activate();
	};
}
function tt(e = !0) {
	In(null), U(null), Be(null), e && F?.deactivate();
}
var nt = null;
function rt() {
	for (var e = W, t = e.b, n = it(F), r = t; r && !r.is_pending;) r = r.parent;
	return n.increment(e), r?.increment(e, n), t?.update_effect_pending(1), () => {
		it(n).decrement(e), r?.decrement(e, n), t?.update_effect_pending(-1);
	};
}
function it(e) {
	for (; e.merged !== null;) e = e.merged;
	return e;
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/reactivity/status.js
var at = ~(t | n | e);
function j(e, t) {
	e.f = e.f & at | t;
}
function ot(t) {
	t.f & 512 || t.edges === null ? j(t, e) : j(t, n);
}
/*#__NO_SIDE_EFFECTS__*/
function st(e) {
	var n = 2 | t;
	return W !== null && (W.f |= s), {
		ctx: A,
		deps: null,
		dv: null,
		edges: null,
		effects: null,
		equals: Ye,
		f: n,
		fn: e,
		reactions: null,
		rv: 0,
		v: T,
		wv: 0,
		parent: W,
		ac: null
	};
}
var ct = Symbol("obsolete");
/*#__NO_SIDE_EFFECTS__*/
function lt(e, t, n, r) {
	var i = xt(T);
	i.f |= d;
	var a = /* @__PURE__ */ new Set(), o = nt, s = o && F, c = o && [];
	function l(e = !1) {
		var t = c;
		c = e ? null : [], e && (s = null);
		for (let e of t) e();
	}
	return hn(() => {
		var t = W, n = Te();
		try {
			var u = e();
			if (u === T) return;
			var d = Promise.resolve(u), f = q?.signal;
			d.then((e) => {
				f?.aborted || n.resolve(e);
			}, (e) => {
				f?.aborted || e === C && o === null || n.reject(e === C ? ct : e);
			}).finally(tt);
		} catch (e) {
			n.reject(e);
		}
		var p = F, m = rt();
		p.async_deriveds.get(t)?.reject(ct), a.add(n), p.async_deriveds.set(t, n);
		let h = (e, u = void 0) => {
			if (c !== null && u !== ct && (s ??= p, it(p) !== it(s))) c.push(() => {
				var r = !!(t.f & 16384) || (p.linked ? p.async_deriveds.get(t) !== n : !it(p).linked);
				h(e, r ? ct : u);
			});
			else {
				if (m(), a.delete(n), u) {
					if (c !== null && s !== null && (a.size > 0 || u === ct) && it(s) === it(p) && it(p).async_deriveds.get(t) === n) {
						s = null, l();
						return;
					}
					if (u === ct) return;
				}
				var d = i.equals(e) && !u && !(i.f & 8388608);
				it(p).capture(i, u ?? e, d, !!u), o !== null && (o.switch(p), o.continued.push(() => l(!0)), o = null), r?.(u), r = void 0;
			}
		};
		n.promise.then(h, (e) => h(null, e || "unknown"));
	}), ln(() => {
		for (let e of a) e.reject(ct);
	}), i;
}
function ut(e) {
	return (L?.get(e) ?? e).v === T;
}
/*#__NO_SIDE_EFFECTS__*/
function dt(e) {
	let t = /* @__PURE__ */ st(e);
	return Rn(t), t;
}
/*#__NO_SIDE_EFFECTS__*/
function ft(e) {
	let t = /* @__PURE__ */ st(e);
	return t.equals = Ze, t;
}
function pt(e) {
	var t = e.effects;
	if (t !== null) {
		e.effects = null;
		for (var n = 0; n < t.length; n += 1) V(t[n]);
	}
}
function mt(e) {
	var t = W, n = e.parent;
	if (!jn && n !== null && e.v !== T && n.f & 24576) return re(), ot(e), e.v;
	In(n);
	try {
		return pt(e), or(e);
	} finally {
		In(t);
	}
}
function ht(e) {
	var t = e;
	if (Xn(t)) {
		var n = R?.records, r = n?.get(t);
		r !== void 0 && qn(r.deps, r.dv) ? (n.delete(t), pr(t, r)) : mt(t);
	}
}
function gt(e) {
	var t = Ft, n = t.get(e);
	if (n !== void 0) return n;
	var r = R, i = L.get(e), a = i ?? e, o = i === void 0 ? (e.f & m) !== 0 : i.assigned, s = r.get_record(e);
	return o && !Jn((s ?? e).deps, a.wv) ? n = a : s !== void 0 && qn(s.deps, s.dv) ? n = s : i === void 0 && !o && e.dv !== null && qn(e.deps, e.dv) ? n = e : (mt(e), n = r.records?.get(e) ?? e), e.f & 512 && t.set(e, n), n;
}
function _t(e) {
	if (e.effects !== null) for (let t of e.effects) (t.teardown || t.f & 0x8000000) && (t.teardown?.(), ir(t), t.fn !== null && (t.teardown = Ce), vr(t), bn(t));
}
function vt(e) {
	if (e.effects !== null) for (let t of e.effects) t.teardown && t.fn !== null && yr(t);
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dev/tracing.js
var yt = /* @__PURE__ */ new Set(), bt = !1;
function xt(e, t) {
	return {
		f: 0,
		v: e,
		reactions: null,
		equals: Ye,
		rv: 0,
		wv: 0
	};
}
/*#__NO_SIDE_EFFECTS__*/
function M(e, t) {
	let n = xt(e, t);
	return Rn(n), n;
}
/*#__NO_SIDE_EFFECTS__*/
function St(e, t = !1, n = !0) {
	let r = xt(e);
	return t || (r.equals = Ze), r;
}
function Ct(e) {
	H !== null && (!Fn || H.f & 131072) && We() && H.f & 4325394 && (Ln === null || !Ln.has(e)) && Re();
}
function N(e, t, n = !1) {
	return Ct(e), wt(e, t, n);
}
function wt(e, t, n = !1) {
	return Tt(e, n ? wr(t) : t, Bt);
}
function Tt(e, t, n = null) {
	var r = e.equals(t) && !(e.f & 8388608), i = L?.get(e);
	if (!r || i !== void 0 && (i.e || !e.equals.call(i, t))) {
		var a = Kt.ensure();
		(e.f & 67110914) == 2050 && mt(e), a.capture(e, t, r, !1, n), We() && W !== null && W.f & 1024 && !(W.f & 96) && (zn === null ? Bn([e]) : zn.push(e));
	} else jn && Pt(e);
	return t;
}
function Et() {
	bt = !1, nn(Dt);
}
function Dt() {
	for (let e of yt) {
		e.f & 1024 && j(e, n);
		let t;
		try {
			t = Xn(e);
		} catch {
			t = !0;
		}
		t && yr(e);
	}
	yt.clear();
}
function Ot(e) {
	N(e, e.v + 1);
}
function kt(e) {
	wt(e, e.v + 1);
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/reactivity/batch.js
var P = null, At = null, F = null, jt = null, I = null;
function Mt(e) {
	I = e;
}
function Nt(e) {
	var t = I = {
		reverted_values: new Map(I?.reverted_values),
		derived_cache: /* @__PURE__ */ new Map(),
		parent: I
	};
	for (let [n, r] of e ?? []) t.reverted_values.set(n, r);
	return t;
}
function Pt(e) {
	for (var t = I; t !== null; t = t.parent) t.reverted_values.delete(e), t.derived_cache.clear();
}
var L = null, Ft = null, R = null, It = null, Lt = /* @__PURE__ */ new Set(), Rt = !1, zt = null, Bt = null, Vt = 0, Ht = null, Ut = 0, Wt = 1, Gt = null, Kt = class r {
	id = Wt++;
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
	#r = null;
	#i = /* @__PURE__ */ new Map();
	#a = [];
	#o = /* @__PURE__ */ new Set();
	#s = /* @__PURE__ */ new Set();
	is_fork = !1;
	merged = null;
	merge_requests = /* @__PURE__ */ new Set();
	#c = !1;
	constructor() {
		At === null ? P = At = this : (At.next = this, this.prev = At), At = this;
	}
	#l() {
		if (this.is_fork) return !0;
		for (let e of this.#n.keys()) if (this.is_blocked_by(e)) return !0;
		return !1;
	}
	#u(e) {
		return this.#o.has(e) || !!(e.f & 33554432) && !this.#s.has(e);
	}
	is_skipped(e) {
		for (var t = e; t !== null; t = t.parent) if (this.#u(t)) return !0;
		return !1;
	}
	is_blocked_by(e, t = null) {
		for (var n = e; n !== null && n !== t; n = n.parent) if (this.#u(n) || (n.f & 16512) == 128 && n.b.is_pending) return !1;
		return !0;
	}
	skip_effect(e) {
		this.#o.add(e), this.#s.delete(e);
	}
	unskip_effect(e) {
		(this.#o.delete(e) || !this.#s.has(e) && (e.f & 33554432 || this.folded.some((t) => t.#o.has(e)))) && this.revalidate_branch(e), this.#s.add(e);
	}
	unskip_new_effect(e) {
		this.#s.add(e);
	}
	revalidate_branch(e) {
		for (var t = e.first; t !== null; t = t.next) {
			var r = t.f;
			!(r & 24576) && !this.#u(t) && (!(r & 131168) && t.fn !== null && this.schedule(t, n), this.revalidate_branch(t));
		}
	}
	#d() {
		var t = [];
		for (let a of this.#a) if (!(a.f & 16384 || !(a.f & 6144))) {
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
		return this.#a = [], t;
	}
	#f() {
		for (var e = this; e !== null;) e = e.#p();
	}
	#p() {
		if (F = jt = this, I?.derived_cache.clear(), this.started = !0, Gt = this.id, this.#i.size > 0) {
			for (let [e, t] of this.#i) this.#C(e, t);
			this.#i.clear();
		}
		this.activate();
		for (var e = zt = [], t = [], i = [], a = Bt = []; this.#a.length > 0;) {
			Vt++ > 1e3 && (this.#E(), qt());
			for (let n of this.#d()) try {
				this.#h(n, e, t, i);
			} catch (e) {
				throw rn(n, !0), this.#l() || this.discard(), e;
			}
			if (this.#a.length > 0) {
				for (let e of t) this.#a.push(e);
				for (let t of e) this.#a.push(t);
				t.length = 0, e.length = 0;
			}
		}
		if (F = null, a.length > 0) {
			var o = r.ensure();
			for (let e of a) e.f & 1024 || o.schedule(e, n);
		}
		if (zt = null, Bt = null, this.merge_requests.size > 0) {
			let n = Array.from(this.merge_requests, it).filter((e) => e !== this && e.linked && !e.is_fork).sort((e, t) => e.id - t.id);
			if (this.merge_requests.clear(), n.length > 0) {
				this.#b(t), this.#b(e);
				for (var s = this, c = n.length; c--;) {
					var l = n[c];
					l !== s && (l.#v(s), s = l);
				}
				return s;
			}
		}
		if (this.#l()) {
			this.#b(t), this.#b(e);
			for (let e of this.#o) rn(e);
			return a.length > 0 ? F : null;
		}
		let u = this.#g();
		if (u) return this.#b(t), this.#b(e), u.#v(this), u;
		for (let t of i) t.is_pending && t.is_ready(this) && t.reveal(e);
		this.#w(!0), this.#S(this.#e);
		var d = Jt, f = Yt;
		try {
			Jt = !0, $t(e, $t(t));
		} finally {
			Jt = d, Yt = f;
		}
		this.#r?.resolve();
		var p = F;
		if (this.#n.size === 0 && (this.#a.length === 0 || p !== null) && this.#E(), p !== null && I !== null) for (let [e, t] of I.reverted_values) p.previous.get(e)?.wv !== t.wv && I.reverted_values.delete(e);
		return p;
	}
	#m(e) {
		var t = new Set(e), r = /* @__PURE__ */ new Set();
		for (let e of t) {
			var i = e.reactions;
			if (i !== null) for (let e of i) {
				var a = e.f;
				if (a & 2) a & 1024 && j(e, n), t.add(e);
				else {
					var o = e;
					r.has(o) || (r.add(o), !(a & 155648) && !this.is_skipped(o) && this.schedule(o, n));
				}
			}
		}
	}
	#h(t, n, r, i) {
		t.f ^= e;
		for (var a = t.first; a !== null;) {
			var o = a.f, s = !!(o & 96);
			if (!(s && o & 1024 || o & 139264 || this.#u(a)) && a.fn !== null) {
				s ? a.f ^= e : o & 4 ? n.push(a) : Xn(a) && yr(a);
				var c = a.first;
				if (c !== null) {
					a = c;
					continue;
				}
			}
			for (; a !== null;) {
				if ((a.f & 16512) == 128) {
					var l = a.b;
					l.is_pending && l.is_ready(this) && i.push(l);
				}
				var u = a.next;
				if (u !== null) {
					a = u;
					break;
				}
				a = a.parent;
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
		for (let [n, r] of e.records ?? []) if (!(n.f & 16)) {
			var t = this.records?.get(n);
			(this.records ??= /* @__PURE__ */ new Map()).set(n, r), e.records?.delete(n), $n(n, t);
		}
		if (e.async_deriveds.clear(), e.#n.size > 0) {
			for (let [t, n] of e.#n) this.#n.set(t, (this.#n.get(t) ?? 0) + n);
			e.#n.clear();
		}
		if (e.#i.size > 0) {
			for (let [t, n] of e.#i) this.#y(t, n);
			e.#i.clear();
		}
		let n = () => e.discard();
		this.oncommit(n), this.ondiscard(n), e.merged = this, e.#E();
	}
	#y(e, t) {
		(t === 2048 || this.#i.get(e) !== 2048) && this.#i.set(e, t);
	}
	#b(r) {
		for (var i = 0; i < r.length; i += 1) {
			var a = r[i], o = a.f & (t | n);
			o !== 0 && (this.#y(a, a.dv === null ? n : o), j(a, e));
		}
	}
	capture(e, n, r, i = !1, a = null) {
		var o = this.previous.get(e), s = en(this, e);
		o === void 0 && (o = s?.previous.get(e), o === void 0 && e.v !== T && (o = {
			v: e.v,
			wv: e.wv,
			e: (e.f & f) !== 0,
			assigned: (e.f & m) !== 0
		}), o !== void 0 && this.previous.set(e, o)), jn ? Pt(e) : o !== void 0 && (I?.reverted_values.set(e, o), I?.derived_cache.clear());
		var c = {
			v: n,
			wv: r ? e.wv : Gn(),
			e: i,
			assigned: !!(e.f & 2),
			async: (e.f & d) !== 0
		};
		this.current.set(e, c), Jt && (Yt ??= /* @__PURE__ */ new Set()).add(e), L?.set(e, c), Ft?.delete(e), !this.is_fork && s !== null && s.previous.set(e, c), !this.is_fork && !r && s === null && tn(e, c), r || (Ht = null, Ut = 0, this.mark(e, t, a), Ht = null, yt.size > 0 && !bt && Et());
	}
	deactivate() {
		F = jt = L = Ft = R = null;
	}
	flush() {
		var e = Nt(this.previous);
		try {
			if (this.#f(), Lt.size > 0) for (let e of Lt) Lt.delete(e), e.linked && !e.#c && e.#f();
		} finally {
			Vt = 0, It = null, zt = null, Bt = null, I = e.parent, this.deactivate();
		}
	}
	discard() {
		this.#S(this.#t);
		for (let e of this.async_deriveds.values()) e.reject(ct);
		this.#E(), this.#r?.resolve();
	}
	#x() {
		for (let i = P; i !== null; i = i.next) if (i !== this) {
			var e = i.id < this.id, t = [];
			for (let [r, a] of this.current) {
				var n = i.current.get(r);
				if (n !== void 0) {
					if (e && a.v !== n.v && !n.async) i.current.set(r, a);
					else continue;
				}
				t.push(r);
			}
			if (i.started && i.current.size !== 0) {
				var r = !0;
				for (let e of i.current.keys()) if (!this.current.has(e)) {
					r = !1;
					break;
				}
				r && e ? i.discard() : t.length > 0 && (i.#m(t), Lt.add(i));
			}
		}
		this.current.clear(), this.previous.clear();
	}
	commit_writes() {
		this.#x(), this.linked && this.prev !== null && this.#T();
	}
	increment(e) {
		var t = this.#n.get(e) ?? 0;
		this.#n.set(e, t + 1);
	}
	decrement(e) {
		var t = this.#n.get(e) ?? 0;
		t === 1 ? this.#n.delete(e) : this.#n.set(e, t - 1), this.#c || (this.#c = !0, qe(() => {
			this.#c = !1, this.linked && this.flush();
		}));
	}
	oncommit(e) {
		this.#e.set(e, Zt?.size ? Zt : null);
	}
	ondiscard(e) {
		this.#t.set(e, Zt?.size ? Zt : null);
	}
	#S(e) {
		Y(() => {
			for (let [n, r] of e) if (r === null) n(this);
			else {
				var t = Nt();
				for (let [e, n] of r) t.reverted_values.has(e) && t.reverted_values.set(e, n);
				try {
					n(this);
				} finally {
					I = t.parent;
				}
			}
		}), e.clear();
	}
	settled() {
		return (this.#r ??= Te()).promise;
	}
	static ensure() {
		if (F === null) {
			let e = F = new r();
			jt === null && !Rt && qe(() => {
				e.started || e.flush();
			});
		}
		return F;
	}
	activate() {
		F = this, R = this, Gt !== this.id && (Gt = null), L = Ft = null;
	}
	get_record(e) {
		for (var t = this.records?.get(e), n = this.folded.length; t === void 0 && n--;) t = this.folded[n].records?.get(e);
		return t;
	}
	mark(e, r, i = null) {
		var a = e.reactions;
		if (a !== null) {
			var o = We(), s = a.length;
			if (Ut += s, Ut > 1e5 && Ht === null && (Ht = /* @__PURE__ */ new Set()), Ht !== null) {
				if (Ht.has(e)) return;
				Ht.add(e);
			}
			for (var c = 0; c < s; c++) {
				var l = a[c], u = l.f;
				if (o || l !== W) {
					var d = (u & t) === 0;
					if (u & 131072) this.is_fork || (d && j(l, r), yt.add(l));
					else if (u & 2) {
						d && j(l, r);
						var f = l;
						Ft?.delete(f), this.mark(f, n, i);
					} else if (d) {
						var p = l;
						u & 16 && Xt !== null && (j(p, r), Xt.add(p)), i === null ? this.schedule(p, r) : (j(p, r), i.push(p));
					}
				}
			}
		}
	}
	schedule(e, t) {
		if (It = e, R !== null && R !== this && e !== H) this.#y(e, e.f & 2097152 ? t : n);
		else {
			if (jt !== this && H === null) {
				if (this.prev !== null || this.next !== null || this.is_fork) {
					this.#y(e, n);
					return;
				}
				t = n;
			}
			this.#C(e, t);
		}
	}
	#C(e, t) {
		e.f & 2048 || j(e, t), this.#a.push(e);
	}
	#w(e = !1) {
		var t = this.records;
		if (t !== null) {
			this.records = null;
			for (let [r, i] of t) {
				if (!(r.f & 16386)) {
					var n = !!(r.f & 4194304) && nr(i) && !nr(r);
					if (e && !n && (pr(r, i), r.f & 4194304)) for (let e = P; e !== null; e = e.next) e !== this && !e.records?.has(r) && e.async_deriveds.get(r)?.reject(ct);
					hr(r);
				}
				$n(r, i);
			}
		}
	}
	#T() {
		var e = this.prev, t = P;
		e.next = this.next, this.next === null ? At = e : this.next.prev = e, this.prev = null, this.next = t, t.prev = P = this, this.id = t.id - 1;
	}
	#E() {
		if (this.linked) {
			var e = this.prev, t = this.next;
			e === null ? P = t : e.next = t, t === null ? At = e : t.prev = e, this.linked = !1, this.#w();
		}
	}
};
function z(e) {
	var t = Rt, n = R === F ? null : R;
	Rt = !0;
	try {
		var r;
		for (e && (z(), r = e());;) {
			if (Je(), F === null) return r;
			F.flush();
		}
	} finally {
		Rt = t, R = n;
	}
}
function qt() {
	try {
		Ne();
	} catch (e) {
		De(e, It);
	}
}
var Jt = !1, Yt = null, Xt = null, Zt = null;
function Qt(e) {
	if ((e.f & 32772) != 4) return !1;
	for (var t = e.b; t !== null; t = t.parent) if (t.is_pending) return t.defer_effect(e), !0;
	return !1;
}
function $t(e, t = null) {
	var n = e.length;
	if (n === 0) return t;
	for (var r = 0; r < n;) {
		var i = e[r++];
		if (!(i.f & 24576) && !F?.is_skipped(i) && !Qt(i) && Xn(i)) {
			Xt = /* @__PURE__ */ new Set();
			var a = Vn;
			if (yr(i), i.edges === null && i.first === null && i.nodes === null && i.teardown === null && i.ac === null && Cn(i), Xt?.size > 0) {
				var o = I;
				t !== null && Nt(t);
				var s = Zt;
				Zt = new Map(t);
				try {
					for (let e of Xt) {
						if (e.f & 24576 || F?.is_skipped(e)) continue;
						let t = [e], n = e.parent;
						for (; n !== null;) Xt.has(n) && (Xt.delete(n), t.push(n)), n = n.parent;
						for (let e = t.length - 1; e >= 0; e--) {
							let n = t[e];
							n.f & 24576 || F?.is_skipped(n) || yr(n);
						}
					}
				} finally {
					Zt = s, Xt?.clear(), I = o;
				}
			}
			if (Vn !== a && F !== null && Yt !== null) for (let e of Yt) {
				var c = F.current.get(e);
				c !== void 0 && c.wv > a && (t ??= /* @__PURE__ */ new Map()).set(e, c);
			}
		}
		Yt?.clear();
	}
	return Xt = null, t;
}
function en(e, t) {
	for (var n = e.next; n !== null && (n.is_fork || !n.current.has(t));) n = n.next;
	return n;
}
function tn(e, t) {
	e.v = t.v, e.wv = t.wv, e.f = t.e ? e.f | f : e.f & ~f, e.f & 2 && (e.f |= m, ot(e));
}
function nn(e) {
	var t = L, n = Ft, r = R;
	L = Ft = R = null;
	try {
		e();
	} finally {
		L = t, Ft = n, R = r;
	}
}
function rn(t, n = !1) {
	if (!(!n && t.f & 32 && t.f & 1024)) {
		j(t, e);
		for (var r = t.first; r !== null;) rn(r, n), r = r.next;
	}
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/reactivity/effects.js
function an(e) {
	W === null && (H === null && Me(e), je()), jn && Ae(e);
}
function on(e, t) {
	var n = t.last;
	n === null ? t.last = t.first = e : (n.next = e, e.prev = n, t.last = e);
}
function sn(e, n) {
	var i = W;
	i !== null && i.f & 8192 && (e |= r);
	var a = {
		ctx: A,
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
		r: Qe
	}, s = a;
	if (e & 4) zt === null ? Kt.ensure().schedule(a, t) : zt.push(a);
	else if (n !== null) {
		try {
			yr(a);
		} catch (e) {
			throw V(a), e;
		}
		s.edges === null && s.teardown === null && s.nodes === null && s.first === s.last && !(s.f & 524288) && (s = s.first, e & 16 && e & 65536 && s !== null && (s.f |= o));
	}
	if (s !== null && (s.parent = i, i !== null && on(s, i), H !== null && H.f & 2 && !(e & 64))) {
		var c = H;
		(c.effects ??= []).push(s);
	}
	return a;
}
function cn() {
	return H !== null && !Fn;
}
function ln(t) {
	let n = sn(8, null);
	return j(n, e), n.teardown = t, n;
}
function un(e) {
	an("$effect");
	var t = W.f;
	if (!H && t & 32 && A !== null && !A.i) {
		var n = A;
		(n.e ??= []).push(e);
	} else return dn(e);
}
function dn(e) {
	return sn(4 | c, e);
}
function fn(e) {
	Kt.ensure();
	let t = sn(64 | s, e);
	return () => {
		V(t);
	};
}
function pn(e) {
	Kt.ensure();
	let t = sn(64 | s, e);
	return (e = {}) => new Promise((n) => {
		e.outro ? wn(t, () => {
			V(t), n(void 0);
		}) : (V(t), n(void 0));
	});
}
function mn(e) {
	return sn(4, e);
}
function hn(e) {
	return sn(d | s, e);
}
function gn(e, t = 0) {
	return sn(8 | t, e);
}
function _n(e, t = [], n = [], r = []) {
	$e(r, t, n, (t) => {
		sn(8, () => {
			e(...t.map(J));
		});
	});
}
function vn(e, t = 0) {
	return sn(16 | t, e);
}
function B(e) {
	return sn(32 | s, e);
}
function yn(e) {
	var t = e.teardown;
	if (t !== null) {
		let n = jn, r = Mn, i = I, a = H;
		Nn(!0), U(null);
		try {
			t.call(null);
		} catch (t) {
			De(t, e.parent);
		} finally {
			Nn(n, r), Mt(i), U(a);
		}
	}
}
function bn(e, t = !1) {
	var n = e.first;
	for (e.first = e.last = null; n !== null;) {
		ir(n);
		var r = n.next;
		n.f & 64 ? n.parent = null : V(n, t), n = r;
	}
}
function xn(e) {
	for (var t = e.first; t !== null;) {
		var n = t.next;
		t.f & 32 || V(t), t = n;
	}
}
function V(e, t = !0) {
	var n = !1;
	try {
		(t || e.f & 262144) && e.nodes !== null && e.nodes.end !== null && (Sn(e.nodes.start, e.nodes.end), n = !0), e.f |= a, bn(e, t && !n), vr(e);
		var r = e.nodes && e.nodes.t;
		if (r !== null) for (let e of r) e.stop();
		yn(e);
	} finally {}
	e.f ^= a, e.f |= 16384;
	var i = e.parent;
	i !== null && i.first !== null && Cn(e), e.next = e.prev = e.teardown = e.ctx = e.deps = e.dv = e.edges = e.fn = e.nodes = e.ac = e.b = e.r = null;
}
function Sn(e, t) {
	for (; e !== null;) {
		var n = e === t ? null : /* @__PURE__ */ Nr(e);
		$r(e), e = n;
	}
}
function Cn(e) {
	var t = e.parent, n = e.prev, r = e.next;
	n !== null && (n.next = r), r !== null && (r.prev = n), t !== null && (t.first === e && (t.first = r), t.last === e && (t.last = n));
}
function wn(e, t, n = !0) {
	var r = [];
	e.f |= 256, Tn(e, r, !0);
	var i = () => {
		n && V(e), t && t();
	}, a = r.length;
	if (a > 0) {
		var o = I, s = () => {
			if (!--a) {
				var e = I;
				try {
					o && (o.derived_cache.clear(), Mt(o)), i();
				} finally {
					o && Mt(e);
				}
			}
		};
		for (var c of r) c.out(s);
	} else i();
}
function Tn(e, t, n) {
	if (!(e.f & 8192)) {
		e.f ^= r;
		var i = e.nodes && e.nodes.t;
		if (i !== null) for (let e of i) (e.is_global || n) && t.push(e);
		for (var a = e.first; a !== null;) {
			var o = a.next;
			if (!(a.f & 64)) {
				var s = !!(a.f & 65536) || !!(a.f & 32) && !!(e.f & 16);
				Tn(a, t, s ? n : !1);
			}
			a = o;
		}
	}
}
function En(e) {
	e.f &= -257, Dn(e, !0);
}
function Dn(e, t) {
	if (!(e.f & 256) && e.f & 8192) {
		e.f ^= r, e.f & 1024 || Kt.ensure().schedule(e, n);
		for (var i = e.first; i !== null;) {
			var a = i.next, o = !!(i.f & 65536) || !!(i.f & 32);
			Dn(i, o ? t : !1), i = a;
		}
		var s = e.nodes && e.nodes.t;
		if (s !== null) for (let e of s) (e.is_global || t) && e.in();
	}
}
function On(e, t) {
	if (e.nodes) try {
		for (var n = e.nodes.start, r = e.nodes.end; n !== null;) {
			var i = n === r ? null : /* @__PURE__ */ Nr(n);
			Xr(t, n), n = i;
		}
	} finally {}
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/legacy.js
var kn = null;
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/elements/bindings/shared.js
function An(e) {
	var t = H, n = W;
	U(null), In(null);
	try {
		return e();
	} finally {
		U(t), In(n);
	}
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/runtime.js
var jn = !1, Mn = 0;
function Nn(e, t = Vn) {
	jn = e, Mn = t;
}
var Pn = {
	v: void 0,
	wv: 0,
	e: !1,
	assigned: !1
}, H = null, Fn = !1;
function U(e) {
	H = e;
}
var W = null;
function In(e) {
	W = e;
}
var Ln = null;
function Rn(e) {
	H !== null && (H.f & 2097152 || H.f & 2) && (Ln ??= /* @__PURE__ */ new Set()).add(e);
}
var G = null, K = 0, zn = null;
function Bn(e) {
	zn = e;
}
var Vn = 1, Hn = 0, Un = Hn;
function Wn(e) {
	Un = e;
}
function Gn() {
	return ++Vn;
}
function Kn(e) {
	return L === null ? (ht(e), e.wv) : e.f & 2 ? gt(e).wv : (L.get(e) ?? e).wv;
}
function qn(e, t) {
	if (e !== null) {
		for (var n = 0; n < t.length; n++) if (Kn(e[n]) !== t[n]) return !1;
	}
	return !0;
}
function Jn(e, t, n = null) {
	if (e !== null) for (var r = 0; r < e.length; r++) {
		var i = e[r];
		if (i.f & 2) {
			var a = i;
			if (L === null ? ht(i) : a = gt(i), a.wv > t) {
				if (a === i ? i.f & 67108864 : !("dv" in a)) return !0;
				if (n === null) n = /* @__PURE__ */ new Set();
				else if (n.has(a)) continue;
				if (Jn(a.deps, t, n)) return !0;
				n.add(a);
			}
		} else if (Kn(i) > t) return !0;
	}
	return !1;
}
function Yn(e) {
	return !!(e.f & 4194320) && R?.get_record(e) || e;
}
function Xn(t) {
	var n = t.f;
	if (!(n & 6144)) return !1;
	if (n & 67108864) {
		if (Jn(t.deps, t.wv)) return !0;
	} else if (n & 2048) return !0;
	else {
		var r = Yn(t), i = r.deps, a = r.dv;
		if (a === null) return !0;
		if (L === null) for (var o = 0, s = a.length; o < s; o++) {
			var c = i[o];
			if (ht(c), c.wv !== a[o]) return !0;
		}
		else if (!qn(i, a)) return !0;
	}
	return n & 512 && j(t, e), !1;
}
function Zn(e, r, i = !0) {
	var a = e.reactions;
	if (a !== null && !(Ln !== null && Ln.has(e))) for (var o = 0; o < a.length; o++) {
		var s = a[o];
		s.f & 2 ? Zn(s, r, !1) : r === s && F.schedule(s, i ? t : n);
	}
}
var q = null;
function Qn(e) {
	e && An(() => e.abort(C));
}
function $n(e, t, n = !1) {
	if (t?.ac) {
		for (var r = P; r !== null; r = r.next) if (r.records?.get(e) === t && (!n || r !== R && !rr(F, r))) return;
		Qn(t.ac), t.ac = null;
	}
}
function er(e, t) {
	var n = F, r = !!(t & 2);
	if (!(r && jn)) {
		var i = n === null || !n.is_fork;
		$n(e, R?.records?.get(e), !0), (r ? L === null || i && nr(e) : i) && Qn(e.ac);
		for (var a = P; a !== null; a = a.next) rr(n, a) && $n(e, a.records?.get(e), !0);
	}
}
function tr(e) {
	Qn(e.ac), e.ac = q;
}
function nr({ deps: e, dv: t }) {
	return t === null || t.some((t, n) => e[n].wv !== t);
}
function rr(e, t) {
	return e !== null && !e.is_fork && !t.is_fork && t.id < e.id && (L === null || t.previous.size === 0 || e.folded.includes(t));
}
function ir(e) {
	if (!(e.f & 0x8000000)) return !1;
	e.f ^= p, Qn(e.ac), e.ac = null;
	for (var t = P; t !== null; t = t.next) {
		var n = t.records?.get(e);
		n?.ac && (Qn(n.ac), n.ac = null);
	}
	return !0;
}
function ar(e) {
	return !(e & 4194304) && (e & 32784) != 32784 ? !1 : R !== null && R === F;
}
function or(e) {
	let t = F;
	var n = G, r = K, a = zn, o = H, s = Ln, c = A, l = Fn, d = Un, f = e.f;
	G = null, K = 0, zn = null, H = f & 96 ? null : e, Ln = null, Be(e.ctx), Fn = !1, Un = ++Hn;
	var p = q;
	q = null, f & 0x8000000 && er(e, f);
	try {
		e.f |= u;
		var m = (0, e.fn)();
		if (e.f |= i, sr(e, f, m, !1), We() && zn !== null && !Fn && (G !== null || K > 0) && !(e.f & 6146)) for (var h = 0; h < zn.length; h++) Zn(zn[h], e);
		if (o !== null && o !== e) {
			if (Hn++, o.deps !== null) for (let e = 0; e < r; e += 1) o.deps[e].rv = Hn;
			if (n !== null) for (let e of n) e.rv = Hn;
			zn !== null && (a === null ? a = zn : a.push(...zn));
		}
		return m;
	} catch (t) {
		var g = t;
		try {
			g = Ee(t);
		} finally {
			sr(e, f, g, g === t);
		}
		return g;
	} finally {
		var _ = q?.signal;
		t !== null && _ !== void 0 && _.addEventListener("abort", () => {
			if (F !== null) {
				let e = it(t);
				e !== F && e.linked && !e.is_fork && F.merge_requests.add(e);
			}
		}), e.f ^= u, G = n, K = r, zn = a, H = o, Ln = s, Be(c), Fn = l, Un = d, q = p;
	}
}
function sr(e, t, n, r) {
	var i = e.deps, a = K + (G === null ? 0 : G.length), o = e.dv;
	if (e.f & 16384) Qn(q);
	else if (q !== null && !(e.f & 0x8000000) && (Qn(q), q = null), t & 2 && jn) {
		for (var s = 0, c = 0; c < a; c++) {
			var l = c < K ? i[c] : G[c - K];
			s = Math.max(s, Cr(l));
		}
		Pn = {
			v: n,
			wv: s,
			e: r,
			assigned: (t & m) !== 0
		};
	} else if (t & 2 && L === null && P !== null && P.next !== null && ur(e, t), G === null && L === null && o !== null && a === i?.length && e.edges === i && !(t & 4194320)) {
		for (var u = 0; u < a; u++) o[u] = i[u].wv;
		o.length !== a && (o.length = a), t & 2 && cr(e, n, r), (e.ac || q) && tr(e);
	} else lr(e, t, a, n, r);
}
function cr(e, t, n) {
	var r = e.f & ~m;
	(n || r & 8388608 || !e.equals(t)) && (e.v = t, e.wv = Gn(), r = n ? r | f : r & ~f), e.f = r, ot(e);
}
function lr(e, t, n, r, i) {
	var a = ar(t);
	if (L !== null && t & 2) {
		var o = L.get(e);
		o !== void 0 && o.wv !== e.wv && (a = !0);
	}
	var s = e.deps, c = s;
	(G !== null || K !== s?.length) && (c = K === 0 ? G : s.slice(0, K).concat(G ?? []));
	for (var l = !a && L === null && e.dv !== null ? e.dv : [], u = 0; u < n; u++) {
		var d = c[u];
		l[u] = dr(d), L !== null && t & 2 && (l[u] !== d.wv || (d.f & 1026) == 2) && (a = !0);
	}
	l.length !== n && (l.length = n), !a && L !== null && t & 2 && ur(e, t);
	var f = a || mr(e), p = cn() && !!(e.f & 512), m = e.edges;
	if (f && m !== null) {
		if (G !== null) {
			e.edges = m = m.slice();
			for (d of G) pe.call(m, d) || (m.push(d), p && (d.reactions ??= []).push(e));
		}
	} else {
		if (m === s) {
			if (m !== null) for (u = K; u < m.length; u++) _r(e, m[u]);
			if (p && G !== null) for (d of G) (d.reactions ??= []).push(e);
		} else {
			var h = new Set(c);
			for (d of m) h.delete(d) || _r(e, d);
			if (p) for (d of h) (d.reactions ??= []).push(e);
		}
		e.edges = c;
	}
	if (a) {
		var g = R;
		(g.records ??= /* @__PURE__ */ new Map()).set(e, t & 2 ? {
			deps: c,
			dv: l,
			v: r,
			e: i,
			wv: fr(e, g, r, i),
			ac: q
		} : {
			deps: c,
			dv: l,
			ac: q
		});
	} else e.deps = c, e.dv = l, (e.ac || q) && tr(e), t & 2 && (cr(e, r, i), R?.records?.delete(e));
}
function ur(e, t) {
	var n = e.dv;
	if (!(n === null || n.length === 0 || t & 67108864)) {
		for (var r, i = e.ac, a = i !== null && F !== null && F.is_fork && !i.signal.aborted, o = P; o !== null; o = o.next) o !== R && !o.records?.has(e) && (i === null || a || rr(F, o)) && (r ??= {
			deps: e.deps,
			dv: n.slice(),
			v: e.v,
			wv: e.wv,
			e: (t & f) !== 0
		}, (o.records ??= /* @__PURE__ */ new Map()).set(e, r));
		a && r !== void 0 && (r.ac = i, e.ac = null);
	}
}
function dr(e) {
	return L === null ? e.wv : e.f & 2 ? Ft.get(e)?.wv ?? -1 : (L.get(e) ?? e).wv;
}
function fr(e, t, n, r) {
	if (!r) {
		var i = t.get_record(e);
		if (i !== void 0 && !i.e && e.equals.call(i, n)) return i.wv;
		if (!(e.f & 8388608) && e.equals(n)) return e.wv;
	}
	return Gn();
}
function pr(e, t) {
	if (e.deps = t.deps, e.dv = e.f & 2 ? t.dv.slice() : t.dv, e.f & 2) {
		var n = e;
		n.v = t.v, n.wv = t.wv, n.f = (t.e ? n.f | f : n.f & ~f) & ~m, ot(n);
	}
	Qn(e.ac), e.ac = t.ac ?? null, t.ac = null;
}
function mr(e) {
	for (var t = P; t !== null; t = t.next) if (t.records?.has(e)) return !0;
	return !1;
}
function hr(e) {
	var t = e.edges, n = e.deps;
	if (!(t === n || mr(e))) {
		for (var r of t) n !== null && pe.call(n, r) || _r(e, r);
		e.edges = n;
	}
}
function gr(e, t) {
	var n = e.reactions ??= [];
	pe.call(n, t) || n.push(t);
}
function _r(e, n) {
	let r = n.reactions;
	if (r !== null) {
		var i = fe.call(r, e);
		if (i !== -1) {
			var a = r.length - 1;
			a === 0 ? r = n.reactions = null : (r[i] = r[a], r.pop());
		}
	}
	if (r === null && n.f & 2 && (G === null || !pe.call(G, n))) {
		var o = n;
		if (o.f & 512 && (o.f ^= 512, Ft?.delete(o)), o.v !== T && ot(o), ir(o)) {
			j(o, t), o.dv = null;
			for (var s = P; s !== null; s = s.next) s.records?.delete(o);
			Ft?.delete(o);
		}
		_t(o), vr(o);
	}
}
function vr(e) {
	var t = e.edges;
	if (t !== null) for (var n = 0; n < t.length; n++) _r(e, t[n]);
}
function yr(t) {
	var n = t.f;
	if (!(n & 16384)) {
		j(t, e);
		var r = W;
		W = t;
		try {
			n & 16777232 ? xn(t) : bn(t), yn(t);
			var i = or(t);
			t.teardown = typeof i == "function" ? i : null, t.wv = Vn;
		} finally {
			W = r;
		}
	}
}
function J(e) {
	var t = !!(e.f & 2);
	kn?.add(e);
	var n = null;
	if (H !== null && !Fn && !(W !== null && W.f & 16384) && (Ln === null || !Ln.has(e))) {
		var r = H.deps;
		if (H.f & 2097152) e.rv < Hn && (e.rv = Hn, G === null && r !== null && r[K] === e ? K++ : G === null ? G = [e] : G.push(e));
		else {
			n = H;
			var a = H.edges;
			a !== null && pe.call(a, e) || (H.edges = a === null ? [e] : [...a, e]), gr(e, H);
		}
	}
	if (jn) {
		var o = Sr(e);
		if (o !== void 0) {
			if (o.e) throw o.v;
			return o.v;
		}
	}
	var s;
	if (t) {
		var c = e, l = !(c.f & 512) && !Fn && H !== null && !!(H.f & 512), u = !(c.f & i);
		l && (c.f |= 512), L === null ? ht(c) : s = gt(c), l && !u && (vt(c), xr(c));
	} else L !== null && (s = L.get(e));
	if (n !== null && br(n, e, s === void 0 ? e.wv : s.wv), s !== void 0 && s !== e) {
		if (s.e) throw s.v;
		return s.v;
	}
	if (e.f & 8388608) throw e.v;
	return e.v;
}
function br(e, t, n) {
	var r = Yn(e), i = r.deps;
	r.dv === null || i !== null && pe.call(i, t) || (r.deps = i === null ? [t] : [...i, t], r.dv.push(n));
}
function xr(e) {
	if (e.f |= 512, e.edges !== null) for (let t of e.edges) gr(t, e), t.f & 2 && !(t.f & 512) && (vt(t), xr(t));
}
function Sr(e) {
	var t = e.wv > Mn ? void 0 : I?.reverted_values.get(e);
	if (!(e.f & 2)) return t;
	var n = e, r = (I ?? Nt()).derived_cache, i = r.get(n);
	if (i !== void 0) return i;
	var a = t ?? L?.get(n), o = a === void 0 ? (n.f & m) !== 0 : a.assigned, s = a === void 0 && !o ? n.dv : null, c = n.deps ?? [], l = o || s !== null, u = s?.length ?? c.length;
	a ??= {
		v: n.v,
		wv: n.wv,
		e: (n.f & f) !== 0,
		assigned: (n.f & m) !== 0
	};
	for (var d = 0; l && d < u; d++) {
		var p = Cr(c[d]);
		l = s === null ? p <= a.wv : p === s[d];
	}
	return l ? i = a : (mt(n), i = Pn, a.wv < i.wv && !a.e && !i.e && n.equals.call(a, i.v) && (i.wv = a.wv)), r.set(n, i), i;
}
function Cr(e) {
	return (Sr(e) ?? L?.get(e) ?? e).wv;
}
function Y(e) {
	var t = Fn;
	try {
		return Fn = !0, e();
	} finally {
		Fn = t;
	}
}
function wr(e) {
	if (typeof e != "object" || !e || h in e || g in e) return e;
	let t = xe(e);
	if (t !== ye && t !== be) return e;
	var n = /* @__PURE__ */ new Map(), r = de(e), i = /* @__PURE__ */ M(0), a = null, o = Un, s = (e) => {
		if (Un === o) return e();
		var t = H, n = Un;
		U(null), Wn(o);
		var r = e();
		return U(t), Wn(n), r;
	};
	return r && n.set("length", /* @__PURE__ */ M(e.length, a)), new Proxy(e, {
		defineProperty(e, t, r) {
			"value" in r && r.configurable !== !1 && r.enumerable !== !1 && r.writable !== !1 || Ie(), Ct(i);
			var o = n.get(t);
			return o === void 0 ? s(() => {
				var e = /* @__PURE__ */ M(r.value, a);
				return n.set(t, e), e;
			}) : wt(o, r.value, !0), !0;
		},
		deleteProperty(e, t) {
			Ct(i);
			var r = n.get(t);
			if (r === void 0) {
				if (t in e) {
					let e = s(() => /* @__PURE__ */ M(T, a));
					n.set(t, e), kt(i);
				}
			} else wt(r, T), kt(i);
			return !0;
		},
		get(t, r, i) {
			if (r === h) return e;
			var o = n.get(r), c = r in t;
			if (o === void 0 && (!c || _e(t, r)?.writable) && (o = s(() => /* @__PURE__ */ M(wr(c ? t[r] : T), a)), n.set(r, o)), o !== void 0) {
				var l = J(o);
				return l === T ? void 0 : l;
			}
			return Reflect.get(t, r, i);
		},
		getOwnPropertyDescriptor(e, t) {
			this.has?.(e, t);
			var r = Reflect.getOwnPropertyDescriptor(e, t), i = n.get(t);
			if (i !== void 0) {
				var a = J(i);
				if (a === T) return;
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
			if (t === h) return !0;
			var r = n.get(t), i = r !== void 0 && r.v !== T || Reflect.has(e, t);
			return (r !== void 0 || (W !== null || H !== null) && (!i || _e(e, t)?.writable)) && (r === void 0 && (r = s(() => /* @__PURE__ */ M(i ? wr(e[t]) : T, a)), n.set(t, r)), J(r) === T) ? !1 : i;
		},
		set(e, t, o, c) {
			Ct(i);
			var l = n.get(t), u = t in e;
			if (r && t === "length") for (var d = o; d < l.v; d += 1) {
				var f = n.get(d + "");
				f === void 0 ? d in e && (f = s(() => /* @__PURE__ */ M(T, a)), n.set(d + "", f)) : wt(f, T);
			}
			if (l === void 0) (!u || _e(e, t)?.writable) && (l = s(() => /* @__PURE__ */ M(void 0, a)), wt(l, wr(o)), n.set(t, l));
			else {
				u = l.v !== T;
				var p = s(() => wr(o));
				wt(l, p);
			}
			var m = Reflect.getOwnPropertyDescriptor(e, t);
			if (m?.set && m.set.call(c, o), !u) {
				if (r && typeof t == "string") {
					var h = n.get("length"), g = Number(t);
					Number.isInteger(g) && g >= h.v && wt(h, g + 1);
				}
				kt(i);
			}
			return !0;
		},
		ownKeys(e) {
			J(i);
			var t = Reflect.ownKeys(e).filter((e) => {
				var t = n.get(e);
				return t === void 0 || t.v !== T;
			});
			for (var [r, a] of n) a.v !== T && !(r in e) && t.push(r);
			return t;
		},
		setPrototypeOf() {
			Le();
		}
	});
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/operations.js
var Tr, Er, Dr, Or;
function kr() {
	if (Tr === void 0) {
		Tr = window, Er = /Firefox/.test(navigator.userAgent);
		var e = Element.prototype, t = Node.prototype, n = Text.prototype;
		Dr = _e(t, "firstChild").get, Or = _e(t, "nextSibling").get, Se(e) && (e[b] = void 0, e[y] = null, e[x] = void 0, e.__e = void 0), Se(n) && (n[S] = void 0);
	}
}
function Ar() {
	return document.createTextNode("");
}
function jr() {
	return document.createTextNode("");
}
/*@__NO_SIDE_EFFECTS__*/
function Mr(e) {
	return Dr.call(e);
}
/*@__NO_SIDE_EFFECTS__*/
function Nr(e) {
	return Or.call(e);
}
function Pr(e, t) {
	if (!E) return /* @__PURE__ */ Mr(e);
	var n = /* @__PURE__ */ Mr(O);
	if (n === null) n = Xr(O, Ar());
	else if (t && Kr(n) !== 3) {
		var r = Ar();
		return Zr(n, r), k(r), r;
	}
	return t && Wr(n), k(n), n;
}
function Fr(e, t = !1) {
	if (!E) {
		var n = /* @__PURE__ */ Mr(e);
		return Gr(n) && ri(n) === "" ? /* @__PURE__ */ Nr(n) : n;
	}
	if (t) {
		if (Kr(O) !== 3) {
			var r = Ar();
			return O && Zr(O, r), k(r), r;
		}
		Wr(O);
	}
	return O;
}
function Ir(e, t = !1) {
	if (!E) return /* @__PURE__ */ Mr(e);
	var n = Pr(e, t);
	return se(e), n;
}
function Lr(e, t = 1, n = !1) {
	let r = E ? O : e;
	for (var i; t--;) i = r, r = /* @__PURE__ */ Nr(r);
	if (!E) return r;
	if (n) {
		if (Kr(r) !== 3) {
			var a = Ar();
			return r === null ? i && Qr(i, a) : Zr(r, a), k(a), a;
		}
		Wr(r);
	}
	return k(r), r;
}
function Rr(e) {
	e.textContent = "";
}
function zr() {
	return Zt !== null && !!(W.f & i);
}
function Br(e, t, n) {
	return t == null || t === "http://www.w3.org/1999/xhtml" ? n ? document.createElement(e, { is: n }) : document.createElement(e) : n ? document.createElementNS(t, e, { is: n }) : document.createElementNS(t, e);
}
function Vr() {
	return document.createDocumentFragment();
}
function Hr(e = "") {
	return document.createComment(e);
}
function Ur(e, t, n = "") {
	if (t.startsWith("xlink:")) e.setAttributeNS("http://www.w3.org/1999/xlink", t, n);
	else return e.setAttribute(t, n);
}
function Wr(e) {
	if (e.nodeValue.length < 65536) return;
	let t = e.nextSibling;
	for (; t !== null && Kr(t) === 3;) t.remove(), e.nodeValue += t.nodeValue, t = e.nextSibling;
}
function Gr(e) {
	return e instanceof Comment;
}
function Kr(e) {
	if (e != null) return e.nodeType;
}
function qr(e) {
	return e.nodeName;
}
function Jr(e) {
	return e.lastChild;
}
function Yr(e) {
	return e.parentNode;
}
function Xr(e, t) {
	return e.appendChild(t);
}
function Zr(e, t) {
	e.before(t);
}
function Qr(e, t) {
	e.after(t);
}
function $r(e) {
	e.remove();
}
function ei(e, t) {
	return e.removeChild(t);
}
function ti(e, t) {
	e.textContent = t;
}
function ni(e, t) {
	e.nodeValue = t;
}
function ri(e) {
	return e.nodeValue;
}
function ii(e, t) {
	return e.getAttribute(t);
}
function ai(e, t) {
	e.removeAttribute(t);
}
function oi(e, t) {
	e.innerHTML = t;
}
function si(e, t) {
	return e.cloneNode(t);
}
function ci(e, t) {
	return document.importNode(e, t);
}
function li(e, t, n, r) {
	e.style.setProperty(t, n, r);
}
function ui(e, t) {
	e.style.removeProperty(t);
}
function di(e, t) {
	e.style.cssText = t;
}
function fi(e, t, n) {
	e.classList.toggle(t, n);
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/disclose-version.js
kr(), typeof window < "u" && ((globalThis.__svelte ??= {}).v ??= /* @__PURE__ */ new Set()).add("5");
// src/editortype.ts
var pi = {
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
}, mi = [
	"expanded",
	"icon",
	"arrow-color",
	"title",
	"style"
], hi = /* @__PURE__ */ function(e) {
	return e.CSS = "css", e.Object = "object", e;
}({}), gi = {
	name: "style",
	label: "CSS text",
	selector: { text: { multiline: !0 } }
}, _i = {
	name: "style",
	label: "CSS structured object",
	selector: { object: {} }
}, vi = { icon: {} }, yi = { text: {} }, bi = { boolean: {} }, xi = (e) => ({ number: { unit_of_measurement: e } }), Si = (e, t) => ({
	name: e,
	label: t,
	selector: vi
}), X = (e, t) => ({
	name: e,
	label: t,
	selector: yi
}), Ci = (e, t) => ({
	name: e,
	label: t,
	selector: bi
}), wi = (e, t, n) => ({
	name: e,
	label: t,
	selector: xi(n)
}), Ti = [{
	type: "expandable",
	label: "Expander Card Settings",
	icon: "mdi:arrow-down-bold-box-outline",
	schema: [
		{ ...X("title", "Title") },
		{ ...Si("icon", "Icon") },
		{
			type: "expandable",
			label: "Expander control",
			icon: "mdi:cog-outline",
			schema: [{
				type: "grid",
				schema: [
					{ ...Ci("expanded", "Start expanded") },
					{ ...Ci("animation", "Enable animation") },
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
					{ ...wi("min-width-expanded", "Min width expanded", "px") },
					{ ...wi("max-width-expanded", "Max width expanded", "px") },
					{ ...X("storage-id", "Storage ID") },
					{ ...X("expander-card-id", "Expander card ID") }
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
					{ ...X("arrow-color", "Icon color") },
					{ ...X("icon-rotate-degree", "Icon rotate degree") },
					{ ...X("header-color", "Header color") },
					{ ...X("button-background", "Button background color") },
					{ ...X("expander-card-background", "Background") },
					{ ...X("expander-card-background-expanded", "Background when expanded") },
					{ ...X("expander-card-display", "Expander card display") },
					{ ...Ci("clear", "Clear border and background") },
					{ ...X("gap", "Gap") },
					{ ...X("padding", "Padding") }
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
					{ ...X("expanded-gap", "Card gap") },
					{ ...X("child-padding", "Card padding") },
					{ ...X("child-margin-top", "Card margin top") },
					{ ...Ci("clear-children", "Clear card border and background") }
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
					{ ...Ci("title-card-clickable", "Make title card clickable to expand/collapse") },
					{ ...Ci("title-card-button-overlay", "Overlay expand button on title card") },
					{ ...X("overlay-margin", "Overlay margin") },
					{ ...X("title-card-padding", "Title card padding") }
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
}], Ei = (e, t) => new Promise((n) => {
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
}), Di = window, Oi = Di.cardHelpers, ki = new Promise((e) => {
	Oi && e(), Di.loadCardHelpers && Di.loadCardHelpers().then((t) => {
		Oi = t, Di.cardHelpers = Oi, e();
	});
});
async function Ai() {
	let e = document.querySelector("home-assistant")?.hass;
	if (e) return (await e.callWS({ type: "config/auth/list" })).filter((e) => !e.system_generated).map((e) => e.name);
}
var ji = async () => {
	let e = await ki.then(() => Oi.createCardElement({
		type: "vertical-stack",
		cards: []
	})), t = await customElements.whenDefined("hui-vertical-stack-card").then(() => e.constructor.getConfigElement()), n = await Ai();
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
					await Ei(this, t);
				}));
			}, this._computeLabelCallback = (e) => e.label ?? e.name ?? "", this._valueChanged = (e) => {
				let t = e.detail.value, n = Object.entries(pi);
				for (let [e, r] of n) typeof r == "object" && Array.isArray(r) && Array.isArray(t[e]) ? JSON.stringify(t[e]) === JSON.stringify(r) && delete t[e] : t[e] === r && delete t[e];
				this._config = t, this.dispatchEvent(new CustomEvent("config-changed", { detail: { config: this._config } }));
			}, this._users = n;
		}
		setConfig(e) {
			this._config = e;
		}
		get _schema() {
			let e = JSON.stringify(Ti), t = this._users.map((e) => e.replace(/\\/g, "\\\\").replace(/"/g, "\\\"")).join("\",\""), n = e.replace(/\[\[users\]\]/g, t);
			n = n.replace(/\[\[templates\]\]/g, mi.filter((e) => !this._config.templates?.some((t) => t.template === e)).join("\",\""));
			let r = (this._config.style && typeof this._config.style == "object" ? hi.Object : hi.CSS) === hi.CSS ? JSON.stringify(gi) : JSON.stringify(_i);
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
}, Mi = (async () => {
	for (; customElements.get("home-assistant") === void 0;) await new Promise((e) => Di.setTimeout(e, 100));
	if (!customElements.get("expander-card-editor")) {
		let e = await ji();
		customElements.define("expander-card-editor", e);
	}
});
[.../* @__PURE__ */ "allowfullscreen.async.autofocus.autoplay.checked.controls.default.disabled.formnovalidate.indeterminate.inert.ismap.loop.multiple.muted.nomodule.novalidate.open.playsinline.readonly.required.reversed.seamless.selected.webkitdirectory.defer.disablepictureinpicture.disableremoteplayback".split(".")];
var Ni = ["touchstart", "touchmove"];
function Pi(e) {
	return Ni.includes(e);
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/elements/events.js
var Fi = Symbol("events"), Ii = Symbol("propagation stopped at"), Li = /* @__PURE__ */ new Set(), Ri = /* @__PURE__ */ new Set();
function zi(e, t, n) {
	(t[Fi] ??= {})[e] = n;
}
function Bi(e) {
	for (var t = 0; t < e.length; t++) Li.add(e[t]);
	for (var n of Ri) n(e);
}
var Vi = /* @__PURE__ */ new Map();
function Hi(e) {
	var t = /* @__PURE__ */ new Set(), n = (n) => {
		for (var r = 0; r < n.length; r++) {
			var i = n[r];
			if (!t.has(i)) {
				t.add(i);
				var a = Pi(i);
				for (let t of [e, document]) {
					var o = Vi.get(t);
					o === void 0 && (o = /* @__PURE__ */ new Map(), Vi.set(t, o));
					var s = o.get(i);
					s === void 0 ? (t.addEventListener(i, Gi, { passive: a }), o.set(i, 1)) : o.set(i, s + 1);
				}
			}
		}
	};
	return n(me(Li)), Ri.add(n), () => {
		for (var r of t) for (let t of [e, document]) {
			var i = Vi.get(t), a = i.get(r);
			--a == 0 ? (t.removeEventListener(r, Gi), i.delete(r), i.size === 0 && Vi.delete(t)) : i.set(r, a);
		}
		Ri.delete(n);
	};
}
var Ui = null, Wi = !1;
function Gi(e) {
	var t = this, n = e.cancelBubble;
	if (!(n && e[Ii] === t)) {
		n || delete e[Ii];
		var r = t.ownerDocument, i = e.type, a = e.composedPath?.() || [], o = a[0] || e.target;
		Ui = e, Wi || (Wi = !0, setTimeout(() => {
			Wi = !1, Ui = null;
		}));
		var s = 0, c = Ui === e && e[Fi];
		if (c) {
			var l = a.indexOf(c);
			if (l !== -1 && (t === document || t === window)) {
				e[Fi] = t;
				return;
			}
			var u = a.indexOf(t);
			if (u === -1) return;
			l <= u && (s = l);
		}
		if (o = a[s] || e.target, o !== t) {
			ge(e, "currentTarget", {
				configurable: !0,
				get() {
					return o || r;
				}
			});
			var d = H, f = W;
			U(null), In(null);
			try {
				for (var p, m = []; o !== null && o !== t;) {
					try {
						var h = o[Fi]?.[i];
						h == null || o.disabled && e.target !== o || h.call(o, e);
					} catch (e) {
						p ? m.push(e) : p = e;
					}
					if (e.cancelBubble) {
						n || (e[Ii] = t);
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
				e[Fi] = t, delete e.currentTarget, U(d), In(f);
			}
		}
	}
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/reconciler.js
var Ki = globalThis?.window?.trustedTypes && /* @__PURE__ */ globalThis.window.trustedTypes.createPolicy("svelte-trusted-html", { createHTML: (e) => e });
function qi(e) {
	return Ki?.createHTML(e) ?? e;
}
function Ji(e) {
	var t = Br("template");
	return oi(t, qi(e.replaceAll("<!>", "<!---->"))), t.content;
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/template.js
function Yi(e, t) {
	var n = W;
	n.nodes === null && (n.nodes = {
		start: e,
		end: t,
		a: null,
		t: null
	});
}
/*#__NO_SIDE_EFFECTS__*/
function Xi(e, t) {
	var n = !!(t & 1), r = !!(t & 2), i, a = !e.startsWith("<!>");
	return () => {
		if (E) return Yi(O, null), O;
		i === void 0 && (i = Ji(a ? e : "<!>" + e), n || (i = /* @__PURE__ */ Mr(i)));
		var t = r || Er ? ci(i, !0) : si(i, !0);
		return n ? Yi(/* @__PURE__ */ Mr(t), Jr(t)) : Yi(t, t), t;
	};
}
function Zi() {
	if (E) return Yi(O, null), O;
	var e = Vr(), t = Hr(""), n = jr();
	return Xr(e, t), Xr(e, n), Yi(t, n), e;
}
function Qi(e, t) {
	if (E) {
		var n = W;
		n.f & 32768 && n.nodes.end !== null || (n.nodes.end = O), oe();
	} else e !== null && Zr(e, t);
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/reactivity/create-subscriber.js
function $i(e) {
	let t = 0, n = xt(0), r;
	return () => {
		cn() && (J(n), gn(() => (t === 0 && (r = Y(() => e(() => Ot(n)))), t += 1, () => {
			qe(() => {
				--t, t === 0 && (r?.(), r = void 0, Ot(n));
			});
		})));
	};
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/blocks/boundary.js
var ea = o | s;
function ta(e, t, n, r) {
	new na(e, t, n, r);
}
var na = class {
	parent;
	is_pending = !1;
	transform_error;
	#e;
	#t = E ? O : null;
	#n;
	#r;
	#i;
	#a = null;
	#o = null;
	#s = null;
	#c = null;
	#l = 0;
	#u = !1;
	#d = [];
	#f = /* @__PURE__ */ new Map();
	#p = null;
	#m = $i(() => (this.#p = xt(this.#l), () => {
		this.#p = null;
	}));
	constructor(e, t, n, r) {
		this.#e = e, this.#n = t, this.#r = (e) => {
			var t = W;
			t.b = this, t.f |= 128, n(e);
		}, this.parent = W.b, this.transform_error = r ?? this.parent?.transform_error ?? ((e) => e), this.#i = vn(() => {
			if (E) {
				let e = ue(this.#t);
				oe();
				let t = e === "[!";
				if (e.startsWith("[?")) {
					let t = JSON.parse(e.slice(2));
					this.#g(t);
				} else t ? this.#y() : this.#h();
			} else this.#b();
		}, ea), E && (this.#e = O);
	}
	#h() {
		try {
			this.#a = B(() => this.#r(this.#e));
		} catch (e) {
			this.error(e);
		}
	}
	#g(e) {
		let t = this.#n.failed, { reset: n, invoke_onerror: r } = this.#_(e);
		qe(r), t && (this.#s = B(() => {
			t(this.#e, () => e, () => n);
		}));
	}
	#_(e) {
		var t = !1, n = !1;
		let r = () => {
			this.#v() || (t ? ae() : (t = !0, n && ze(), this.#s !== null && wn(this.#s, () => {
				this.#s = null;
			}), this.#x(() => {
				this.#b();
			})));
		};
		return {
			reset: r,
			invoke_onerror: () => {
				if (!this.#v()) try {
					n = !0, this.#n.onerror?.(e, r), n = !1;
				} catch (e) {
					De(e, this.#i && this.#i.parent);
				}
			}
		};
	}
	#v() {
		return !!(this.#i.f & 33570816);
	}
	#y() {
		let e = this.#n.pending;
		e && (this.is_pending = !0, this.#o = B(() => e(this.#e)), qe(() => {
			if (!this.#v()) try {
				var e = this.#c = Vr(), t = jr();
				Xr(e, t), this.#a = this.#x(() => {
					try {
						return B(() => this.#r(t));
					} catch (e) {
						try {
							this.error(e);
						} catch (e) {
							De(e, this.#i.parent);
						}
						return null;
					}
				}), this.#a !== null && this.#f.size === 0 && (this.is_pending = !1, Zr(this.#e, e), this.#c = null, wn(this.#o, () => {
					this.#o = null;
				}));
			} finally {}
		}));
	}
	#b() {
		try {
			if (this.is_pending = this.has_pending_snippet(), this.#l = 0, this.#a = B(() => {
				this.#r(this.#e);
			}), this.#f.size === 0) this.is_pending = !1;
			else {
				let t = this.#n.pending;
				if (t) {
					var e = this.#c = Vr();
					On(this.#a, e), this.#o = B(() => t(this.#e));
				}
			}
		} catch (e) {
			this.error(e);
		}
	}
	defer_effect(e) {
		this.#d.push(e);
	}
	has_pending_snippet() {
		return !!this.#n.pending;
	}
	#x(e) {
		var t = W, n = H, r = A;
		In(this.#i), U(this.#i), Be(this.#i.ctx);
		try {
			return Kt.ensure(), e();
		} finally {
			In(t), U(n), Be(r);
		}
	}
	is_ready(e) {
		if (e.is_fork && this.#f.size > 0) return !1;
		for (let [t, n] of this.#f) if (!t.is_fork) {
			for (let t of n.keys()) if (e.is_blocked_by(t, this.#a)) return !1;
		}
		return !0;
	}
	reveal(e) {
		this.is_pending = !1;
		for (let n of this.#d) j(n, t), e.push(n);
		if (this.#d.length = 0, this.#o && wn(this.#o, () => {
			this.#o = null;
		}), this.#c) try {
			Zr(this.#e, this.#c), this.#c = null;
		} finally {}
	}
	increment(e, t) {
		var n = this.#f.get(t);
		n === void 0 && this.#f.set(t, n = /* @__PURE__ */ new Map());
		var r = n.get(e) ?? 0;
		n.set(e, r + 1);
	}
	decrement(e, t) {
		var r = this.#f.get(t), i = r.get(e);
		i === 1 ? (r.delete(e), r.size === 0 && this.#f.delete(t), qe(() => {
			this.is_pending && !this.#v() && Kt.ensure().schedule(this.#i, n);
		})) : r.set(e, i - 1);
	}
	update_effect_pending(e) {
		this.#l += e, !this.#p || this.#u || (this.#u = !0, qe(() => {
			this.#u = !1, this.#p && Tt(this.#p, this.#l);
		}));
	}
	get_effect_pending() {
		return this.#m(), J(this.#p);
	}
	error(e) {
		if (e === w || !this.#n.onerror && !this.#n.failed) throw e;
		F?.is_fork ? (this.#a && F.skip_effect(this.#a), this.#o && F.skip_effect(this.#o), this.#s && F.skip_effect(this.#s), F.oncommit(() => {
			this.#v() || this.#S(e);
		})) : this.#S(e);
	}
	#S(e) {
		this.#a &&= (V(this.#a), null), this.#o &&= (V(this.#o), null), this.#s &&= (V(this.#s), null), E && (k(this.#t), ce(), k(le()));
		let t = this.#n.failed, n = (e) => {
			if (this.#v()) return;
			let { reset: n, invoke_onerror: r } = this.#_(e);
			r(), t && !this.#v() && (this.#s = this.#x(() => {
				try {
					return B(() => {
						var r = W;
						r.b = this, r.f |= 128, t(this.#e, () => e, () => n);
					});
				} catch (e) {
					return De(e, this.#i.parent), null;
				}
			}));
		};
		qe(() => {
			if (!this.#v()) {
				var t;
				try {
					t = this.transform_error(e);
				} catch (e) {
					De(e, this.#i && this.#i.parent);
					return;
				}
				typeof t == "object" && t && typeof t.then == "function" ? t.then(n, (e) => De(e, this.#i && this.#i.parent)) : n(t);
			}
		});
	}
};
function ra(e, t) {
	var n = t == null ? "" : typeof t == "object" ? `${t}` : t;
	n !== (e[S] ??= ri(e)) && (e[S] = n, ni(e, `${n}`));
}
function ia(e, t) {
	return oa(e, t);
}
function aa(e, t) {
	t.intro = t.intro ?? !1;
	let n = t.target, r = E, i = O;
	try {
		for (var a = /* @__PURE__ */ Mr(n); a && (Kr(a) !== 8 || ri(a) !== "[");) a = /* @__PURE__ */ Nr(a);
		if (!a) throw w;
		D(!0), k(a);
		let r = oa(e, {
			...t,
			anchor: a
		});
		return D(!1), r;
	} catch (r) {
		if (r instanceof Error && r.message.split("\n").some((e) => e.startsWith("https://svelte.dev/e/"))) throw r;
		return r !== w && console.warn("Failed to hydrate: ", r), t.recover === !1 && Pe(), Rr(n), D(!1), ia(e, t);
	} finally {
		D(r), k(i);
	}
}
function oa(e, t) {
	return sa(e, t);
}
function sa(e, { target: t, anchor: n, props: r = {}, events: i, context: a, intro: o = !0, transformError: s, renderer: c }) {
	var l = void 0, u = pn(() => {
		var o = n ?? Xr(t, jr());
		ta(o, { pending: () => {} }, (t) => {
			Ve({});
			var n = A;
			if (a && (n.c = a), i && (r.$$events = i), E && Yi(t, null), l = e(t, r) || Ue(), E && (W.nodes.end = O, O === null || Kr(O) !== 8 || ri(O) !== "]")) throw ie(), w;
			He();
		}, s);
		var u = c ? null : Hi(t);
		return () => {
			if (u?.(), o !== n) {
				var e = Yr(o);
				e && ei(e, o);
			}
		};
	});
	return ca.set(l, u), l;
}
var ca = /* @__PURE__ */ new WeakMap();
function la(e, t) {
	let n = ca.get(e);
	return n ? (ca.delete(e), n(t)) : Promise.resolve();
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/blocks/branches.js
var ua = class {
	anchor;
	#e = /* @__PURE__ */ new Map();
	#t = /* @__PURE__ */ new Map();
	#n = /* @__PURE__ */ new Map();
	#r = /* @__PURE__ */ new Set();
	#i = !0;
	#a = null;
	constructor(e, t = !0) {
		this.anchor = e, this.#i = t, this.#a = Qe;
	}
	#o = (e) => {
		if (this.#e.has(e)) try {
			var t = this.#e.get(e), n = this.#t.get(t);
			if (n) En(n), this.#r.delete(t);
			else {
				var r = this.#n.get(t);
				r && (En(r.effect), this.#t.set(t, r.effect), this.#n.delete(t), $r(Jr(r.fragment)), Zr(this.anchor, r.fragment), n = r.effect, n.f &= ~l);
			}
			this.#s(e);
			for (let [e, r] of this.#t) {
				if (e === t || this.#r.has(e)) continue;
				let i = () => {
					if (Array.from(this.#e.values()).includes(e)) {
						var t = Vr();
						On(r, t), Xr(t, jr()), this.#n.set(e, {
							effect: r,
							fragment: t
						});
					} else V(r);
					this.#r.delete(e), this.#t.delete(e);
				};
				this.#i || !n ? (this.#r.add(e), wn(r, i, !1)) : i();
			}
		} finally {}
	};
	#s = (e) => {
		for (let t of this.#e.keys()) t !== e && t.linked || this.#e.delete(t);
		let t = Array.from(this.#e.values());
		for (let [e, n] of this.#n) t.includes(e) || (V(n.effect), this.#n.delete(e));
	};
	ensure(e, t) {
		var n = F, r = zr();
		if (t && !this.#t.has(e) && !this.#n.has(e)) {
			if (r) {
				var i = Vr(), a = jr();
				Xr(i, a);
				var o = B(() => t(a));
				o.f |= l, n.unskip_new_effect(o), this.#n.set(e, {
					effect: o,
					fragment: i
				});
			} else this.#t.set(e, B(() => t(this.anchor)));
		}
		if (this.#e.set(n, e), r) {
			for (let [t, r] of this.#t) t === e ? n.unskip_effect(r) : n.skip_effect(r);
			for (let [t, r] of this.#n) t === e ? n.unskip_effect(r.effect) : n.skip_effect(r.effect);
			n.oncommit(this.#o), n.ondiscard(this.#s);
		} else E && (this.anchor = O), this.#o(n);
	}
};
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/index-client.js
function da(e) {
	A === null && Oe("onMount"), un(() => {
		let t = Y(e);
		if (typeof t == "function") return t;
	});
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/blocks/if.js
function fa(e, t, n = !1) {
	var r;
	E && (r = O, oe());
	var i = new ua(e), a = n ? o : 0;
	function s(e, t) {
		if (E) {
			var n = ue(r);
			if (e !== parseInt(n.substring(1))) {
				var a = le();
				k(a), i.anchor = a, D(!1), i.ensure(e, t), D(!0);
				return;
			}
		}
		i.ensure(e, t);
	}
	vn(() => {
		var e = !1;
		t((t, n = 0) => {
			e = !0, s(n, t);
		}), e || s(-1, null);
	}, a);
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/shared/attributes.js
var pa = [..." 	\n\r\f\xA0\v﻿"];
function ma(e, t, n) {
	var r = e == null ? "" : "" + e;
	if (t && (r = r ? r + " " + t : t), n) {
		for (var i of Object.keys(n)) if (n[i]) r = r ? r + " " + i : i;
		else if (r.length) for (var a = i.length, o = 0; (o = r.indexOf(i, o)) >= 0;) {
			var s = o + a;
			(o === 0 || pa.includes(r[o - 1])) && (s === r.length || pa.includes(r[s])) ? r = (o === 0 ? "" : r.substring(0, o)) + r.substring(s + 1) : o = s;
		}
	}
	return r === "" ? null : r;
}
function ha(e, t = !1) {
	var n = t ? " !important;" : ";", r = "";
	for (var i of Object.keys(e)) {
		var a = e[i];
		a != null && a !== "" && (r += " " + i + ": " + a + n);
	}
	return r;
}
function ga(e) {
	return e[0] !== "-" || e[1] !== "-" ? e.toLowerCase() : e;
}
function _a(e, t) {
	if (t) {
		var n = "", r, i;
		if (Array.isArray(t) ? (r = t[0], i = t[1]) : r = t, e) {
			e = String(e).replaceAll(/\/\*.*?\*\//g, "").trim();
			var a = !1, o = 0, s = !1, c = [];
			r && c.push(...Object.keys(r).map(ga)), i && c.push(...Object.keys(i).map(ga));
			var l = 0, u = -1;
			let t = e.length;
			for (var d = 0; d < t; d++) {
				var f = e[d];
				if (s ? f === "/" && e[d - 1] === "*" && (s = !1) : a ? a === f && (a = !1) : f === "/" && e[d + 1] === "*" ? s = !0 : f === "\"" || f === "'" ? a = f : f === "(" ? o++ : f === ")" && o--, !s && a === !1 && o === 0) {
					if (f === ":" && u === -1) u = d;
					else if (f === ";" || d === t - 1) {
						if (u !== -1) {
							var p = ga(e.substring(l, u).trim());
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
		return r && (n += ha(r)), i && (n += ha(i, !0)), n = n.trim(), n === "" ? null : n;
	}
	return e == null ? null : String(e);
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/blocks/each.js
function va(e, t, n) {
	for (var r = [], i = t.length, a, o = 0; o < i; o++) {
		let n = t[o];
		wn(n, () => {
			if (a) {
				if (a.pending.delete(n), a.done.add(n), a.pending.size === 0) {
					var t = e.outrogroups;
					ba(e, me(a.done)), t.delete(a), t.size === 0 && (e.outrogroups = null);
				}
			} else r.push(n);
		}, !1);
	}
	if (r.length === i) {
		var s = n !== null && e.pending.size === 0;
		if (s) {
			var c = n, l = Yr(c);
			Rr(l), Xr(l, c), e.items.clear();
		}
		ba(e, t, !s);
	} else {
		a = {
			pending: new Set(t),
			done: new Set(r)
		};
		for (let e of r) a.pending.delete(e);
		(e.outrogroups ??= /* @__PURE__ */ new Set()).add(a);
	}
}
function ya(e) {
	var t = /* @__PURE__ */ new Set();
	for (let n of e.pending.values()) for (let r of n) t.add(e.items.get(r).e);
	return t;
}
function ba(e, t, n = !0) {
	for (var r = e.pending.size > 0 ? ya(e) : void 0, i = 0; i < t.length; i++) {
		var a = t[i];
		r?.has(a) ? (a.f |= l, On(a, Vr()), a !== e.effect.last && (Aa(e, a.prev, a.next), Aa(e, e.effect.last, a), Aa(e, a, null))) : V(t[i], n);
	}
}
function xa(e, t) {
	if (e.outrogroups !== null) {
		for (let n of e.outrogroups) if (n.pending.has(t) || n.done.has(t)) return !0;
	}
	return !1;
}
var Sa = /* @__PURE__ */ new WeakMap(), Ca = {};
function wa() {
	var e = Sa.get(Qe ?? Ca);
	if (e) return e;
	var t = jr();
	return Sa.set(Qe ?? Ca, t), t;
}
function Ta(e, t, n, r, i, a = null) {
	var o = e, s = /* @__PURE__ */ new Map();
	if (t & 4) {
		var c = e;
		o = E ? k(/* @__PURE__ */ Mr(c)) : Xr(c, jr());
	}
	E && oe();
	var u = null, d = /* @__PURE__ */ ft(() => {
		var e = n();
		return de(e) ? e : e == null ? [] : me(e);
	}), f = /* @__PURE__ */ new Map(), p = !0;
	function m(e) {
		if (!(_.effect.f & 16384)) {
			try {
				_.pending.delete(e);
				var n = J(d);
				_.fallback = u, Da(_, n, o, t, r), u !== null && (n.length === 0 ? u.f & 33554432 ? (u.f ^= l, ka(u, null, o)) : En(u) : wn(u, () => {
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
				e ??= ya(_), !e.has(t) && !xa(_, t) && V(t);
			}
			t = n;
		}
	}
	var _ = {
		effect: vn(() => {
			var e = J(d), c = e.length;
			let g = !1;
			E && ue(o) === "[!" != (c === 0) && (o = le(), k(o), D(!1), g = !0);
			for (var _ = /* @__PURE__ */ new Set(), v = F, y = zr(), b = 0; b < c; b += 1) {
				E && Kr(O) === 8 && ri(O) === "]" && (o = O, g = !0, D(!1));
				var x = e[b], S = r(x, b), C = p ? null : s.get(S);
				C ? (C.v && Tt(C.v, x), C.i && Tt(C.i, b), y && v.unskip_effect(C.e)) : (C = Oa(s, p ? o : wa(), x, S, b, i, t, n), p || (C.e.f |= l, y && v.unskip_new_effect(C.e)), s.set(S, C)), _.add(S);
			}
			if (c === 0 && a && !u && (p ? u = B(() => a(o)) : (u = B(() => a(wa())), u.f |= l, y && v.unskip_new_effect(u))), y && u !== null && (c === 0 ? v.unskip_effect(u) : v.skip_effect(u)), c > _.size && ke("", "", ""), E && c > 0 && k(le()), !p) {
				if (f.set(v, _), y) {
					for (let [e, t] of s) _.has(e) || v.skip_effect(t.e);
					v.oncommit(m), v.ondiscard(h);
				} else m(v);
			}
			g && D(!0), J(d);
		}),
		flags: t,
		items: s,
		pending: f,
		outrogroups: null,
		fallback: u
	};
	p = !1, E && (o = O);
}
function Ea(e) {
	for (; e !== null && !(e.f & 32);) e = e.next;
	return e;
}
function Da(e, t, n, r, i) {
	var a = !!(r & 8), o = t.length, s = e.items, c = Ea(e.effect.first), u, d = null, f, p = [], m = [], h, g, _, v;
	if (a) for (v = 0; v < o; v += 1) h = t[v], g = i(h, v), _ = s.get(g).e, _.f & 33554432 || (_.nodes?.a?.measure(), (f ??= /* @__PURE__ */ new Set()).add(_));
	for (v = 0; v < o; v += 1) {
		if (h = t[v], g = i(h, v), _ = s.get(g).e, e.outrogroups !== null) for (let t of e.outrogroups) t.pending.delete(_), t.done.delete(_);
		if (_.f & 8192 && (En(_), a && (_.nodes?.a?.unfix(), (f ??= /* @__PURE__ */ new Set()).delete(_))), _.f & 33554432) {
			if (_.f ^= l, _ === c) ka(_, null, n);
			else {
				var y = d ? d.next : c;
				_ === e.effect.last && (e.effect.last = _.prev), _.prev && (_.prev.next = _.next), _.next && (_.next.prev = _.prev), Aa(e, d, _), Aa(e, _, y), ka(_, y, n), d = _, p = [], m = [], c = Ea(d.next);
				continue;
			}
		}
		if (_ !== c) {
			if (u !== void 0 && u.has(_)) {
				if (p.length < m.length) {
					var b = m[0], x;
					d = b.prev;
					var S = p[0], C = p[p.length - 1];
					for (x = 0; x < p.length; x += 1) ka(p[x], b, n);
					for (x = 0; x < m.length; x += 1) u.delete(m[x]);
					Aa(e, S.prev, C.next), Aa(e, d, S), Aa(e, C, b), c = b, d = C, --v, p = [], m = [];
				} else u.delete(_), ka(_, c, n), Aa(e, _.prev, _.next), Aa(e, _, d === null ? e.effect.first : d.next), Aa(e, d, _), d = _;
				continue;
			}
			for (p = [], m = []; c !== null && c !== _;) (u ??= /* @__PURE__ */ new Set()).add(c), m.push(c), c = Ea(c.next);
			if (c === null) continue;
		}
		_.f & 33554432 || p.push(_), d = _, c = Ea(_.next);
	}
	if (e.outrogroups !== null) {
		for (let t of e.outrogroups) t.pending.size === 0 && (ba(e, me(t.done)), e.outrogroups?.delete(t));
		e.outrogroups.size === 0 && (e.outrogroups = null);
	}
	if (c !== null || u !== void 0) {
		var ee = [];
		if (u !== void 0) for (_ of u) _.f & 8192 || ee.push(_);
		for (; c !== null;) !(c.f & 8192) && c !== e.fallback && ee.push(c), c = Ea(c.next);
		var w = ee.length;
		if (w > 0) {
			var T = r & 4 && o === 0 ? n : null;
			if (a) {
				for (v = 0; v < w; v += 1) ee[v].nodes?.a?.measure();
				for (v = 0; v < w; v += 1) ee[v].nodes?.a?.fix();
			}
			va(e, ee, T);
		}
	}
	a && qe(() => {
		if (f !== void 0) for (_ of f) _.nodes?.a?.apply();
	});
}
function Oa(e, t, n, r, i, a, o, s) {
	var c = o & 1 ? o & 16 ? xt(n) : /* @__PURE__ */ St(n, !1, !1) : null, l = o & 2 ? xt(i) : null;
	return {
		v: c,
		i: l,
		e: B(() => (a(t, c ?? n, l ?? i, s), () => {
			e.delete(r);
		}))
	};
}
function ka(e, t, n) {
	if (e.nodes) for (var r = e.nodes.start, i = e.nodes.end, a = t && !(t.f & 33554432) ? t.nodes.start : n; r !== null;) {
		var o = /* @__PURE__ */ Nr(r);
		if (Zr(a, r), r === i) return;
		r = o;
	}
}
function Aa(e, t, n) {
	t === null ? e.effect.first = n : t.next = n, n === null ? e.effect.last = t : n.prev = t;
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/blocks/html.js
function ja(e, t, n = !1, r = !1, i = !1, a = !1, o) {
	var s = e, c = "";
	if (n) {
		var l = e;
		E && (s = k(/* @__PURE__ */ Mr(l)));
	}
	_n(() => {
		var e = W;
		if (c === (c = t() ?? "")) E && oe();
		else if (n && !E) e.nodes = null, oi(l, c), c !== "" && Yi(/* @__PURE__ */ Mr(l), Jr(l));
		else if (e.nodes !== null && (Sn(e.nodes.start, e.nodes.end), e.nodes = null), c !== "") {
			if (E) {
				ri(O);
				for (var a = oe(), o = a; a !== null && (Kr(a) !== 8 || ri(a) !== "");) o = a, a = /* @__PURE__ */ Nr(a);
				if (a === null) throw ie(), w;
				Yi(O, o), s = k(a);
			} else {
				var u = Br(r ? "svg" : i ? "math" : "template", r ? te : i ? ne : void 0);
				oi(u, c);
				var d = r || i ? u : u.content;
				if (Yi(/* @__PURE__ */ Mr(d), Jr(d)), r || i) for (; /* @__PURE__ */ Mr(d);) Zr(s, /* @__PURE__ */ Mr(d));
				else Zr(s, d);
			}
		}
	});
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/css.js
function Ma(e, t) {
	mn(() => {
		e = W?.parent?.nodes?.start ?? e;
		var n = e.getRootNode(), r = n.host ? n : n.head ?? n.ownerDocument.head;
		if (!r.querySelector("#" + t.hash)) {
			let e = Br("style");
			e.id = t.hash, ti(e, t.code), Xr(r, e);
		}
	});
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/elements/class.js
function Na(e, t, n, r, i, a) {
	var o = e[b];
	if (E || o !== n || o === void 0) {
		var s = ma(n, r, a);
		E && s === ii(e, "class") || (s == null ? ai(e, "class") : t ? e.className = s : Ur(e, "class", s)), e[b] = n;
	} else if (a && i !== a) for (var c in a) {
		var l = !!a[c];
		(i == null || l !== !!i[c]) && fi(e, c, l);
	}
	return a;
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/elements/style.js
function Pa(e, t = {}, n, r) {
	for (var i in n) {
		var a = n[i];
		t[i] !== a && (n[i] == null ? ui(e, i) : li(e, i, a, r));
	}
}
function Fa(e, t, n, r) {
	var i = e[x];
	if (E || i !== t) {
		var a = _a(t, r);
		E && a === ii(e, "style") || (a == null ? ai(e, "style") : di(e, a)), e[x] = t;
	} else r && (Array.isArray(r) ? (Pa(e, n?.[0], r[0]), Pa(e, n?.[1], r[1], "important")) : Pa(e, n, r));
	return r;
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/elements/attributes.js
var Ia = Symbol("is custom element"), La = Symbol("is html"), Ra = ee ? "link" : "LINK";
function za(e, t, n, r) {
	var i = Va(e);
	if (!(E && (i[t] = ii(e, t), t === "src" || t === "srcset" || t === "href" && qr(e) === Ra))) {
		var a = i[t];
		a !== (i[t] = n) && (t === "loading" && (e[v] = n), n == null ? ai(e, t) : typeof n != "string" && Ua(e).has(t) ? e[t] = n : (!E || typeof n != "number" && typeof n != "boolean" || a !== String(n)) && Ur(e, t, n));
	}
}
function Ba(e, t, n) {
	var r = H, i = W;
	let a = E;
	E && D(!1), U(null), In(null);
	try {
		t !== "style" && (Ha.has(ii(e, "is") || qr(e)) || !customElements || customElements.get(ii(e, "is") || qr(e).toLowerCase()) ? Ua(e).has(t) : n && typeof n == "object") ? e[t] = n : za(e, t, n == null ? n : String(n));
	} finally {
		U(r), In(i), a && D(!0);
	}
}
function Va(e) {
	return e[y] ??= {
		[Ia]: qr(e).includes("-"),
		[La]: Qe == null && e.namespaceURI === "http://www.w3.org/1999/xhtml"
	};
}
var Ha = /* @__PURE__ */ new Map();
function Ua(e) {
	var t = ii(e, "is"), n = t || qr(e), r = Ha.get(n);
	if (r) return r;
	r = /* @__PURE__ */ new Set(), customElements && (t || n.includes("-")) && !customElements.get(t || n.toLowerCase()) || Ha.set(n, r);
	for (var i, a = e, o = Element.prototype; o !== a;) {
		for (var s in i = ve(a), i) i[s].set && s !== "innerHTML" && s !== "textContent" && s !== "innerText" && r.add(s);
		a = xe(a);
	}
	return r;
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/elements/bindings/this.js
function Wa(e, t) {
	return e === t || e?.[h] === t;
}
function Ga(e = Ue(), t, n, r) {
	var i = A.r, a = W;
	return mn(() => {
		var o, s;
		return gn(() => {
			o = s, s = r?.() || [], Y(() => {
				Wa(n(...s), e) || (t(e, ...s), o && Wa(n(...o), e) && t(null, ...o));
			});
		}), () => {
			let r = a;
			for (; r !== i && r.parent !== null && r.parent.f & 33554432;) r = r.parent;
			let o = () => {
				s && Wa(n(...s), e) && t(null, ...s);
			}, c = r.teardown;
			r.teardown = () => {
				o(), c?.();
			};
		};
	}), e;
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/reactivity/store.js
var Ka = !1;
function qa(e) {
	var t = Ka;
	try {
		return Ka = !1, [e(), Ka];
	} finally {
		Ka = t;
	}
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/reactivity/props.js
function Ja(e, t, n, r) {
	var i = !0, a = !!(n & 8), o = !!(n & 16), s = r, c = !0, l = void 0, u = () => o && i ? (l ??= /* @__PURE__ */ st(r), J(l)) : (c && (c = !1, s = o ? Y(r) : r), s);
	let d;
	if (a) {
		var f = h in e || _ in e;
		d = _e(e, t)?.set ?? (f && t in e ? (n) => e[t] = n : void 0);
	}
	var p, m = !1;
	a ? [p, m] = qa(() => e[t]) : p = e[t], p === void 0 && r !== void 0 && (p = u(), d && (i && Fe(t), d(p)));
	var g = i ? () => {
		var n = e[t];
		return n === void 0 ? u() : (c = !0, n);
	} : () => {
		var n = e[t];
		return n !== void 0 && (s = void 0), n === void 0 ? s : n;
	};
	if (i && !(n & 4)) return g;
	if (d) {
		var v = e.$$legacy;
		return (function(e, t) {
			return arguments.length > 0 ? ((!i || !t || v || m) && d(t ? g() : e), e) : g();
		});
	}
	var y = !1, b = (n & 1 ? st : ft)(() => (y = !1, g()));
	a && J(b);
	var x = W;
	return (function(e, t) {
		if (arguments.length > 0) {
			let n = t ? J(b) : i && a ? wr(e) : e;
			return N(b, n), y = !0, s !== void 0 && (s = n), e;
		}
		return jn && y || x.f & 16384 ? b.v : J(b);
	});
}
// node_modules/.pnpm/svelte@5.59.2_@typescript-eslint+types@8.74.0/node_modules/svelte/src/legacy/legacy-client.js
function Ya(e) {
	return new Xa(e);
}
var Xa = class {
	#e;
	#t;
	constructor(e) {
		var t = /* @__PURE__ */ new Map(), n = (e, n) => {
			var r = /* @__PURE__ */ St(n, !1, !1);
			return t.set(e, r), r;
		};
		let r = new Proxy({
			...e.props || {},
			$$events: {}
		}, {
			get(e, r) {
				return J(t.get(r) ?? n(r, Reflect.get(e, r)));
			},
			has(e, r) {
				return r === _ || (J(t.get(r) ?? n(r, Reflect.get(e, r))), Reflect.has(e, r));
			},
			set(e, r, i) {
				return N(t.get(r) ?? n(r, i), i), Reflect.set(e, r, i);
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
		this.#t = e.hydrate ? aa(e.component, i) : ia(e.component, i), e?.props?.$$host && e.sync !== !1 || z(), this.#e = r.$$events;
		for (let e of Object.keys(this.#t)) e !== "$set" && e !== "$destroy" && e !== "$on" && ge(this, e, {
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
			la(this.#t);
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
}, Za;
typeof HTMLElement == "function" && (Za = class extends HTMLElement {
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
					let n = Br("slot");
					e !== "default" && (n.name = e), Qi(t, n);
				};
			}
			let t = {}, n = $a(this);
			for (let r of this.$$s) r in n && (r === "default" && !this.$$d.children ? (this.$$d.children = e(r), t.default = !0) : t[r] = e(r));
			for (let e of this.attributes) {
				let t = this.$$g_p(e.name);
				t in this.$$d || (this.$$d[t] = Qa(t, e.value, this.$$p_d, "toProp"));
			}
			for (let e in this.$$p_d) !(e in this.$$d) && this[e] !== void 0 && (this.$$d[e] = this[e], delete this[e]);
			this.$$c = Ya({
				component: this.$$ctor,
				target: this.$$shadowRoot || this,
				props: {
					...this.$$d,
					$$slots: t,
					$$host: this
				}
			}), this.$$me = fn(() => {
				gn(() => {
					this.$$r = !0;
					for (let e of he(this.$$c)) {
						if (!this.$$p_d[e]?.reflect) continue;
						this.$$d[e] = this.$$c[e];
						let t = Qa(e, this.$$d[e], this.$$p_d, "toAttribute");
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
		this.$$r || (e = this.$$g_p(e), this.$$d[e] = Qa(e, n, this.$$p_d, "toProp"), this.$$c?.$set({ [e]: this.$$d[e] }));
	}
	disconnectedCallback() {
		this.$$cn = !1, Promise.resolve().then(() => {
			!this.$$cn && this.$$c && (this.$$c.$destroy(), this.$$me(), this.$$c = void 0);
		});
	}
	$$g_p(e) {
		return he(this.$$p_d).find((t) => this.$$p_d[t].attribute === e || !this.$$p_d[t].attribute && t.toLowerCase() === e) || e;
	}
});
function Qa(e, t, n, r) {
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
function $a(e) {
	let t = {};
	return e.childNodes.forEach((e) => {
		t[e.slot || "default"] = !0;
	}), t;
}
function eo(e, t, n, r, i, a) {
	let o = class extends Za {
		constructor() {
			super(e, n, i), this.$$p_d = t;
		}
		static get observedAttributes() {
			return he(t).map((e) => (t[e].attribute || e).toLowerCase());
		}
	};
	return he(t).forEach((e) => {
		ge(o.prototype, e, {
			get() {
				return this.$$c && e in this.$$c ? this.$$c[e] : this.$$d[e];
			},
			set(n) {
				n = Qa(e, n, t), this.$$d[e] = n;
				var r = this.$$c;
				r && (_e(r, e)?.get ? r[e] = n : r.$set({ [e]: n }));
			}
		});
	}), r.forEach((e) => {
		ge(o.prototype, e, { get() {
			return this.$$c?.[e];
		} });
	}), a && (o = a(o)), e.element = o, o;
}
// src/helpers/promise-timeout.ts
var to = class e extends Error {
	constructor(t, ...n) {
		super(...n), Error.captureStackTrace && Error.captureStackTrace(this, e), this.name = "TimeoutError", this.timeout = t, this.message = `Timed out in ${t} ms.`;
	}
}, no = (e, t) => {
	let n = new Promise((t, n) => {
		setTimeout(() => {
			n(new to(e));
		}, e);
	});
	return Promise.race([t, n]);
}, ro = (e) => {
	if (typeof e.getCardSize == "function") try {
		return no(500, e.getCardSize()).catch(() => 1);
	} catch {
		return 1;
	}
	return customElements.get(e.localName) ? 1 : customElements.whenDefined(e.localName).then(() => ro(e));
}, io = /* @__PURE__ */ Xi("<span class=\"loading svelte-lv9s7p\">Loading...</span>"), ao = /* @__PURE__ */ Xi("<div><!></div>"), oo = {
	hash: "svelte-lv9s7p",
	code: ".loading.svelte-lv9s7p {padding:1em;display:block;}.animation.svelte-lv9s7p {hui-card {display:flex;flex-direction:column;}}.outer-container.animation.svelte-lv9s7p {transition:margin-bottom 0.35s ease;}.outer-container.animation.open.svelte-lv9s7p,\n  .outer-container.animation.opening.svelte-lv9s7p {margin-bottom:inherit;}.outer-container.animation.close.svelte-lv9s7p,\n  .outer-container.animation.closing.svelte-lv9s7p {margin-bottom:var(--expander-animation-height, -100%);}.outer-container.animation.opening.svelte-lv9s7p {\n    animation: svelte-lv9s7p-fadeInOpacity 0.5s forwards ease;\n    -webkit-animation: svelte-lv9s7p-fadeInOpacity 0.5s forwards ease;}.outer-container.animation.closing.svelte-lv9s7p {\n      animation: svelte-lv9s7p-fadeOutOpacity 0.5s forwards ease;\n      -webkit-animation: svelte-lv9s7p-fadeOutOpacity 0.5s forwards ease;}.outer-container.svelte-lv9s7p > hui-card {margin-top:var(--child-card-margin-top, 0px);}\n  @keyframes svelte-lv9s7p-fadeInOpacity {\n      0% {\n          opacity: 0;\n      }\n      100% {\n          opacity: 1;\n      }\n  }\n  @-webkit-keyframes svelte-lv9s7p-fadeInOpacity {\n      0% {\n          opacity: 0;\n      }\n      100% {\n          opacity: 1;\n      }\n  }\n    @keyframes svelte-lv9s7p-fadeOutOpacity {\n      0% {\n          opacity: 1;\n      }\n      100% {\n          opacity: 0;\n      }\n  }\n  @-webkit-keyframes svelte-lv9s7p-fadeOutOpacity {\n      0% {\n          opacity: 1;\n      }\n      100% {\n          opacity: 0;\n      }\n  }"
};
function so(e, t) {
	Ve(t, !0), Ma(e, oo);
	let n = Ja(t, "config", 7), r = Ja(t, "hass", 7), i = Ja(t, "preview", 7), a = Ja(t, "marginTop", 7, "0px"), o = Ja(t, "open", 7), s = Ja(t, "animation", 7, !0), c = Ja(t, "animationState", 7), l = Ja(t, "clearCardCss", 7, !1), u = null, d = /* @__PURE__ */ M(null), f = /* @__PURE__ */ M(!0), p = /* @__PURE__ */ M(0), m = Y(() => JSON.parse(JSON.stringify(n())));
	un(() => {
		J(d) && (J(d).hass = r());
	}), un(() => {
		J(d) && i() !== void 0 && (J(d).preview = i());
	}), un(() => {
		J(d) && (m.disabled = !o(), J(d)._element?.dispatchEvent(new CustomEvent("card-visibility-changed", {
			detail: { value: o() },
			bubbles: !0,
			composed: !1
		})));
	}), da(async () => {
		let e = document.createElement("hui-card");
		e.hass = r(), e.preview = i(), m.disabled = !o(), e.config = m, e.load(), u?.appendChild(e), N(d, e, !0), N(f, !1), J(d).addEventListener("ll-upgrade", (e) => {
			e.stopPropagation(), J(d)?._element && r() && (J(d)._element.hass = r());
		}, { capture: !0 }), l() && (e.style.setProperty("--ha-card-background", "transparent"), e.style.setProperty("--ha-card-box-shadow", "none"), e.style.setProperty("--ha-card-border-color", "transparent"), e.style.setProperty("--ha-card-border-width", "0px"), e.style.setProperty("--ha-card-backdrop-filter", "none")), s() && (N(p, await ro(e) * 56), u && N(p, J(p) + (window.getComputedStyle(u).marginTop ? parseFloat(window.getComputedStyle(u).marginTop) : 0)), new ResizeObserver((e) => {
			for (let t of e) if (t.contentBoxSize) {
				let e = Array.isArray(t.contentBoxSize) ? t.contentBoxSize[0] : t.contentBoxSize;
				e.blockSize && (N(p, e.blockSize, !0), J(d) && N(p, J(p) + (window.getComputedStyle(J(d)).marginTop ? parseFloat(window.getComputedStyle(J(d)).marginTop) : 0)));
			} else t.contentRect && (N(p, t.contentRect.height, !0), J(d) && N(p, J(p) + (window.getComputedStyle(J(d)).marginTop ? parseFloat(window.getComputedStyle(J(d)).marginTop) : 0)));
		}).observe(e));
	});
	var h = {
		get config() {
			return n();
		},
		set config(e) {
			n(e), z();
		},
		get hass() {
			return r();
		},
		set hass(e) {
			r(e), z();
		},
		get preview() {
			return i();
		},
		set preview(e) {
			i(e), z();
		},
		get marginTop() {
			return a();
		},
		set marginTop(e = "0px") {
			a(e), z();
		},
		get open() {
			return o();
		},
		set open(e) {
			o(e), z();
		},
		get animation() {
			return s();
		},
		set animation(e = !0) {
			s(e), z();
		},
		get animationState() {
			return c();
		},
		set animationState(e) {
			c(e), z();
		},
		get clearCardCss() {
			return l();
		},
		set clearCardCss(e = !1) {
			l(e), z();
		}
	}, g = ao(), _ = Pr(g), v = (e) => {
		Qi(e, io());
	};
	return fa(_, (e) => {
		J(f) && e(v);
	}), se(g), Ga(g, (e) => u = e, () => u), _n(() => {
		Na(g, 1, `outer-container${o() ? " open" : " close"}${s() ? " animation " + c() : ""}`, "svelte-lv9s7p"), Fa(g, `--child-card-margin-top: ${(o() ? a() : "0px") ?? ""};${J(p) ? ` --expander-animation-height: -${J(p)}px;` : ""}`);
	}), Qi(e, g), He(h);
}
customElements.define("expander-sub-card", eo(so, {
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
var co = (e, t) => {
	e.dispatchEvent?.(new CustomEvent("haptic", {
		detail: t,
		bubbles: !0,
		composed: !0
	}));
}, lo = 10, uo = 10, fo = (e, t, n = {}) => {
	let { retries: r = lo, delay: i = uo, shouldReject: a = !0, signal: o } = n, s = n.rejectMessage ?? "Could not get the result after {{ retries }} retries";
	return new Promise((n, c) => {
		let l = 0, u = () => {
			let o = e();
			t(o) ? n(o) : (l++, l < r ? setTimeout(u, i) : a ? c(Error(s.replace(/\{\{\s*retries\s*\}\}/g, `${r}`))) : n(o));
		};
		o?.throwIfAborted(), o?.addEventListener("abort", () => {
			c(o.reason);
		}, { once: !0 }), u();
	});
}, po = "[home-assistant-javascript-templates]", mo = /^(?!ref\.)([a-z_]+)\.(\w+)$/, ho, go, _o, vo;
(function(e) {
	e.UNKNOWN = "unknown", e.UNAVAILABLE = "unavailable";
})(ho ||= {}), function(e) {
	e.AREA_ID = "area_id", e.NAME = "name";
}(go ||= {}), function(e) {
	e.PANEL_URL = "panel_url", e.LANG = "lang";
}(_o ||= {}), function(e) {
	e.LOCATION_CHANGED = "location-changed", e.TRANSLATIONS_UPDATED = "translations-updated", e.POPSTATE = "popstate", e.SUBSCRIBE_ENTITIES = "subscribe_entities";
}(vo ||= {});
var yo = "refs", bo = (e) => e.reduce((e, t) => {
	let [n, r] = t;
	return e[n.replace(mo, "$2")] = r, e;
}, {}), xo = (e) => e.includes("."), So = "ref", Co = "value", wo = "toJSON", To = (e) => `${So}.${e}`;
function Eo(e, t, n) {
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
			if (xo(t)) return f(t), m(e.hass.states[t], n);
			throw SyntaxError(`${po}: states method cannot be used with a domain, use it as an object instead.`);
		}, { get(t, n) {
			if (xo(n)) return f(n), h(e.hass.states[n]);
			let r = Object.entries(e.hass.states).filter(([e]) => e.startsWith(n));
			return r.length || u(n), new Proxy(bo(r), { get: (e, t) => (f(`${n}.${t}`), h(e[t])) });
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
			return this.states(e) ? !(this.is_state(e, ho.UNKNOWN) || this.is_state(e, ho.UNAVAILABLE)) : (l(e), !1);
		},
		entities: new Proxy((t) => {
			if (t === void 0) return e.hass.entities;
			if (xo(t)) return f(t), e.hass.entities[t];
			let n = a().filter(([e]) => e.startsWith(t));
			return n.length || u(t), new Proxy(bo(n), { get: (e, n) => (f(`${t}.${n}`), e[n]) });
		}, { get: (e, t) => e(t) }),
		entity_prop(t, n) {
			return f(t), e.hass.entities[t]?.[n];
		},
		is_entity_prop(e, t, n) {
			return this.entity_prop(e, t) === n;
		},
		devices: new Proxy((t) => {
			if (t === void 0) return e.hass.devices;
			if (xo(t)) throw SyntaxError(`${po}: devices method cannot be used with an entity id, you should use a device id instead.`);
			return e.hass.devices[t];
		}, { get(t, n) {
			if (xo(n)) throw SyntaxError(`${po}: devices cannot be accesed using an entity id, you should use a device id instead.`);
			return e.hass.devices[n];
		} }),
		device_attr(t, n) {
			if (xo(t)) {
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
			return xo(t) ? (f(t), e.hass.entities[t]?.device_id) : i().find((e) => e[1].name === t)?.[0];
		},
		device_name(t) {
			if (xo(t)) {
				f(t);
				let n = e.hass.entities[t]?.device_id;
				return e.hass.devices[n]?.name ?? void 0;
			}
			return e.hass.devices[t]?.name ?? void 0;
		},
		areas: () => r().map(([, e]) => e.area_id),
		area_id(t) {
			if (t in e.hass.devices) return this.device_attr(t, go.AREA_ID);
			let n = e.hass.entities[t]?.device_id;
			return n ? this.device_attr(n, go.AREA_ID) : r().find(([, e]) => e.name === t)?.[1]?.area_id;
		},
		area_name(t) {
			let n;
			t in e.hass.devices && (n = this.device_attr(t, go.AREA_ID));
			let i = e.hass.entities[t]?.device_id;
			return i && (n = this.device_attr(i, go.AREA_ID)), r().find(([, e]) => e.area_id === t || e.area_id === n)?.[1]?.name;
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
			let r = To(t);
			if (s.has(t)) return s.get(t);
			let i = new Proxy({
				[Co]: n,
				[wo]() {
					return this[Co];
				}
			}, {
				get(e, t, n) {
					if (t === Co || t === wo) return p(r), Reflect.get(e, t, n);
					d(`${t} is not a valid ${So} property. A ${So} only exposes a "${Co}" property`);
				},
				set: (t, n, i) => n === Co ? (t[Co] = i, e({ c: { [r]: {} } }), !0) : (d(`property "${n}" cannot be set in a ${So}`), !1)
			});
			return s.set(t, i), i;
		},
		unref(e, t) {
			let n = To(t);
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
			switch (Object.values(_o).includes(r) && p(r), r) {
				case _o.PANEL_URL: return window.location.pathname;
				case _o.LANG: return e.hass.language;
			}
			n && console.warn(`clientSideProxy should only be used to access these variables: ${Object.values(_o).join(", ")}`);
		} })
	};
}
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
var Oo = class {
	constructor(e) {
		this._clientSideEntities = Object.values(_o), this._updateSubscriptionsTimeoutTimer = void 0, this._updateSubscriptionsTimeoutDelay = 1, this._callback = e, this._subscriptions = /* @__PURE__ */ new Map(), this._panelUrlCallbackBinded = this._panelUrlCallback.bind(this), this._langCallbackBinded = this._langCallback.bind(this);
	}
	_buildSubscribeEntityEvent(e) {
		return { c: { [e]: {} } };
	}
	_isHomeAssistantEntity(e) {
		return mo.test(e);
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
		this._callback(this._buildSubscribeEntityEvent(_o.PANEL_URL));
	}
	_langCallback() {
		this._callback(this._buildSubscribeEntityEvent(_o.LANG));
	}
	_updateWebSocketSubscription(e) {
		let t = () => Do(this, void 0, void 0, function* () {
			try {
				if (e.length > 0) return yield (yield window.hassConnection).conn.subscribeMessage((e) => this._callback(e), {
					type: vo.SUBSCRIBE_ENTITIES,
					entity_ids: e
				});
			} catch (e) {
				console.error(`${po}: ${e}`);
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
		e.includes(_o.PANEL_URL) ? (window.addEventListener(vo.LOCATION_CHANGED, this._panelUrlCallbackBinded), window.addEventListener(vo.POPSTATE, this._panelUrlCallbackBinded)) : (window.removeEventListener(vo.LOCATION_CHANGED, this._panelUrlCallbackBinded), window.removeEventListener(vo.POPSTATE, this._panelUrlCallbackBinded)), e.includes(_o.LANG) ? window.addEventListener(vo.TRANSLATIONS_UPDATED, this._langCallbackBinded) : window.removeEventListener(vo.TRANSLATIONS_UPDATED, this._langCallbackBinded);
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
}, ko = class {
	constructor(e, t) {
		let { throwErrors: n = !1, throwWarnings: r = !0, variables: i = {}, refs: a = {}, refsVariableName: o = yo, autoReturn: s = !0 } = t;
		this._templateSubscriber = new Oo(this._entityWatchCallback.bind(this)), this._throwErrors = n, this._throwWarnings = r, this._variables = i, this._refsVariableName = o, this._autoReturn = s, this._clientSideEntitiesRegExp = RegExp(`(^|[ \\?(+:\\{\\[><,])(${Object.values(_o).join("|")})($|[ \\?)+:\\}\\]><.,])`, "gm"), this._scopped = Eo(e, n, r), this.refs = a;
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
}, Ao = class {
	constructor(e, t = {}) {
		this._renderer = fo(() => e.hass, (e) => !!(e && e.areas && e.devices && e.entities && e.states && e.user), {
			retries: 100,
			delay: 50,
			rejectMessage: "The provided element doesn't contain a proper or initialised hass object"
		}).then(() => new ko(e, t));
	}
	getRenderer() {
		return this._renderer;
	}
};
// src/helpers/templates.ts
function jo(e = {}, t = {}) {
	return new Ao(document.querySelector("home-assistant"), {
		autoReturn: !1,
		variables: e,
		refs: t,
		refsVariableName: "variables"
	}).getRenderer();
}
function Mo(e) {
	return !e || typeof e != "string" ? !1 : String(e).trim().startsWith("[[[") && String(e).trim().endsWith("]]]");
}
function No(e, t, n, r = {}) {
	if (!Mo(n)) throw Error("Not a valid JS template");
	return n = String(n).trim().slice(3, -3), e.then((e) => e.trackTemplate(n, t, { variables: r }));
}
function Po(e, t, n) {
	e.then((e) => {
		e.refs[t] = n;
	});
}
function Fo(e, t) {
	e.then((e) => {
		let n = t.detail;
		Object.keys(n).forEach((t) => {
			let r = n[t].property, i = n[t].value, a = `${t}_${r}`;
			e.refs[a] = i;
		});
	});
}
function Io(e, t) {
	let n = Fo.bind(null, e);
	return document.addEventListener(t, n), () => {
		document.removeEventListener(t, n);
	};
}
// node_modules/.pnpm/shadow-dom-selector@6.2.3_get-promisable-result@2.1.1/node_modules/shadow-dom-selector/dist/esm/index.js
function Lo(e, t, n, r) {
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
var Ro = "$", zo = ":host", Bo = "invalid selector", Vo = 10, Ho = 10, Uo = !1, Wo = "Wrong parameters have been provided.", Go = () => `You can not select a shadowRoot (${Ro}) of the document.`, Ko = () => `You can not select a shadowRoot (${Ro}) of a shadowRoot.`, qo = (e) => typeof e == "string", Jo = (e) => !!e && (e instanceof Document || e instanceof Element || e instanceof ShadowRoot), Yo = (e) => {
	return t = e, Object.prototype.toString.call(t) === "[object Object]" && (Object.keys(e).length === 0 || [
		"retries",
		"delay",
		"shouldReject"
	].some((t) => t in e));
	var t;
}, Xo = (e, t, n) => {
	if (qo(e)) return Yo(t) ? [
		document,
		e,
		t.retries ?? Vo,
		t.delay ?? Ho,
		t.shouldReject ?? Uo
	] : [
		document,
		e,
		Vo,
		Ho,
		Uo
	];
	if (Jo(e) && qo(t)) return Yo(n) ? [
		e,
		t,
		n.retries ?? Vo,
		n.delay ?? Ho,
		n.shouldReject ?? Uo
	] : [
		e,
		t,
		Vo,
		Ho,
		Uo
	];
	throw TypeError(Wo);
};
function Zo(e, t) {
	return function(e) {
		return e.split(",").map((e) => e.trim());
	}(e).map((e) => t(function(e) {
		return e.split(Ro).map((e) => e.trim());
	}(e)));
}
function Qo(e, t) {
	return `${e} cannot be used with a selector ending in a shadowRoot (${Ro}).${t ? ` If you want to select a shadowRoot, use ${t} instead.` : ""}`;
}
function $o(e) {
	return e instanceof Promise ? e : Promise.resolve(e);
}
function es(e, t) {
	let n = null, r = e.length;
	for (let i = 0; i < r; i++) {
		if (i === 0) {
			if (e[i].length) n = t.querySelector(e[i]);
			else {
				if (t instanceof Document) throw SyntaxError(Go());
				if (t instanceof ShadowRoot) throw SyntaxError(Ko());
				n = t.shadowRoot?.querySelector(e[++i]) || null;
			}
		} else n = n.shadowRoot?.querySelector(`${zo} ${e[i]}`) || null;
		if (n === null) return null;
	}
	return n;
}
function ts(e, t) {
	let n = [...e], r = n.pop();
	return n.length ? (es(n, t)?.shadowRoot)?.querySelectorAll(`${zo} ${r}`) || null : t.querySelectorAll(r);
}
function ns(e, t) {
	if (e.length === 1 && !e[0].length) {
		if (t instanceof Document) throw SyntaxError(Go());
		if (t instanceof ShadowRoot) throw SyntaxError(Ko());
		return t.shadowRoot;
	}
	return es(e, t)?.shadowRoot || null;
}
function rs(e, t, n = "querySelector", r = "shadowRootQuerySelector") {
	let i = Zo(t, (e) => {
		if (!e[e.length - 1].length) throw SyntaxError(Qo(n, r));
		return e;
	}), a = i.length;
	for (let t = 0; t < a; t++) {
		let n = es(i[t], e);
		if (n) return n;
	}
	return null;
}
function is(e, t, n = "querySelectorAll") {
	let r = Zo(t, (e) => {
		if (!e[e.length - 1].length) throw SyntaxError(Qo(n));
		return e;
	}), i = r.length;
	for (let t = 0; t < i; t++) {
		let n = ts(r[t], e);
		if (n?.length) return n;
	}
	return document.querySelectorAll(Bo);
}
function as(e, t, n = "shadowRootQuerySelector", r = "querySelector") {
	let i = Zo(t, (e) => {
		if (e.pop().length) throw SyntaxError(function(e, t) {
			return `${e} must be used with a selector ending in a shadowRoot (${Ro}). If you don't want to select a shadowRoot, use ${t} instead.`;
		}(n, r));
		return e;
	}), a = i.length;
	for (let t = 0; t < a; t++) {
		let n = ns(i[t], e);
		if (n) return n;
	}
	return null;
}
var os = (e, t) => {
	let n = e.querySelectorAll(t);
	if (n.length) return n;
	if (e instanceof Element && e.shadowRoot) {
		let n = os(e.shadowRoot, t);
		if (n.length) return n;
	}
	let r = Array.from(e.querySelectorAll("*"));
	for (let e of r) {
		let n = os(e, t);
		if (n.length) return n;
	}
	return document.querySelectorAll(Bo);
}, ss = (e, t, n, r, i) => fo(() => os(e, t), (e) => !!e.length, {
	retries: n,
	delay: r,
	shouldReject: i
});
function cs(e, t, n) {
	return Lo(this, void 0, void 0, function* () {
		return yield function(e, t, n, r, i) {
			return Lo(this, void 0, void 0, function* () {
				return fo(() => rs(e, t, "asyncQuerySelector", "asyncShadowRootQuerySelector"), (e) => !!e, {
					retries: n,
					delay: r,
					shouldReject: i
				});
			});
		}(...Xo(e, t, n));
	});
}
function ls(e, t, n) {
	return Lo(this, void 0, void 0, function* () {
		return function(e, t, n, r, i) {
			return Lo(this, void 0, void 0, function* () {
				return fo(() => is(e, t, "asyncQuerySelectorAll"), (e) => !!e.length, {
					retries: n,
					delay: r,
					shouldReject: i
				});
			});
		}(...Xo(e, t, n));
	});
}
function us(e, t, n) {
	return Lo(this, void 0, void 0, function* () {
		return function(e, t, n, r, i) {
			return Lo(this, void 0, void 0, function* () {
				return fo(() => as(e, t, "asyncShadowRootQuerySelector", "asyncQuerySelector"), (e) => !!e, {
					retries: n,
					delay: r,
					shouldReject: i
				});
			});
		}(...Xo(e, t, n));
	});
}
var ds = class e {
	constructor(e, t) {
		e instanceof Node || e instanceof Promise ? (this._element = e, this._asyncParams = Object.assign({
			retries: Vo,
			delay: Ho,
			shouldReject: Uo
		}, t || {})) : (this._element = document, this._asyncParams = Object.assign({
			retries: Vo,
			delay: Ho,
			shouldReject: Uo
		}, e || {}));
	}
	get element() {
		return $o(this._element).then((e) => {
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
		let t = $o(this._element).then((e) => {
			if (e instanceof Document || e instanceof ShadowRoot || e === null || e instanceof NodeList && e.length === 0) {
				if (!this._asyncParams.shouldReject) return null;
				throw SyntaxError("The \"$\" method can only be called in an element with a ShadowRoot.");
			}
			return e instanceof NodeList ? us(e[0], Ro, this._asyncParams) : us(e, Ro, this._asyncParams);
		});
		return new e(t, this._asyncParams);
	}
	get all() {
		return $o(this._element).then((e) => {
			if (e instanceof NodeList) {
				if (e.length === 0 && this._asyncParams.shouldReject) throw SyntaxError("The \"all\" method can only be called in a valid element.");
				return e;
			}
			if (!this._asyncParams.shouldReject) return document.querySelectorAll(Bo);
			throw SyntaxError("The \"all\" method can only be called in a NodeList element.");
		});
	}
	get asyncParams() {
		return this._asyncParams;
	}
	eq(e) {
		return Lo(this, void 0, void 0, function* () {
			return $o(this._element).then((t) => {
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
		let n = $o(this._element).then((e) => {
			if (e === null || e instanceof NodeList && e.length === 0) {
				if (!this._asyncParams.shouldReject) return null;
				throw SyntaxError("The \"query\" method can only be called from a defined element.");
			}
			return e instanceof NodeList ? ls(e[0], t, this._asyncParams) : ls(e, t, this._asyncParams);
		});
		return new e(n, this._asyncParams);
	}
	deepQuery(t) {
		let n = $o(this._element).then((e) => {
			if (e === null || e instanceof NodeList && e.length === 0) {
				if (!this._asyncParams.shouldReject) return null;
				throw SyntaxError("The \"deepQuery\" method can only be called from a defined element.");
			}
			return e instanceof NodeList ? Promise.race(Array.from(e).map((e) => ss(e, t, this._asyncParams.retries, this._asyncParams.delay, this._asyncParams.shouldReject))) : ss(e, t, this._asyncParams.retries, this._asyncParams.delay, this._asyncParams.shouldReject);
		});
		return new e(n, this._asyncParams);
	}
}, fs = "$", ps = {
	retries: 100,
	delay: 50,
	shouldReject: !1,
	eventThreshold: 450
}, ms, hs, Z, gs, Q;
(function(e) {
	e.HOME_ASSISTANT = "HOME_ASSISTANT", e.HOME_ASSISTANT_MAIN = "HOME_ASSISTANT_MAIN", e.HA_DRAWER = "HA_DRAWER", e.HA_SIDEBAR = "HA_SIDEBAR", e.PARTIAL_PANEL_RESOLVER = "PARTIAL_PANEL_RESOLVER";
})(ms ||= {}), function(e) {
	e.HA_PANEL_LOVELACE = "HA_PANEL_LOVELACE", e.HUI_ROOT = "HUI_ROOT", e.HEADER = "HEADER", e.HUI_VIEW = "HUI_VIEW";
}(hs ||= {}), function(e) {
	e.HA_MORE_INFO_DIALOG = "HA_MORE_INFO_DIALOG", e.HA_DIALOG = "HA_DIALOG", e.HA_DIALOG_CONTENT = "HA_DIALOG_CONTENT", e.HA_MORE_INFO_DIALOG_INFO = "HA_MORE_INFO_DIALOG_INFO", e.HA_DIALOG_MORE_INFO_HISTORY_AND_LOGBOOK = "HA_DIALOG_MORE_INFO_HISTORY_AND_LOGBOOK", e.HA_DIALOG_MORE_INFO_SETTINGS = "HA_DIALOG_MORE_INFO_SETTINGS";
}(Z ||= {}), function(e) {
	e.ON_LISTEN = "onListen", e.ON_PANEL_LOAD = "onPanelLoad", e.ON_LOVELACE_PANEL_LOAD = "onLovelacePanelLoad", e.ON_MORE_INFO_DIALOG_OPEN = "onMoreInfoDialogOpen", e.ON_HISTORY_AND_LOGBOOK_DIALOG_OPEN = "onHistoryAndLogBookDialogOpen", e.ON_SETTINGS_DIALOG_OPEN = "onSettingsDialogOpen";
}(gs ||= {}), function(e) {
	e.HOME_ASSISTANT = "home-assistant", e.HOME_ASSISTANT_MAIN = "home-assistant-main", e.HA_DRAWER = "ha-drawer", e.HA_SIDEBAR = "ha-sidebar", e.PARTIAL_PANEL_RESOLVER = "partial-panel-resolver", e.HA_PANEL_LOVELACE = "ha-panel-lovelace", e.HUI_ROOT = "hui-root", e.HEADER = ".header", e.HUI_VIEW = "hui-view", e.HA_MORE_INFO_DIALOG = "ha-more-info-dialog", e.HA_DIALOG = "ha-dialog", e.HA_ADAPTATIVE_DIALOG = "ha-adaptive-dialog", e.HA_DIALOG_CONTENT = ".content", e.HA_MORE_INFO_DIALOG_INFO = "ha-more-info-info", e.HA_DIALOG_MORE_INFO_HISTORY_AND_LOGBOOK = "ha-more-info-history-and-logbook", e.HA_DIALOG_MORE_INFO_SETTINGS = "ha-more-info-settings", e.DIV = "div", e.FIRST_CHILD = ":scope > *";
}(Q ||= {});
var _s = { [ms.HOME_ASSISTANT]: {
	selector: Q.HOME_ASSISTANT,
	children: { shadowRoot: {
		selector: fs,
		children: { [ms.HOME_ASSISTANT_MAIN]: {
			selector: Q.HOME_ASSISTANT_MAIN,
			children: { shadowRoot: {
				selector: fs,
				children: { [ms.HA_DRAWER]: {
					selector: Q.HA_DRAWER,
					children: {
						[ms.HA_SIDEBAR]: {
							selector: Q.HA_SIDEBAR,
							children: { shadowRoot: { selector: fs } }
						},
						[ms.PARTIAL_PANEL_RESOLVER]: { selector: Q.PARTIAL_PANEL_RESOLVER }
					}
				} }
			} }
		} }
	} }
} }, vs = { [hs.HA_PANEL_LOVELACE]: {
	selector: Q.HA_PANEL_LOVELACE,
	children: { shadowRoot: {
		selector: fs,
		children: { [hs.HUI_ROOT]: {
			selector: Q.HUI_ROOT,
			children: { shadowRoot: {
				selector: fs,
				children: {
					[hs.HEADER]: { selector: Q.HEADER },
					[hs.HUI_VIEW]: { selector: Q.HUI_VIEW }
				}
			} }
		} }
	} }
} }, ys = { shadowRoot: {
	selector: fs,
	children: { [Z.HA_MORE_INFO_DIALOG]: {
		selector: Q.HA_MORE_INFO_DIALOG,
		children: { shadowRoot: {
			selector: fs,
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
} }, bs = (e, t, n, r = !1) => Object.entries(t || {}).reduce((t, i) => {
	let [a, o] = i;
	if (o.selector === fs && n) return o.children ? Object.assign(Object.assign({}, t), bs(e, o.children, n, !0)) : t;
	let s = n ? n.then((t) => {
		return t ? cs(t, (n = o.selector, r ? "$ " + n : n), e) : null;
		var n;
	}) : cs(o.selector, e);
	return t[a] = {
		element: s,
		children: bs(e, o.children, s),
		selector: new ds(s, e)
	}, t;
}, {}), xs = (e, t) => {
	let n = Object.entries(t);
	for (let t of n) {
		if (t[0] === e) return t[1];
		{
			let n = xs(e, t[1].children);
			if (n) return n;
		}
	}
}, Ss = (e, t) => Object.keys(e).reduce((e, n) => {
	let r = xs(n, t);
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
}, {}), Cs = class {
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
}, ws = new class extends Cs {
	constructor(e = {}) {
		super(), this._config = Object.assign(Object.assign({}, ps), e), this._timestaps = {};
	}
	_dispatchEvent(e, t) {
		let n = Date.now();
		this._timestaps[e] && n - this._timestaps[e] < this._config.eventThreshold || (this._timestaps[e] = n, this.dispatchEvent(new CustomEvent(e, { detail: t })));
	}
	_updateDialogElements(e = Z.HA_MORE_INFO_DIALOG_INFO) {
		this._dialogTree = bs(this._config, ys, this._haRootElements.HOME_ASSISTANT.element);
		let t = Ss(Z, this._dialogTree);
		t.HA_DIALOG_CONTENT.element.then((e) => {
			this._dialogsContentObserver.disconnect(), this._dialogsContentObserver.observe(e, { childList: !0 });
		}), this._haDialogElements = ((e, t) => [
			Z.HA_MORE_INFO_DIALOG,
			Z.HA_DIALOG,
			Z.HA_DIALOG_CONTENT,
			t
		].reduce((t, n) => (t[n] = e[n], t), {}))(t, e);
		let n = {
			[Z.HA_MORE_INFO_DIALOG_INFO]: gs.ON_MORE_INFO_DIALOG_OPEN,
			[Z.HA_DIALOG_MORE_INFO_HISTORY_AND_LOGBOOK]: gs.ON_HISTORY_AND_LOGBOOK_DIALOG_OPEN,
			[Z.HA_DIALOG_MORE_INFO_SETTINGS]: gs.ON_SETTINGS_DIALOG_OPEN
		};
		this._dispatchEvent(n[e], this._haDialogElements);
	}
	_updateRootElements() {
		this._homeAssistantRootTree = bs(this._config, _s), this._haRootElements = Ss(ms, this._homeAssistantRootTree), this._haRootElements[ms.HOME_ASSISTANT].selector.$.element.then((e) => {
			this._dialogsObserver.disconnect(), this._dialogsObserver.observe(e, { childList: !0 });
		}), this._haRootElements[ms.PARTIAL_PANEL_RESOLVER].element.then((e) => {
			this._panelResolverObserver.disconnect(), e && this._panelResolverObserver.observe(e, {
				subtree: !0,
				childList: !0
			});
		}), this._dispatchEvent(gs.ON_LISTEN, this._haRootElements), this._dispatchEvent(gs.ON_PANEL_LOAD, this._haRootElements);
	}
	_updateLovelaceElements() {
		this._homeAssistantResolverTree = bs(this._config, vs, this._haRootElements[ms.HA_DRAWER].element), this._haResolverElements = Ss(hs, this._homeAssistantResolverTree), this._haResolverElements[hs.HA_PANEL_LOVELACE].element.then((e) => {
			this._lovelaceObserver.disconnect(), e && (this._lovelaceObserver.observe(e.shadowRoot, { childList: !0 }), this._dispatchEvent(gs.ON_LOVELACE_PANEL_LOAD, Object.assign(Object.assign({}, this._haRootElements), this._haResolverElements)));
		});
	}
	_watchDialogs(e) {
		e.forEach(({ addedNodes: e }) => {
			e.forEach((e) => {
				e instanceof Element && e.localName === Q.HA_MORE_INFO_DIALOG && (this._dialogsChildrenObserver.disconnect(), this._dialogsChildrenObserver.observe(e.shadowRoot, { childList: !0 }), this._updateDialogElements());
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
				this._dispatchEvent(gs.ON_PANEL_LOAD, this._haRootElements), e instanceof Element && e.localName === Q.HA_PANEL_LOVELACE && this._updateLovelaceElements();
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
}(), Ts = {};
ws.addEventListener("onLovelacePanelLoad", ({ detail: e }) => {
	e.HUI_ROOT.element.then((e) => {
		let t = e?.lovelace;
		t?.config && (Ts = t.config["expander-card"] || {});
	}).catch(() => {
		Ts = {};
	}).finally(() => {
		document.body.dispatchEvent(new CustomEvent("expander-card-raw-config-updated", {
			detail: { rawConfig: Ts },
			bubbles: !0,
			composed: !0
		}));
	});
}), ws.listen();
var Es = () => Ts, Ds = (e) => e ? typeof e == "string" ? e : Object.entries(e).map(([e, t]) => Array.isArray(t) ? `${e} {\n${t.map((e) => {
	if (typeof e == "string") return `  ${e};`;
	let [t, n] = Object.entries(e)[0];
	return `  ${t}: ${n};`;
}).join("\n")}\n}` : null).filter((e) => e !== null).join("\n") : null, Os = {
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
	haptic: "light"
}, ks = /* @__PURE__ */ Xi("<ha-ripple></ha-ripple>", 2), As = /* @__PURE__ */ Xi("<button aria-label=\"Toggle button\"><ha-icon></ha-icon> <!></button>", 2), js = /* @__PURE__ */ Xi("<div id=\"id1\"><div id=\"id2\"><!></div> <!> <!></div>"), Ms = /* @__PURE__ */ Xi("<button><div> </div> <ha-icon></ha-icon> <ha-ripple></ha-ripple></button>", 2), Ns = /* @__PURE__ */ Xi("<div><div></div></div>"), Ps = /* @__PURE__ */ Xi("<ha-card><!> <!> <!></ha-card>", 2), Fs = {
	hash: "svelte-1jqiztq",
	code: ".expander-card.svelte-1jqiztq {display:var(--expander-card-display,block);gap:var(--gap);padding:var(--padding);background:var(--card-background,#fff);-webkit-tap-highlight-color:transparent;}.expander-card.animation.svelte-1jqiztq {transition:gap 0.35s ease, background-color var(--background-animation-duration, 0) ease;}.children-wrapper.svelte-1jqiztq {display:flex;flex-direction:column;}.children-wrapper.animation.opening.svelte-1jqiztq,\n    .children-wrapper.animation.closing.svelte-1jqiztq {overflow:hidden;}.children-container.animation.svelte-1jqiztq {transition:padding 0.35s ease, gap 0.35s ease;}.children-container.svelte-1jqiztq {padding:var(--child-padding);display:var(--expander-card-display,block);gap:var(--gap);}.clear.svelte-1jqiztq {background:none !important;background-color:transparent !important;border-style:none !important;box-shadow:none !important;}.title-card-header.svelte-1jqiztq {display:flex;align-items:center;justify-content:space-between;flex-direction:row;position:relative;}.title-card-header.clickable.svelte-1jqiztq {cursor:pointer;border-style:none;border-radius:var(--ha-card-border-radius, var(--ha-border-radius-lg));}.title-card-header-overlay.svelte-1jqiztq {display:block;}.title-card-container.svelte-1jqiztq {width:100%;padding:var(--title-padding);}.header.svelte-1jqiztq {display:flex;flex-direction:row;align-items:center;padding:0.85em 0.85em;background:var(--button-background);border-style:none;border-radius:var(--ha-card-border-radius, var(--ha-border-radius-lg));width:var(--header-width,auto);color:var(--header-color,#fff);cursor:pointer;position:relative;font-family:var(--ha-font-family-body);font-size:var(--ha-font-size-m);}.header-overlay.svelte-1jqiztq {position:absolute;top:0;right:0;margin:var(--overlay-margin);height:var(--expander-card-overlay-height, auto);z-index:1;}.title-card-header-overlay.clickable.svelte-1jqiztq  > .header-overlay:where(.svelte-1jqiztq) {width:calc(100% - var(--overlay-margin) * 2);justify-content:flex-end;}.title-card-header-overlay.clickable.svelte-1jqiztq > .title-card-container:where(.svelte-1jqiztq) {width:calc(100% - var(--overlay-margin) * 2);}.title.svelte-1jqiztq {width:100%;text-align:left;}.ico.animation.svelte-1jqiztq {transition-property:transform;transition-duration:0.35s;}.ico.svelte-1jqiztq {color:var(--arrow-color,var(--primary-text-color,#fff));}.flipped.svelte-1jqiztq {transform:rotate(var(--icon-rotate-degree,180deg));}"
};
function Is(e, t) {
	Ve(t, !0), Ma(e, Fs);
	let n = Ja(t, "hass", 7), r = Ja(t, "preview", 7), i = Ja(t, "config", 7, Os), a = /* @__PURE__ */ M(!1), o = /* @__PURE__ */ M(null), s = /* @__PURE__ */ M(wr(!!Y(() => r()))), c = /* @__PURE__ */ M(wr(!!Y(() => r()))), l = /* @__PURE__ */ M(wr(Y(() => r() || (ae(i()["show-button-users"]) ?? !0)))), u = /* @__PURE__ */ M("idle"), d = /* @__PURE__ */ M(null), f = /* @__PURE__ */ M(0), p = /* @__PURE__ */ M(0), m = /* @__PURE__ */ M(null), h = /* @__PURE__ */ M(null), g = /* @__PURE__ */ M(null), _ = /* @__PURE__ */ M(null), v = {}, y = {}, b = {}, x = /* @__PURE__ */ M(wr({})), S = /* @__PURE__ */ M(wr(Es())), C = /* @__PURE__ */ dt(() => {
		let e = J(x).style, t = i().style, n = null;
		return e === void 0 ? t && (n = Ds(t)) : n = typeof e == "string" ? e : typeof e == "object" && e ? Ds(e) : String(e), n ? `<style>${n}</style>` : null;
	}), ee = /* @__PURE__ */ dt(() => J(x).icon === void 0 ? i().icon : String(J(x).icon)), w = /* @__PURE__ */ dt(() => J(x).title === void 0 ? i().title : String(J(x).title)), T = /* @__PURE__ */ dt(() => J(x)["arrow-color"] === void 0 ? i()["arrow-color"] : String(J(x)["arrow-color"])), te = Y(() => i()["storage-id"]), ne = "expander-open-" + te;
	un(() => {
		if (J(x).expanded === void 0 || Y(() => r() && J(S)["preview-expanded"] !== !1)) return;
		let e = !!J(x).expanded;
		queueMicrotask(() => {
			e !== J(s) && O(e);
		});
	}), un(() => {
		if (r() !== J(c) && r() !== void 0) {
			if (N(c, r(), !0), J(c) && J(S)["preview-expanded"] !== !1) oe(!0), N(l, !0);
			else if (N(l, ae(i()["show-button-users"]) ?? !0, !0), re("expanded")) {
				let e = Y(() => J(x).expanded);
				e !== void 0 && O(!!e);
			} else E();
		}
	});
	function re(e) {
		let t = i().templates && Array.isArray(i().templates) ? i().templates.find((t) => t.template === e) : void 0;
		if (t && Mo(t.value_template)) return t;
	}
	function ie(e) {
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
	function ae(e) {
		if (e !== void 0) return n()?.user?.name !== void 0 && e.includes(n()?.user?.name);
	}
	function E() {
		if (!re("expanded")) {
			if (ae(i()["start-expanded-users"])) k(!0);
			else if (te === void 0) D();
			else try {
				let e = localStorage.getItem(ne);
				if (e === null) {
					D();
					return;
				}
				k(e ? e === "true" : J(s));
			} catch (e) {
				console.error(e), k(!1);
			}
		}
	}
	function D() {
		i().expanded === void 0 ? k(!1) : k(i().expanded);
	}
	function O(e) {
		J(d) && (clearTimeout(J(d)), N(d, null));
		let t = e === void 0 ? !J(s) : e;
		i().animation ? (ie(t), N(u, t ? "opening" : "closing", !0), t ? (oe(!0), N(d, setTimeout(() => {
			N(u, "idle"), N(d, null);
		}, 350), !0)) : N(d, setTimeout(() => {
			oe(!1), N(u, "idle"), N(d, null);
		}, 350), !0)) : k(t);
	}
	function k(e) {
		oe(e), ie(e);
	}
	function oe(e) {
		if (N(s, e, !0), !r() && te !== void 0) try {
			localStorage.setItem(ne, J(s) ? "true" : "false");
		} catch (e) {
			console.error(e);
		}
		J(s) && J(f) === 0 && N(f, .35);
	}
	function ce(e) {
		let t = e.detail?.rawConfig;
		t && JSON.stringify(t) !== JSON.stringify(J(S)) && N(S, t, !0);
	}
	function le(e) {
		let t = e.detail?.["expander-card"]?.data;
		if (t?.["expander-card-id"] && t["expander-card-id"] === i()["expander-card-id"]) {
			if (t.action === "open" && !J(s)) {
				O(!0);
				return;
			}
			if (t.action === "close" && J(s)) {
				O(!1);
				return;
			}
			t.action === "toggle" && O();
		}
	}
	function ue(e) {
		e.stopPropagation();
	}
	function de() {
		t.$$host.removeEventListener("card-updated", ue), document.body.removeEventListener("ll-custom", le), document.body.removeEventListener("expander-card-raw-config-updated", ce), Object.entries(b).forEach(([e, t]) => {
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
	let fe = (e) => {
		i().haptic && i().haptic !== "none" && co(e, i().haptic);
	}, pe, me = !1, he = 0, ge = 0, _e = (e) => {
		J(_) && (J(_).disabled = !0), pe = e.target, he = e.touches[0].clientX, ge = e.touches[0].clientY, me = !1;
	}, ve = (e) => {
		let t = e.touches[0].clientX, n = e.touches[0].clientY;
		me = Math.abs(t - he) > 10 || Math.abs(n - ge) > 10;
	}, ye = () => {
		J(_) && (J(_).disabled = !1), pe = void 0, me = !1;
	}, be = () => {
		J(_) && (J(_).disabled = !1);
	}, xe = (e) => {
		!me && pe === e.target && i()["title-card-clickable"] && (fe(pe), O(), N(a, !0), N(o, window.setTimeout(() => {
			N(a, !1), N(o, null);
		}, 100), !0), J(_) && (J(_).startPressAnimation && J(_).startPressAnimation(), J(_).endPressAnimation && J(_).endPressAnimation(), J(_)._startPress && J(_)._startPress(), J(_)._endPress && J(_)._endPress())), pe = void 0, me = !1;
	}, Se = (e) => {
		for (let t of Object.values(i().variables ?? {})) Mo(t.value_template) ? y[t.variable] = No(e, (n) => {
			Po(e, t.variable, n);
		}, t.value_template, { config: i() }) : Po(e, t.variable, t.value_template);
	}, Ce = (e) => {
		v["expander-card"] = Io(e, "expander-card");
	}, we = () => {
		if (!i().templates) return;
		let e = Object.values(i().variables || {}).reduce((e, t) => (e[t.variable] = void 0, e), {}), t = jo({
			config: i(),
			expanderCard: {}
		}, e);
		Se(t), Ce(t), Object.values(i().templates || {}).forEach((e) => {
			Mo(e.value_template) ? b[e.template] = No(t, (t) => {
				J(x)[e.template] = t;
			}, e.value_template, { config: i() }) : J(x)[e.template] = e.value_template;
		});
	};
	function Te() {
		if (re("expanded")) return;
		let e = i()["min-width-expanded"], t = i()["max-width-expanded"], n = document.body.offsetWidth;
		e && t ? i().expanded = n >= e && n <= t : e ? i().expanded = n >= e : t && (i().expanded = n <= t);
	}
	function Ee() {
		if (r() && J(S)["preview-expanded"] !== !1) oe(!0);
		else if (re("expanded")) {
			let e = Y(() => J(x).expanded);
			k(e !== void 0 && !!e);
		} else E();
	}
	function De() {
		if (i()["title-card-clickable"] && !i()["title-card-button-overlay"] && J(h)) return J(h);
		if (J(g)) return J(g);
	}
	da(() => {
		we(), ie(!1), Te(), Ee(), t.$$host.addEventListener("card-updated", ue), document.body.addEventListener("ll-custom", le), document.body.addEventListener("expander-card-raw-config-updated", ce);
		let e = De();
		return e && (e.addEventListener("touchstart", _e, {
			passive: !0,
			capture: !0
		}), e.addEventListener("touchmove", ve, {
			passive: !0,
			capture: !0
		}), e.addEventListener("touchcancel", ye, {
			passive: !0,
			capture: !0
		}), e.addEventListener("touchend", be, {
			passive: !0,
			capture: !0
		}), e.addEventListener("touchend", xe, {
			passive: !1,
			capture: !1
		})), i()["title-card-clickable"] && i()["title-card-button-overlay"] && J(h) && new ResizeObserver(() => {
			if (J(g) && J(h) && J(m)) {
				let e = J(h).getBoundingClientRect();
				N(p, e.height - parseFloat(getComputedStyle(J(g)).marginTop) - parseFloat(getComputedStyle(J(g)).marginBottom) + parseFloat(getComputedStyle(J(m)).paddingTop) + parseFloat(getComputedStyle(J(m)).paddingBottom));
			}
		}).observe(J(h)), de;
	});
	let Oe = (e) => {
		if (!J(a)) fe(e.currentTarget), O();
		else return e.preventDefault(), e.stopImmediatePropagation(), N(a, !1), J(o) && (clearTimeout(J(o)), N(o, null)), !1;
	};
	var ke = {
		get hass() {
			return n();
		},
		set hass(e) {
			n(e), z();
		},
		get preview() {
			return r();
		},
		set preview(e) {
			r(e), z();
		},
		get config() {
			return i();
		},
		set config(e = Os) {
			i(e), z();
		}
	}, Ae = Ps(), je = Pr(Ae), Me = (e) => {
		var t = js(), a = Pr(t);
		so(Pr(a), {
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
		}), se(a);
		var o = Lr(a, 2), c = (e) => {
			var t = As(), n = Pr(t);
			_n(() => Ba(n, "icon", J(ee)));
			var r = Lr(n, 2), a = (e) => {
				var t = ks();
				Ga(t, (e) => N(_, e), () => J(_)), Qi(e, t);
			};
			fa(r, (e) => {
				(!i()["title-card-clickable"] || i()["title-card-button-overlay"]) && e(a);
			}), se(t), Ga(t, (e) => N(g, e), () => J(g)), _n(() => {
				Fa(t, `--overlay-margin:${i()["overlay-margin"] ?? ""}; --button-background:${i()["button-background"] ?? ""}; --header-color:${i()["header-color"] ?? ""};`), Na(t, 1, `header ${i()["title-card-button-overlay"] ? " header-overlay" : ""}${J(s) ? " open" : " close"}${i().animation ? " animation " + J(u) : ""}`, "svelte-1jqiztq"), Fa(n, `--arrow-color:${J(T) ?? ""}`), Na(n, 1, `ico${J(s) && J(u) !== "closing" ? " flipped open" : " close"}${i().animation ? " animation " + J(u) : ""}`, "svelte-1jqiztq");
			}), zi("click", t, function(...e) {
				(!i()["title-card-clickable"] || i()["title-card-button-overlay"] ? Oe : null)?.apply(this, e);
			}), Qi(e, t);
		};
		fa(o, (e) => {
			J(l) && e(c);
		});
		var d = Lr(o, 2), f = (e) => {
			var t = ks();
			Ga(t, (e) => N(_, e), () => J(_)), Qi(e, t);
		};
		fa(d, (e) => {
			i()["title-card-clickable"] && !i()["title-card-button-overlay"] && e(f);
		}), se(t), Ga(t, (e) => N(h, e), () => J(h)), _n(() => {
			Na(t, 1, `title-card-header${i()["title-card-button-overlay"] ? "-overlay" : ""}${J(s) ? " open" : " close"}${i().animation ? " animation " + J(u) : ""}${i()["title-card-clickable"] ? " clickable" : ""}`, "svelte-1jqiztq"), za(t, "role", i()["title-card-clickable"] && !i()["title-card-button-overlay"] ? "button" : void 0), Na(a, 1, `title-card-container${J(s) ? " open" : " close"}${i().animation ? " animation " + J(u) : ""}`, "svelte-1jqiztq"), Fa(a, `--title-padding:${(i()["title-card-padding"] ? i()["title-card-padding"] : "0px") ?? ""};`);
		}), zi("click", t, function(...e) {
			(i()["title-card-clickable"] && !i()["title-card-button-overlay"] ? Oe : null)?.apply(this, e);
		}), Qi(e, t);
	}, Ne = (e) => {
		var t = Zi(), n = Fr(t), r = (e) => {
			var t = Ms(), n = Pr(t), r = Ir(n, !0), a = Lr(n, 2);
			_n(() => Ba(a, "icon", J(ee))), Ga(Lr(a, 2), (e) => N(_, e), () => J(_)), se(t), Ga(t, (e) => N(g, e), () => J(g)), _n(() => {
				Na(t, 1, `header${J(s) ? " open" : " close"}${i().animation ? " animation " + J(u) : ""}`, "svelte-1jqiztq"), Fa(t, `--header-width:100%; --button-background:${i()["button-background"] ?? ""};--header-color:${i()["header-color"] ?? ""};`), Na(n, 1, `primary title${J(s) ? " open" : " close"}`, "svelte-1jqiztq"), ra(r, J(w)), Fa(a, `--arrow-color:${J(T) ?? ""}`), Na(a, 1, `ico${J(s) && J(u) !== "closing" ? " flipped open" : " close"}${i().animation ? " animation " + J(u) : ""}`, "svelte-1jqiztq");
			}), zi("click", t, Oe), Qi(e, t);
		};
		fa(n, (e) => {
			J(l) && e(r);
		}), Qi(e, t);
	};
	fa(je, (e) => {
		i()["title-card"] ? e(Me) : e(Ne, -1);
	});
	var Pe = Lr(je, 2), Fe = (e) => {
		var t = Ns(), a = Pr(t);
		Ta(a, 20, () => i().cards, (e) => e, (e, t) => {
			{
				let a = /* @__PURE__ */ dt(() => J(s) && r());
				so(e, {
					get hass() {
						return n();
					},
					get preview() {
						return J(a);
					},
					get config() {
						return t;
					},
					get marginTop() {
						return i()["child-margin-top"];
					},
					get open() {
						return J(s);
					},
					get animation() {
						return i().animation;
					},
					get animationState() {
						return J(u);
					},
					get clearCardCss() {
						return i()["clear-children"];
					}
				});
			}
		}), se(a), se(t), _n(() => {
			Na(t, 1, `children-wrapper ${i().animation ? "animation " + J(u) : ""}${J(s) ? " open" : " close"}`, "svelte-1jqiztq"), Fa(a, `--expander-card-display:${i()["expander-card-display"] ?? ""};
                --gap:${(J(s) && J(u) !== "closing" ? i()["expanded-gap"] : i().gap) ?? ""};
                --child-padding:${(J(s) && J(u) !== "closing" ? i()["child-padding"] : "0px") ?? ""};`), Na(a, 1, `children-container${J(s) ? " open" : " close"}${i().animation ? " animation " + J(u) : ""}`, "svelte-1jqiztq");
		}), Qi(e, t);
	};
	fa(Pe, (e) => {
		i().cards && e(Fe);
	});
	var Ie = Lr(Pe, 2), Le = (e) => {
		var t = Zi();
		ja(Fr(t), () => J(C)), Qi(e, t);
	};
	return fa(Ie, (e) => {
		J(C) && e(Le);
	}), se(Ae), Ga(Ae, (e) => N(m, e), () => J(m)), _n(() => {
		Na(Ae, 1, `expander-card${i().clear ? " clear" : ""}${J(s) ? " open" : " close"} ${J(u)}${i().animation ? " animation " + J(u) : ""}`, "svelte-1jqiztq"), Fa(Ae, `--expander-card-display:${i()["expander-card-display"] ?? ""};
     --gap:${(J(s) && J(u) !== "closing" ? i()["expanded-gap"] : i().gap) ?? ""}; --padding:${i().padding ?? ""};
     --expander-state:${J(s) ?? ""};
     --icon-rotate-degree:${i()["icon-rotate-degree"] ?? ""};
     --card-background:${(J(s) && J(u) !== "closing" && i()["expander-card-background-expanded"] ? i()["expander-card-background-expanded"] : i()["expander-card-background"]) ?? ""};
     --background-animation-duration:${J(f) ?? ""}s;
     --expander-card-overlay-height:${J(p) ? `${J(p)}px` : "auto"};
    `);
	}), Qi(e, Ae), He(ke);
}
Bi(["click"]), customElements.define("expander-card", eo(Is, {
	hass: {},
	preview: {},
	config: {}
}, [], [], { mode: "open" }, (e) => class extends e {
	config;
	static async getConfigElement() {
		return await Mi(), document.createElement("expander-card-editor");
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
			...Os,
			...e
		};
	}
}));
// package.json
var Ls = "7.3.8", Rs = globalThis, zs = Rs.ShadowRoot && (Rs.ShadyCSS === void 0 || Rs.ShadyCSS.nativeShadow) && "adoptedStyleSheets" in Document.prototype && "replace" in CSSStyleSheet.prototype, Bs = Symbol(), Vs = /* @__PURE__ */ new WeakMap(), Hs = class {
	constructor(e, t, n) {
		if (this._$cssResult$ = !0, n !== Bs) throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");
		this.cssText = e, this.t = t;
	}
	get styleSheet() {
		let e = this.o, t = this.t;
		if (zs && e === void 0) {
			let n = t !== void 0 && t.length === 1;
			n && (e = Vs.get(t)), e === void 0 && ((this.o = e = new CSSStyleSheet()).replaceSync(this.cssText), n && Vs.set(t, e));
		}
		return e;
	}
	toString() {
		return this.cssText;
	}
}, Us = (e) => new Hs(typeof e == "string" ? e : e + "", void 0, Bs), Ws = (e, ...t) => new Hs(e.length === 1 ? e[0] : t.reduce((t, n, r) => t + ((e) => {
	if (!0 === e._$cssResult$) return e.cssText;
	if (typeof e == "number") return e;
	throw Error("Value passed to 'css' function must be a 'css' function result: " + e + ". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.");
})(n) + e[r + 1], e[0]), e, Bs), Gs = (e, t) => {
	if (zs) e.adoptedStyleSheets = t.map((e) => e instanceof CSSStyleSheet ? e : e.styleSheet);
	else for (let n of t) {
		let t = document.createElement("style"), r = Rs.litNonce;
		r !== void 0 && t.setAttribute("nonce", r), t.textContent = n.cssText, e.appendChild(t);
	}
}, Ks = zs ? (e) => e : (e) => e instanceof CSSStyleSheet ? ((e) => {
	let t = "";
	for (let n of e.cssRules) t += n.cssText;
	return Us(t);
})(e) : e, { is: qs, defineProperty: Js, getOwnPropertyDescriptor: Ys, getOwnPropertyNames: Xs, getOwnPropertySymbols: Zs, getPrototypeOf: Qs } = Object, $s = globalThis, ec = $s.trustedTypes, tc = ec ? ec.emptyScript : "", nc = $s.reactiveElementPolyfillSupport, rc = (e, t) => e, ic = {
	toAttribute(e, t) {
		switch (t) {
			case Boolean:
				e = e ? tc : null;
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
}, ac = (e, t) => !qs(e, t), oc = {
	attribute: !0,
	type: String,
	converter: ic,
	reflect: !1,
	useDefault: !1,
	hasChanged: ac
};
Symbol.metadata ??= Symbol("metadata"), $s.litPropertyMetadata ??= /* @__PURE__ */ new WeakMap();
var sc = class extends HTMLElement {
	static addInitializer(e) {
		this._$Ei(), (this.l ??= []).push(e);
	}
	static get observedAttributes() {
		return this.finalize(), this._$Eh && [...this._$Eh.keys()];
	}
	static createProperty(e, t = oc) {
		if (t.state && (t.attribute = !1), this._$Ei(), this.prototype.hasOwnProperty(e) && ((t = Object.create(t)).wrapped = !0), this.elementProperties.set(e, t), !t.noAccessor) {
			let n = Symbol(), r = this.getPropertyDescriptor(e, n, t);
			r !== void 0 && Js(this.prototype, e, r);
		}
	}
	static getPropertyDescriptor(e, t, n) {
		let { get: r, set: i } = Ys(this.prototype, e) ?? {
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
		return this.elementProperties.get(e) ?? oc;
	}
	static _$Ei() {
		if (this.hasOwnProperty(rc("elementProperties"))) return;
		let e = Qs(this);
		e.finalize(), e.l !== void 0 && (this.l = [...e.l]), this.elementProperties = new Map(e.elementProperties);
	}
	static finalize() {
		if (this.hasOwnProperty(rc("finalized"))) return;
		if (this.finalized = !0, this._$Ei(), this.hasOwnProperty(rc("properties"))) {
			let e = this.properties, t = [...Xs(e), ...Zs(e)];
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
			for (let e of n) t.unshift(Ks(e));
		} else e !== void 0 && t.push(Ks(e));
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
		return Gs(e, this.constructor.elementStyles), e;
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
			let i = (n.converter?.toAttribute === void 0 ? ic : n.converter).toAttribute(t, n.type);
			this._$Em = e, i == null ? this.removeAttribute(r) : this.setAttribute(r, i), this._$Em = null;
		}
	}
	_$AK(e, t) {
		let n = this.constructor, r = n._$Eh.get(e);
		if (r !== void 0 && this._$Em !== r) {
			let e = n.getPropertyOptions(r), i = typeof e.converter == "function" ? { fromAttribute: e.converter } : e.converter?.fromAttribute === void 0 ? ic : e.converter;
			this._$Em = r;
			let a = i.fromAttribute(t, e.type);
			this[r] = a ?? this._$Ej?.get(r) ?? a, this._$Em = null;
		}
	}
	requestUpdate(e, t, n, r = !1, i) {
		if (e !== void 0) {
			let a = this.constructor;
			if (!1 === r && (i = this[e]), n ??= a.getPropertyOptions(e), !((n.hasChanged ?? ac)(i, t) || n.useDefault && n.reflect && i === this._$Ej?.get(e) && !this.hasAttribute(a._$Eu(e, n)))) return;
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
sc.elementStyles = [], sc.shadowRootOptions = { mode: "open" }, sc[rc("elementProperties")] = /* @__PURE__ */ new Map(), sc[rc("finalized")] = /* @__PURE__ */ new Map(), nc?.({ ReactiveElement: sc }), ($s.reactiveElementVersions ??= []).push("2.1.2");
// node_modules/.pnpm/lit-html@3.3.3/node_modules/lit-html/lit-html.js
var cc = globalThis, lc = (e) => e, uc = cc.trustedTypes, dc = uc ? uc.createPolicy("lit-html", { createHTML: (e) => e }) : void 0, fc = "$lit$", pc = `lit$${Math.random().toFixed(9).slice(2)}$`, mc = "?" + pc, hc = `<${mc}>`, gc = document, _c = () => gc.createComment(""), vc = (e) => e === null || typeof e != "object" && typeof e != "function", yc = Array.isArray, bc = (e) => yc(e) || typeof e?.[Symbol.iterator] == "function", xc = "[ 	\n\f\r]", Sc = /<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g, Cc = /-->/g, wc = />/g, Tc = RegExp(`>|${xc}(?:([^\\s"'>=/]+)(${xc}*=${xc}*(?:[^ \t\n\f\r"'\`<>=]|("|')|))|$)`, "g"), Ec = /'/g, Dc = /"/g, Oc = /^(?:script|style|textarea|title)$/i, kc = ((e) => (t, ...n) => ({
	_$litType$: e,
	strings: t,
	values: n
}))(1), Ac = Symbol.for("lit-noChange"), $ = Symbol.for("lit-nothing"), jc = /* @__PURE__ */ new WeakMap(), Mc = gc.createTreeWalker(gc, 129);
function Nc(e, t) {
	if (!yc(e) || !e.hasOwnProperty("raw")) throw Error("invalid template strings array");
	return dc === void 0 ? t : dc.createHTML(t);
}
var Pc = (e, t) => {
	let n = e.length - 1, r = [], i, a = t === 2 ? "<svg>" : t === 3 ? "<math>" : "", o = Sc;
	for (let t = 0; t < n; t++) {
		let n = e[t], s, c, l = -1, u = 0;
		for (; u < n.length && (o.lastIndex = u, c = o.exec(n), c !== null);) u = o.lastIndex, o === Sc ? c[1] === "!--" ? o = Cc : c[1] === void 0 ? c[2] === void 0 ? c[3] !== void 0 && (o = Tc) : (Oc.test(c[2]) && (i = RegExp("</" + c[2], "g")), o = Tc) : o = wc : o === Tc ? c[0] === ">" ? (o = i ?? Sc, l = -1) : c[1] === void 0 ? l = -2 : (l = o.lastIndex - c[2].length, s = c[1], o = c[3] === void 0 ? Tc : c[3] === "\"" ? Dc : Ec) : o === Dc || o === Ec ? o = Tc : o === Cc || o === wc ? o = Sc : (o = Tc, i = void 0);
		let d = o === Tc && e[t + 1].startsWith("/>") ? " " : "";
		a += o === Sc ? n + hc : l >= 0 ? (r.push(s), n.slice(0, l) + fc + n.slice(l) + pc + d) : n + pc + (l === -2 ? t : d);
	}
	return [Nc(e, a + (e[n] || "<?>") + (t === 2 ? "</svg>" : t === 3 ? "</math>" : "")), r];
}, Fc = class e {
	constructor({ strings: t, _$litType$: n }, r) {
		let i;
		this.parts = [];
		let a = 0, o = 0, s = t.length - 1, c = this.parts, [l, u] = Pc(t, n);
		if (this.el = e.createElement(l, r), Mc.currentNode = this.el.content, n === 2 || n === 3) {
			let e = this.el.content.firstChild;
			e.replaceWith(...e.childNodes);
		}
		for (; (i = Mc.nextNode()) !== null && c.length < s;) {
			if (i.nodeType === 1) {
				if (i.hasAttributes()) for (let e of i.getAttributeNames()) if (e.endsWith(fc)) {
					let t = u[o++], n = i.getAttribute(e).split(pc), r = /([.?@])?(.*)/.exec(t);
					c.push({
						type: 1,
						index: a,
						name: r[2],
						strings: n,
						ctor: r[1] === "." ? Bc : r[1] === "?" ? Vc : r[1] === "@" ? Hc : zc
					}), i.removeAttribute(e);
				} else e.startsWith(pc) && (c.push({
					type: 6,
					index: a
				}), i.removeAttribute(e));
				if (Oc.test(i.tagName)) {
					let e = i.textContent.split(pc), t = e.length - 1;
					if (t > 0) {
						i.textContent = uc ? uc.emptyScript : "";
						for (let n = 0; n < t; n++) i.append(e[n], _c()), Mc.nextNode(), c.push({
							type: 2,
							index: ++a
						});
						i.append(e[t], _c());
					}
				}
			} else if (i.nodeType === 8) {
				if (i.data === mc) c.push({
					type: 2,
					index: a
				});
				else {
					let e = -1;
					for (; (e = i.data.indexOf(pc, e + 1)) !== -1;) c.push({
						type: 7,
						index: a
					}), e += pc.length - 1;
				}
			}
			a++;
		}
	}
	static createElement(e, t) {
		let n = gc.createElement("template");
		return n.innerHTML = e, n;
	}
};
function Ic(e, t, n = e, r) {
	if (t === Ac) return t;
	let i = r === void 0 ? n._$Cl : n._$Co?.[r], a = vc(t) ? void 0 : t._$litDirective$;
	return i?.constructor !== a && (i?._$AO?.(!1), a === void 0 ? i = void 0 : (i = new a(e), i._$AT(e, n, r)), r === void 0 ? n._$Cl = i : (n._$Co ??= [])[r] = i), i !== void 0 && (t = Ic(e, i._$AS(e, t.values), i, r)), t;
}
var Lc = class {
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
		let { el: { content: t }, parts: n } = this._$AD, r = (e?.creationScope ?? gc).importNode(t, !0);
		Mc.currentNode = r;
		let i = Mc.nextNode(), a = 0, o = 0, s = n[0];
		for (; s !== void 0;) {
			if (a === s.index) {
				let t;
				s.type === 2 ? t = new Rc(i, i.nextSibling, this, e) : s.type === 1 ? t = new s.ctor(i, s.name, s.strings, this, e) : s.type === 6 && (t = new Uc(i, this, e)), this._$AV.push(t), s = n[++o];
			}
			a !== s?.index && (i = Mc.nextNode(), a++);
		}
		return Mc.currentNode = gc, r;
	}
	p(e) {
		let t = 0;
		for (let n of this._$AV) n !== void 0 && (n.strings === void 0 ? n._$AI(e[t]) : (n._$AI(e, n, t), t += n.strings.length - 2)), t++;
	}
}, Rc = class e {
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
		e = Ic(this, e, t), vc(e) ? e === $ || e == null || e === "" ? (this._$AH !== $ && this._$AR(), this._$AH = $) : e !== this._$AH && e !== Ac && this._(e) : e._$litType$ === void 0 ? e.nodeType === void 0 ? bc(e) ? this.k(e) : this._(e) : this.T(e) : this.$(e);
	}
	O(e) {
		return this._$AA.parentNode.insertBefore(e, this._$AB);
	}
	T(e) {
		this._$AH !== e && (this._$AR(), this._$AH = this.O(e));
	}
	_(e) {
		this._$AH !== $ && vc(this._$AH) ? this._$AA.nextSibling.data = e : this.T(gc.createTextNode(e)), this._$AH = e;
	}
	$(e) {
		let { values: t, _$litType$: n } = e, r = typeof n == "number" ? this._$AC(e) : (n.el === void 0 && (n.el = Fc.createElement(Nc(n.h, n.h[0]), this.options)), n);
		if (this._$AH?._$AD === r) this._$AH.p(t);
		else {
			let e = new Lc(r, this), n = e.u(this.options);
			e.p(t), this.T(n), this._$AH = e;
		}
	}
	_$AC(e) {
		let t = jc.get(e.strings);
		return t === void 0 && jc.set(e.strings, t = new Fc(e)), t;
	}
	k(t) {
		yc(this._$AH) || (this._$AH = [], this._$AR());
		let n = this._$AH, r, i = 0;
		for (let a of t) i === n.length ? n.push(r = new e(this.O(_c()), this.O(_c()), this, this.options)) : r = n[i], r._$AI(a), i++;
		i < n.length && (this._$AR(r && r._$AB.nextSibling, i), n.length = i);
	}
	_$AR(e = this._$AA.nextSibling, t) {
		for (this._$AP?.(!1, !0, t); e !== this._$AB;) {
			let t = lc(e).nextSibling;
			lc(e).remove(), e = t;
		}
	}
	setConnected(e) {
		this._$AM === void 0 && (this._$Cv = e, this._$AP?.(e));
	}
}, zc = class {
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
		if (i === void 0) e = Ic(this, e, t, 0), a = !vc(e) || e !== this._$AH && e !== Ac, a && (this._$AH = e);
		else {
			let r = e, o, s;
			for (e = i[0], o = 0; o < i.length - 1; o++) s = Ic(this, r[n + o], t, o), s === Ac && (s = this._$AH[o]), a ||= !vc(s) || s !== this._$AH[o], s === $ ? e = $ : e !== $ && (e += (s ?? "") + i[o + 1]), this._$AH[o] = s;
		}
		a && !r && this.j(e);
	}
	j(e) {
		e === $ ? this.element.removeAttribute(this.name) : this.element.setAttribute(this.name, e ?? "");
	}
}, Bc = class extends zc {
	constructor() {
		super(...arguments), this.type = 3;
	}
	j(e) {
		this.element[this.name] = e === $ ? void 0 : e;
	}
}, Vc = class extends zc {
	constructor() {
		super(...arguments), this.type = 4;
	}
	j(e) {
		this.element.toggleAttribute(this.name, !!e && e !== $);
	}
}, Hc = class extends zc {
	constructor(e, t, n, r, i) {
		super(e, t, n, r, i), this.type = 5;
	}
	_$AI(e, t = this) {
		if ((e = Ic(this, e, t, 0) ?? $) === Ac) return;
		let n = this._$AH, r = e === $ && n !== $ || e.capture !== n.capture || e.once !== n.once || e.passive !== n.passive, i = e !== $ && (n === $ || r);
		r && this.element.removeEventListener(this.name, this, n), i && this.element.addEventListener(this.name, this, e), this._$AH = e;
	}
	handleEvent(e) {
		typeof this._$AH == "function" ? this._$AH.call(this.options?.host ?? this.element, e) : this._$AH.handleEvent(e);
	}
}, Uc = class {
	constructor(e, t, n) {
		this.element = e, this.type = 6, this._$AN = void 0, this._$AM = t, this.options = n;
	}
	get _$AU() {
		return this._$AM._$AU;
	}
	_$AI(e) {
		Ic(this, e);
	}
};
(0, cc.litHtmlPolyfillSupport)?.(Fc, Rc), (cc.litHtmlVersions ??= []).push("3.3.3");
var Wc = (e, t, n) => {
	let r = n?.renderBefore ?? t, i = r._$litPart$;
	if (i === void 0) {
		let e = n?.renderBefore ?? null;
		r._$litPart$ = i = new Rc(t.insertBefore(_c(), e), e, void 0, n ?? {});
	}
	return i._$AI(e), i;
}, Gc = globalThis, Kc = class extends sc {
	constructor() {
		super(...arguments), this.renderOptions = { host: this }, this._$Do = void 0;
	}
	createRenderRoot() {
		let e = super.createRenderRoot();
		return this.renderOptions.renderBefore ??= e.firstChild, e;
	}
	update(e) {
		let t = this.render();
		this.hasUpdated || (this.renderOptions.isConnected = this.isConnected), super.update(e), this._$Do = Wc(t, this.renderRoot, this.renderOptions);
	}
	connectedCallback() {
		super.connectedCallback(), this._$Do?.setConnected(!0);
	}
	disconnectedCallback() {
		super.disconnectedCallback(), this._$Do?.setConnected(!1);
	}
	render() {
		return Ac;
	}
};
Kc._$litElement$ = !0, Kc.finalized = !0, Gc.litElementHydrateSupport?.({ LitElement: Kc }), (0, Gc.litElementPolyfillSupport)?.({ LitElement: Kc }), (Gc.litElementVersions ??= []).push("4.2.2");
// node_modules/.pnpm/@lit+reactive-element@2.1.2/node_modules/@lit/reactive-element/decorators/custom-element.js
var qc = (e) => (t, n) => {
	n === void 0 ? customElements.define(e, t) : n.addInitializer(() => {
		customElements.define(e, t);
	});
}, Jc = {
	attribute: !0,
	type: String,
	converter: ic,
	reflect: !1,
	hasChanged: ac
}, Yc = (e = Jc, t, n) => {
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
function Xc(e) {
	return (t, n) => typeof n == "object" ? Yc(e, t, n) : ((e, t, n) => {
		let r = t.hasOwnProperty(n);
		return t.constructor.createProperty(n, e), r ? Object.getOwnPropertyDescriptor(t, n) : void 0;
	})(e, t, n);
}
// node_modules/.pnpm/@lit+reactive-element@2.1.2/node_modules/@lit/reactive-element/decorators/state.js
function Zc(e) {
	return Xc({
		...e,
		state: !0,
		attribute: !1
	});
}
// node_modules/.pnpm/@lit+reactive-element@2.1.2/node_modules/@lit/reactive-element/decorators/base.js
var Qc = (e, t, n) => (n.configurable = !0, n.enumerable = !0, Reflect.decorate && typeof t != "object" && Object.defineProperty(e, t, n), n);
// node_modules/.pnpm/@lit+reactive-element@2.1.2/node_modules/@lit/reactive-element/decorators/query.js
function $c(e, t) {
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
			return Qc(n, r, { get() {
				let n = e.call(this);
				return n === void 0 && (n = a(this), (n !== null || this.hasUpdated) && t.call(this, n)), n;
			} });
		}
		return Qc(n, r, { get() {
			return a(this);
		} });
	};
}
// node_modules/.pnpm/lit-html@3.3.3/node_modules/lit-html/directives/if-defined.js
var el = (e) => e ?? $, tl = Ws`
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
`, nl = Ws`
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
function rl(e, t, n, r) {
	var i = arguments.length, a = i < 3 ? t : r === null ? r = Object.getOwnPropertyDescriptor(t, n) : r, o;
	if (typeof Reflect == "object" && typeof Reflect.decorate == "function") a = Reflect.decorate(e, t, n, r);
	else for (var s = e.length - 1; s >= 0; s--) (o = e[s]) && (a = (i < 3 ? o(a) : i > 3 ? o(t, n, a) : o(t, n)) || a);
	return i > 3 && a && Object.defineProperty(t, n, a), a;
}
// src/title-card/titleCardEditForm.ts
var il = "custom:", al = (e) => e.startsWith(il), ol = (e) => window.customCards?.find((t) => t.type === e), sl = (e) => e.replace(il, ""), cl = class extends Kc {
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
			al(this._config.type) ? (e = ol(sl(this._config.type))?.name, e?.toLowerCase().endsWith(" card") && (e = e.substring(0, e.length - 5))) : e = this.hass.localize(`ui.panel.lovelace.editor.card.${this._config.type}.name`), t = `${t} - ${this.hass.localize("ui.panel.lovelace.editor.edit_card.typed_header", { type: e })}`;
		}
		return kc`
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
                        disabled=${el(e)}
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
		return kc`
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
		let e = this._error ? "blur" : "", t = this._error ? kc` <ha-spinner aria-label="Can't update card"></ha-spinner> ` : "";
		return kc`
        ${this._config.type ? kc`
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
            ` : kc`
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
			tl,
			nl,
			Ws`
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
rl([Xc({ attribute: !1 })], cl.prototype, "hass", void 0), rl([Xc({
	type: Boolean,
	reflect: !0
})], cl.prototype, "large", void 0), rl([Xc({ attribute: !1 })], cl.prototype, "lovelace", void 0), rl([Zc()], cl.prototype, "_params", void 0), rl([Zc()], cl.prototype, "_config", void 0), rl([Zc()], cl.prototype, "_cardGUIMode", void 0), rl([Zc()], cl.prototype, "_cardGUIModeAvailable", void 0), rl([Zc()], cl.prototype, "_error", void 0), rl([$c("hui-card-element-editor")], cl.prototype, "_cardEditorEl", void 0), cl = rl([qc("expander-card-title-card-edit-form")], cl), console.info(`%c  Expander-Card \n%c Version ${Ls}`, "color: orange; font-weight: bold; background: black", "color: white; font-weight: bold; background: dimgray"), window.customCards = window.customCards || [], window.customCards.push({
	type: "expander-card",
	name: "Expander Card",
	preview: !0,
	description: "Expander card"
}), customElements.get("expander-card-title-card-edit-form") || customElements.define("expander-card-title-card-edit-form", cl);
export { Is as default };

//# sourceMappingURL=expander-card.js.map