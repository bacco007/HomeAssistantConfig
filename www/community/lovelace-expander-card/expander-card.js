var e = 2048, t = 4096, n = 8192, r = 32768, i = 1 << 25, a = 65536, o = 1 << 17, s = 1 << 19, c = 1 << 28, l = 1 << 21, u = 1 << 22, d = 1 << 23, f = 1 << 26, p = Symbol("$state"), m = Symbol("component"), h = Symbol("legacy props"), g = Symbol("attributes"), _ = Symbol("class"), v = Symbol("style"), y = Symbol("text"), b = !!globalThis.document?.contentType && /* @__PURE__ */ globalThis.document.contentType.includes("xml"), x = {}, S = Symbol("uninitialized"), ee = "http://www.w3.org/2000/svg", C = "http://www.w3.org/1998/Math/MathML";
function w(e) {
	console.warn("https://svelte.dev/e/hydration_mismatch");
}
function te(e) {
	console.warn("https://svelte.dev/e/svelte_boundary_reset_noop");
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/hydration.js
var T = !1;
function E(e) {
	T = e;
}
var ne = !1;
function re(e) {
	ne = e;
}
var D;
function O(e) {
	if (e === null) throw w(), x;
	return D = e;
}
function ie() {
	return O(/* @__PURE__ */ gl(D));
}
function ae(e) {
	if (T) {
		if (/* @__PURE__ */ gl(D) !== null) throw w(), x;
		D = e;
	}
}
function oe(e = !0) {
	for (var t = 0, n = D;;) {
		if (uu(n) === 8) {
			var r = _u(n) ?? "";
			if (r === "]") {
				if (t === 0) return n;
				--t;
			} else (r === "[" || r === "[!" || r.startsWith("[?") || r[0] === "[" && !isNaN(Number(r.slice(1)))) && (t += 1);
		}
		var i = /* @__PURE__ */ gl(n);
		e && gu(n), n = i;
	}
}
function k(e) {
	if (!e || uu(e) !== 8) throw w(), x;
	return _u(e) ?? "";
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/shared/utils.js
var se = Array.isArray, ce = Array.prototype.indexOf, le = Array.prototype.includes, ue = Array.from, de = Object.keys, fe = Object.defineProperty, A = Object.getOwnPropertyDescriptor, pe = Object.getOwnPropertyDescriptors, me = Object.prototype, he = Array.prototype, ge = Object.getPrototypeOf, _e = Object.isExtensible, et = Object.prototype.hasOwnProperty, tt = () => {};
function nt() {
	var e, t;
	return {
		promise: new Promise((n, r) => {
			e = n, t = r;
		}),
		resolve: e,
		reject: t
	};
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/error-handling.js
function rt(e) {
	var t = H;
	if (t === null) return e;
	if (!(t.f & 32768) && !(t.f & 4)) throw e;
	it(e, t);
}
function it(e, t) {
	if (e === x) throw e;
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
function at(e) {
	throw Error("https://svelte.dev/e/effect_update_depth_exceeded");
}
function ot(e) {
	throw Error("https://svelte.dev/e/hydration_failed");
}
function st(e) {
	throw Error("https://svelte.dev/e/invalid_bundler_config");
}
function ct(e) {
	throw Error("https://svelte.dev/e/svelte_boundary_reset_onerror");
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/context.js
var j = null;
function lt(e) {
	j = e;
}
function ut(e, t = !1, n) {
	j = {
		p: j,
		i: !1,
		c: null,
		e: null,
		s: e,
		x: null,
		r: H,
		l: null
	};
}
function dt(e) {
	var t = j, n = t.e;
	if (n !== null) {
		t.e = null;
		for (var r of n) ca(r);
	}
	return e !== void 0 && (t.x = e), t.i = !0, j = t.p, ft(e);
}
function ft(e = {}) {
	return fe(e, m, { value: !0 }), e;
}
function pt() {
	return !0;
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/task.js
var mt = [];
function ht() {
	var e = mt;
	mt = [], function(e) {
		for (var t = 0; t < e.length; t++) e[t]();
	}(e);
}
function gt(e) {
	if (mt.length === 0 && !pr) {
		var t = mt;
		queueMicrotask(() => {
			t === mt && ht();
		});
	}
	mt.push(e);
}
function _t() {
	for (; mt.length > 0;) ht();
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/reactivity/equality.js
function en(e) {
	return e === this.v;
}
function tn(e) {
	return !function(e, t) {
		return e == e ? e !== t || typeof e == "object" && !!e || typeof e == "function" : t == t;
	}(e, this.v);
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/custom-renderer/state.js
var nn = null;
function rn(e) {
	for (; e.merged !== null;) e = e.merged;
	return e;
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/reactivity/status.js
var an = ~(e | t);
function M(e, t) {
	e.f = e.f & an | t;
}
function on(e) {
	e.f & 512 || e.edges === null ? M(e, 0) : M(e, t);
}
/*#__NO_SIDE_EFFECTS__*/
function sn(t) {
	var n = 2 | e;
	return H !== null && (H.f |= s), {
		ctx: j,
		deps: null,
		dv: null,
		edges: null,
		effects: null,
		equals: en,
		f: n,
		fn: t,
		reactions: null,
		mv: 0,
		rv: 0,
		v: S,
		wv: 0,
		parent: H,
		ac: null
	};
}
/*#__NO_SIDE_EFFECTS__*/
function cn(e) {
	let t = /* @__PURE__ */ sn(e);
	return rs(t), t;
}
/*#__NO_SIDE_EFFECTS__*/
function ln(e) {
	let t = /* @__PURE__ */ sn(e);
	return t.equals = tn, t;
}
function un(e) {
	var t = e.effects;
	if (t !== null) {
		e.effects = null;
		for (var n = 0; n < t.length; n += 1) B(t[n]);
	}
}
function dn(e) {
	var t = H, n = e.parent;
	if (!fo && n !== null && e.v !== S && n.f & 24576) return console.warn("https://svelte.dev/e/derived_inert"), on(e), e.v;
	ts(n);
	try {
		return un(e), dc(e);
	} finally {
		ts(t);
	}
}
function fn(e) {
	var t = e;
	if (cc(t)) {
		var n = R?.records, r = n?.get(t), i = r === void 0 ? null : oc(t);
		if (r !== void 0 && rc(r.deps, r.dv, i)) {
			if (sc(i)) return;
			n.delete(t), _c(t, r);
		} else dn(t);
	}
}
function pn(e) {
	return e;
}
function mn(e) {
	if (e.effects !== null) for (let t of e.effects) t.teardown && t.fn !== null && al(t);
}
function hn(e, t) {
	return {
		f: 0,
		v: e,
		reactions: null,
		equals: en,
		rv: 0,
		wv: 0
	};
}
/*#__NO_SIDE_EFFECTS__*/
function N(e, t) {
	let n = hn(e, t);
	return rs(n), n;
}
/*#__NO_SIDE_EFFECTS__*/
function gn(e, t = !1, n = !0) {
	let r = hn(e);
	return t || (r.equals = tn), r;
}
function _n(e) {
	if (V !== null) {
		var t = ea && V === ea ? o : V.f;
		(t & 131072 || !_o && t & 4194322) && pt() && (ns === null || !ns.has(e)) && function(e) {
			throw Error("https://svelte.dev/e/state_unsafe_mutation");
		}();
	}
}
function P(e, t, n = !1) {
	return _n(e), er(e, t, n);
}
function er(e, t, n = !1) {
	return tr(e, n ? q(t) : t, hr);
}
function tr(e, t, n = null) {
	var r = e.equals(t) && !(e.f & 8388608), i = L?.get(e);
	if (!r || i !== void 0 && (i.e || !e.equals.call(i, t))) {
		var a = oi.ensure();
		(e.f & 67110914) == 2050 && dn(e), a.capture(e, t, r, !1, n), pt() && H !== null && !(H.f & 6240) && function(e) {
			go !== null && (as ??= []).push(e);
		}(e);
	} else fo && lr(e);
	return t;
}
function nr(e) {
	{
		let t = e, n = e.v + 1;
		_n(t), tr(t, n, hr);
	}
}
function rr(e) {
	er(e, e.v + 1);
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/reactivity/batch.js
var ir = null, ar = null, F = null, or = null, I = null;
function sr(e) {
	I = e;
}
function cr(e) {
	var t = I = {
		reverted_values: new Map(I?.reverted_values),
		derived_cache: null,
		parent: I
	};
	for (let [n, r] of e ?? []) t.reverted_values.set(n, r);
	return t;
}
function lr(e, t) {
	for (var n = I; n !== null; n = n.parent) {
		var r = n.reverted_values;
		if (t !== void 0) {
			var i = r.get(e);
			if (i === void 0 || i.v === ur(e)) continue;
			r.set(t, {
				v: t.v,
				wv: tc(),
				e: !1,
				assigned: !1
			});
		}
		r.delete(e), n.derived_cache?.clear();
	}
}
var L = null;
function ur(e) {
	return (L?.get(e) ?? e).v;
}
var dr = null, R = null, fr = null, pr = !1, mr = null, hr = null, gr = 0, _r = 0;
function ei() {
	return ++_r;
}
var ti = 1, ni = null, ri = 0, ii = [], ai = [], oi = class n {
	id = ti++;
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
		ar === null ? ir = ar = this : (ar.next = this, this.prev = ar), ar = this;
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
		for (var n = e.first; n !== null; n = n.next) {
			var r = n.f;
			!(r & 24576) && !this.#u(n) && (!(r & 131168) && n.fn !== null && this.schedule(n, t), this.revalidate_branch(n));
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
		if (F = or = this, this.#n !== null && this.#r.length > 0) {
			for (let t of this.#r) {
				var e = this.#n.get(t) ?? 0;
				e <= 1 ? this.#n.delete(t) : this.#n.set(t, e - 1);
			}
			this.#r.length = 0;
		}
		if (I?.derived_cache?.clear(), this.started = !0, ni = this.id, this.#a !== null) {
			for (let [e, t] of this.#a) this.#x(e, t);
			this.#a.clear();
		}
		this.activate();
		var r = mr = [], i = [], a = hr = [];
		for (ri + 1; this.#o.length > 0;) {
			gr++ > 1e3 && (this.#C(), ci());
			var o = ++ri, s = this.#d(o);
			ii.push(s), ai.push(o);
			try {
				for (let e = 0; e < s.length; e++) {
					var c = s[e];
					c.f & 16384 || this.#m(c, r, i, o);
				}
			} catch (e) {
				let t = this.#l();
				if (t) this.#y(i), this.#y(r), this.#y(this.#o), this.#y(a);
				else {
					for (let e of this.#o) M(e, 0);
					for (let e of a) M(e, 0);
				}
				this.#o = [];
				for (let e of s) ia(e, 0);
				throw t || this.discard(), e;
			} finally {
				ii.pop(), ai.pop();
			}
			if (this.#o.length > 0) {
				for (let e of i) this.#o.push(e);
				for (let e of r) this.#o.push(e);
				i.length = 0, r.length = 0;
			}
		}
		if (F = null, a.length > 0) {
			var l = n.ensure();
			for (let e of a) e.f & 6144 && l.schedule(e, t);
		}
		if (hr = mr = null, this.merge_requests !== null && this.merge_requests.size > 0) {
			let e = Array.from(this.merge_requests, rn).filter((e) => e !== this && e.linked && !e.is_fork).sort((e, t) => e.id - t.id);
			if (this.merge_requests.clear(), e.length > 0) {
				this.#y(i), this.#y(r);
				for (var u = this, d = e.length; d--;) {
					var f = e[d];
					f !== u && (f.#_(u), u = f);
				}
				return u;
			}
		}
		let p = this.#h();
		if (p) return this.#y(i), this.#y(r), p.#_(this), p;
		this.#S(!0), this.#b(this.#e);
		var m = li, h = ui;
		try {
			li = !0, mi(r, mi(i));
		} finally {
			li = m, ui = h;
		}
		this.#i?.resolve();
		var g = F;
		if (this.#n?.size || this.#o.length !== 0 && g === null || this.#C(), g !== null && I !== null) for (let [e, t] of I.reverted_values) g.previous.get(e)?.wv !== t.wv && I.reverted_values.delete(e);
		return g;
	}
	#m(e, t, n, r) {
		e.wv = r - 1;
		for (var i = e.first; i !== null;) {
			var a = i.f, o = !!(a & 96);
			if (!(o && i.wv < r || a & 139264 || this.#u(i)) && i.fn !== null) {
				o ? a & 64 && (i.wv = r - 1) : a & 4 ? t.push(i) : a & 1048576 ? n.push(i) : cc(i) && al(i);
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
	#y(n) {
		for (var r = 0; r < n.length; r += 1) {
			var i = n[r], a = i.f & (e | t);
			a !== 0 && (this.#v(i, i.dv === null ? t : a), M(i, 0));
		}
	}
	capture(t, n, r, i = !1, a = null) {
		var o = this.previous.get(t), s = hi(this, t);
		o === void 0 && ((o = s?.previous.get(t)) !== void 0 || t.v === S && t.f & 4194306 || (o = {
			v: t.v,
			wv: t.wv,
			e: (t.f & d) !== 0,
			assigned: (t.f & f) !== 0
		}), o !== void 0 && this.previous.set(t, o)), fo ? lr(t) : o !== void 0 && (I?.reverted_values.set(t, o), I?.derived_cache?.clear());
		var c = {
			v: n,
			wv: r ? t.wv : tc(),
			e: i,
			assigned: !!(t.f & 2),
			async: (t.f & u) !== 0
		};
		this.current.set(t, c), li && (ui ??= /* @__PURE__ */ new Set()).add(t), L?.set(t, c), r && _s(), dr?.delete(t), !this.is_fork && s !== null && s.previous.set(t, c), !this.is_fork && !r && s === null && gi(t, c), r || (_r++, this.mark(t, e, a));
	}
	deactivate() {
		F = or = R = null;
	}
	flush() {
		var e = cr(this.previous);
		try {
			this.#f();
		} finally {
			gr = 0, hr = mr = fr = null, I = e.parent, this.deactivate();
		}
	}
	discard() {
		this.#b(this.#t), this.#C(), this.#i?.resolve();
	}
	commit_writes() {}
	increment(e) {}
	decrement(e) {}
	oncommit(e) {
		(this.#e ??= /* @__PURE__ */ new Map()).set(e, fi?.size ? fi : null);
	}
	ondiscard(e) {
		(this.#t ??= /* @__PURE__ */ new Map()).set(e, fi?.size ? fi : null);
	}
	#b(e) {
		e !== null && e.size !== 0 && (K(() => {
			for (let [n, r] of e) if (r === null) n(this);
			else {
				var t = cr();
				for (let [e, n] of r) t.reverted_values.has(e) && t.reverted_values.set(e, n);
				try {
					n(this);
				} finally {
					I = t.parent;
				}
			}
		}), e.clear());
	}
	settled() {
		return (this.#i ??= nt()).promise;
	}
	static ensure() {
		if (F === null) {
			let e = F = new n();
			or === null && !pr && gt(() => {
				e.started || e.flush();
			});
		}
		return F;
	}
	activate() {
		F = this, R = this, ni !== this.id && (ni = null);
	}
	with_view(e) {
		return R === this ? e() : ra(() => (this.activate(), e()));
	}
	get_record(e) {
		return this.records?.get(e);
	}
	mark(n, r, i = null) {
		var a = n.reactions;
		if (a !== null) for (var o = pt(), s = a.length, c = 0; c < s; c++) {
			var l = a[c], u = l.f;
			if (o || l !== H) {
				var d = (u & e) === 0;
				if (la && u & 131072) {
					if (!this.is_fork) {
						d && M(l, r);
						var f = l;
						_i.size === 0 && gt(ta), _i.set(f, this);
					}
				} else if (u & 2) {
					d && M(l, r);
					var p = l;
					dr?.delete(p), p.mv !== _r && (p.mv = _r, this.mark(p, t, i));
				} else if (d) {
					var m = l;
					u & 16 && di !== null && (M(m, r), di.add(m)), i === null ? this.schedule(m, r) : (M(m, r), i.push(m));
				}
			}
		}
	}
	schedule(e, n) {
		fr = e, or === this || !this.started && !this.is_fork && e === V || !this.started && !this.is_fork && this.prev === null && this.next === null && R === null ? this.#x(e, n) : (e.f & 2097152 || (n = t), this.#v(e, n));
	}
	#x(e, t) {
		e.f & 2048 || M(e, t), this.#o.push(e);
	}
	#S(e = !1) {
		var t = this.records;
		if (t !== null) {
			this.records = null;
			for (let [n, r] of t) n.f & 16386 || (e && _c(n, r), tl(n));
		}
	}
	#C() {
		if (this.linked) {
			var e = this.prev, t = this.next;
			e === null ? ir = t : e.next = t, t === null ? ar = e : t.prev = e, this.linked = !1, this.#S();
		}
	}
};
function z(e) {
	return si(e);
}
function si(e) {
	var t = pr, n = R === F ? null : R;
	pr = !0;
	try {
		var r;
		for (e && (si(), r = e());;) {
			if (_t(), F === null) return r;
			F.flush();
		}
	} finally {
		pr = t, R = n;
	}
}
function ci() {
	try {
		at();
	} catch (e) {
		it(e, fr);
	}
}
var li = !1, ui = null, di = null, fi = null;
function pi(e) {
	if ((e.f & 32772) != 4) return !1;
	for (var t = e.b; t !== null; t = t.parent) if (t.is_pending) return t.defer_effect(e), !0;
	return !1;
}
function mi(e, t = null) {
	var n = e.length;
	if (n === 0) return t;
	for (var r = 0; r < n;) {
		var i = e[r++];
		if (!(i.f & 24576) && !F?.is_skipped(i) && !pi(i) && cc(i)) {
			di = /* @__PURE__ */ new Set();
			var a = os;
			if (al(i), i.edges === null && i.first === null && i.nodes === null && i.teardown === null && i.ac === null && io(i), di?.size > 0) {
				var o = I;
				t !== null && cr(t);
				var s = fi;
				fi = new Map(t);
				try {
					for (let e of di) {
						if (e.f & 24576 || F?.is_skipped(e)) continue;
						let t = [e], n = e.parent;
						for (; n !== null;) di.has(n) && (di.delete(n), t.push(n)), n = n.parent;
						for (let e = t.length - 1; e >= 0; e--) {
							let n = t[e];
							n.f & 24576 || F?.is_skipped(n) || al(n);
						}
					}
				} finally {
					fi = s, di?.clear(), I = o;
				}
			}
			if (os !== a && F !== null && ui !== null) for (let e of ui) {
				var c = F.current.get(e);
				c !== void 0 && c.wv > a && (t ??= /* @__PURE__ */ new Map()).set(e, c);
			}
		}
		ui?.clear();
	}
	return di = null, t;
}
function hi(e, t) {
	for (var n = e.next; n !== null && (n.is_fork || !n.current.has(t));) n = n.next;
	return n;
}
function gi(e, t) {
	_s(), e.v = t.v, e.wv = t.wv, e.f = t.e ? e.f | d : e.f & ~d, e.f & 2 && (e.f |= f, on(e));
}
var _i = /* @__PURE__ */ new Map(), ea = null;
function ta() {
	z(() => {
		let e = _i;
		_i = /* @__PURE__ */ new Map();
		for (let [n, r] of e) {
			let e = na.get(n);
			n.f & 16384 || !(n.f & 10240) && (n.f & 4096 || M(n, t), cc(n) === !1) || nr(e);
		}
	});
}
var na = /* @__PURE__ */ new WeakMap();
function ra(e) {
	var t = R;
	R = null;
	try {
		return e();
	} finally {
		R = t;
	}
}
function ia(e, t) {
	if (!(t !== 0 && e.f & 32 && e.wv < t)) {
		M(e, 0);
		for (var n = e.first; n !== null;) ia(n, t), n = n.next;
	}
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/reactivity/effects.js
function aa(e) {
	H === null && (V === null && function(e) {
		throw Error("https://svelte.dev/e/effect_orphan");
	}({ rune: e }), function(e) {
		throw Error("https://svelte.dev/e/effect_in_unowned_derived");
	}()), fo && function(e) {
		throw Error("https://svelte.dev/e/effect_in_teardown");
	}({ rune: e });
}
function oa(t, r) {
	var i = H;
	i !== null && i.f & 8192 && (t |= n);
	var o = {
		ctx: j,
		deps: null,
		dv: null,
		edges: null,
		nodes: null,
		f: t | e | 512,
		first: null,
		fn: r,
		last: null,
		next: null,
		parent: i,
		b: i && i.b,
		prev: null,
		teardown: null,
		wv: 0,
		ac: null,
		r: nn
	}, s = o;
	if (t & 4) mr === null ? oi.ensure().schedule(o, e) : mr.push(o);
	else if (r !== null) {
		try {
			al(o);
		} catch (e) {
			throw B(o), e;
		}
		s.edges === null && s.teardown === null && s.nodes === null && s.first === s.last && !(s.f & 524288) && (s = s.first, t & 16 && t & 65536 && s !== null && (s.f |= a));
	}
	if (s !== null && (s.parent = i, i !== null && function(e, t) {
		var n = t.last;
		n === null ? t.last = t.first = e : (n.next = e, e.prev = n, t.last = e);
	}(s, i), V !== null && V.f & 2 && !(t & 64))) {
		var c = V;
		(c.effects ??= []).push(s);
	}
	return o;
}
function sa(e) {
	aa("$effect");
	var t = H.f;
	if (!V && t & 32 && j !== null && !j.i) {
		var n = j;
		(n.e ??= []).push(e);
	} else return ca(e);
}
function ca(e) {
	return oa(4, e);
}
var la = !1;
function ua(e) {
	oi.ensure();
	let t = oa(64 | s, e);
	return () => {
		B(t);
	};
}
function da(e) {
	oi.ensure();
	let t = oa(64 | s, e);
	return (e = {}) => new Promise((n) => {
		e.outro ? ao(t, () => {
			B(t), n(void 0);
		}) : (B(t), n(void 0));
	});
}
function fa(e) {
	return oa(4, e);
}
function pa(e, t = 0) {
	return oa(t, e);
}
function ma(e, t = [], n = [], r = []) {
	(function(e, t, n, r) {
		r(t.map(pt() ? sn : ln));
	})(r, t, n, (t) => {
		oa(0, () => {
			e(...t.map(G));
		});
	});
}
function ha(e, t = 0) {
	return oa(16 | t, e);
}
function ga(e) {
	return oa(32 | s, e);
}
function _a(e) {
	var t = e.teardown;
	if (t !== null) {
		e.teardown = null;
		let n = fo, r = po, i = I, a = V;
		mo(!0), es(null);
		try {
			t.call(null);
		} catch (t) {
			it(t, e.parent);
		} finally {
			mo(n, r), sr(i), es(a);
		}
	}
}
function eo(e, t = !1, n = null) {
	var r = n === null ? e.first : n.next;
	for (n === null && (e.first = e.last = null); r !== null;) {
		var i = r.next;
		r.f & 64 ? (n !== null && io(r), no(r)) : B(r, t), r = i;
	}
}
function to(e) {
	for (var t = e.first; t !== null;) {
		var n = t.next;
		t.f & 64 ? (io(t), no(t)) : t.f & 32 || B(t), t = n;
	}
}
function no(e) {
	e.parent = e.prev = e.next = null, function(e) {
		for (let t = ai.length - 1; t >= 0; t--) e.wv >= ai[t] && ii[t].push(e);
	}(e);
}
function B(e, t = !0) {
	var n = !1;
	try {
		t && e.nodes !== null && e.nodes.end !== null && (ro(e.nodes.start, e.nodes.end), n = !0), e.f |= i, eo(e, t && !n), il(e);
		var r = e.nodes && e.nodes.t;
		if (r !== null) for (let e of r) e.stop();
		_a(e);
	} finally {}
	e.f ^= i, e.f |= 16384;
	var a = e.parent;
	a !== null && a.first !== null && io(e), e.next = e.prev = e.teardown = e.ctx = e.deps = e.dv = e.edges = e.fn = e.nodes = e.ac = e.b = e.r = null;
}
function ro(e, t) {
	for (; e !== null;) {
		var n = e === t ? null : /* @__PURE__ */ gl(e);
		gu(e), e = n;
	}
}
function io(e) {
	var t = e.parent, n = e.prev, r = e.next;
	n !== null && (n.next = r), r !== null && (r.prev = n), t !== null && (t.first === e && (t.first = r), t.last === e && (t.last = n));
}
function ao(e, t, n = !0) {
	var r = [];
	e.f |= 256, oo(e, r, !0);
	var i = () => {
		n && B(e), t && t();
	}, a = r.length;
	if (a > 0) {
		var o = I, s = () => {
			if (!--a) {
				var e = I;
				try {
					o && (o.derived_cache?.clear(), sr(o)), i();
				} finally {
					o && sr(e);
				}
			}
		};
		for (var c of r) c.out(s);
	} else i();
}
function oo(e, t, r) {
	if (!(e.f & 8192)) {
		e.f ^= n;
		var i = e.nodes && e.nodes.t;
		if (i !== null) for (let e of i) (e.is_global || r) && t.push(e);
		for (var a = e.first; a !== null;) {
			var o = a.next;
			if (!(a.f & 268435520)) {
				var s = !!(a.f & 65536) || !!(a.f & 32) && !!(e.f & 16);
				oo(a, t, s ? r : !1);
			}
			a = o;
		}
	}
}
function so(e) {
	if (e.f & 8448) {
		var t = (e.f & c) === 0;
		t && (e.f &= -257), co(e, !0, t);
	}
}
function co(e, n, r) {
	e.f &= -8193, e.f & 6144 && oi.ensure().schedule(e, t);
	for (var i = e.first; i !== null;) {
		var a = i.next, o = !!(i.f & 65536) || !!(i.f & 32);
		i.f & 268435776 || co(i, o ? n : !1, r), i = a;
	}
	var s = e.nodes && e.nodes.t;
	if (r && s !== null) for (let e of s) (e.is_global || n) && e.in();
}
function lo(e, t) {
	if (e.nodes) try {
		for (var n = e.nodes.start, r = e.nodes.end; n !== null;) {
			var i = n === r ? null : /* @__PURE__ */ gl(n);
			mu(t, n), n = i;
		}
	} finally {}
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/legacy.js
var uo = null, fo = !1, po = 0;
function mo(e, t = os) {
	fo = e, po = t;
}
var ho = {
	v: void 0,
	wv: 0,
	e: !1,
	assigned: !1
}, V = null, go = null, _o = !1;
function es(e) {
	V = e;
}
var H = null;
function ts(e) {
	H = e;
}
var ns = null;
function rs(e) {
	V !== null && (V.f & 2097152 || V.f & 2) && (ns ??= /* @__PURE__ */ new Set()).add(e);
}
var U = null, is = null, as = null, os = 1, ss = [], W = 1, cs = 1;
function ls() {
	return cs - W - (U === null ? 0 : U.length);
}
var us = 0, ds = 0;
function fs(e) {
	ds = e;
}
var ps = 0, ms = null, hs = 0, gs = 0;
function _s() {
	(ps !== 0 || L !== null) && (ms?.clear(), gs++, hs = ei());
}
function ec() {
	ps = 0, ms = null;
}
function tc(e = !1) {
	return e || _s(), ++os;
}
function nc(e) {
	return L === null ? (fn(e), e.wv) : e.f & 2 ? pn(e).wv : (L.get(e) ?? e).wv;
}
function rc(e, t, n = null) {
	if (e !== null) {
		ps !== 0 && L !== null && (ps += t.length) > 1e5 && (ms ??= /* @__PURE__ */ new Map());
		for (var r = 0; r < t.length; r++) {
			var i = nc(e[r]);
			if (sc(n)) return !0;
			if (i !== t[r]) return !1;
		}
	}
	return !0;
}
function ic(e, t, n = null, r = null) {
	if (e !== null) for (var i = 0; i < e.length; i++) {
		if (sc(n)) return !1;
		var a = e[i];
		if (a.f & 2) {
			var o = a;
			if (L === null ? fn(a) : o = pn(a), sc(n)) return !1;
			if (o.wv > t) {
				if (o === a ? a.f & 67108864 : !("dv" in o)) return !0;
				if (r === null) r = /* @__PURE__ */ new Set();
				else if (r.has(o)) continue;
				if (ic(o.deps, t, n, r)) return !0;
				r.add(o);
			}
		} else if (nc(a) > t) return !0;
	}
	return !1;
}
function ac(e) {
	return !!(e.f & 4194320) && R?.get_record(e) || e;
}
function oc(e) {
	var t = e.f & 2 ? e.parent : e;
	return sc(t) ? null : t;
}
function sc(e) {
	return e !== null && !!(e.f & 16384);
}
function cc(e) {
	var t = e.f;
	if (!(t & 6144)) return !1;
	if ((t & 67110912) == 2048) return !0;
	var n = oc(e);
	if (t & 67108864) {
		if (ic(e.deps, e.wv, n)) return !0;
	} else {
		var r = ac(e), i = r.deps, a = r.dv;
		if (a === null) return !0;
		if (ps !== 0 && (t & 514) == 2 && L === null) {
			var o = e, s = hs;
			if (o.mv === s) return !1;
			if (!rc(i, a, n)) return !0;
			s === hs && !sc(n) && (o.mv = s);
		} else if (!rc(i, a, n)) return !0;
	}
	return sc(n) || t & 512 && M(e, 0), !1;
}
function lc(n, r, i, a = e) {
	var o = n.reactions;
	if (o !== null && !(ns !== null && ns.has(n))) for (var s = 0; s < o.length; s++) {
		var c = o[s];
		if (c.f & 2) {
			var l = c;
			if (l.mv === i) continue;
			l.mv = i, lc(l, r, i, t);
		} else r === c && oi.ensure().schedule(r, a);
	}
}
var uc = null;
function dc(e) {
	var t = U, n = W, i = is, a = as, o = V, s = go, c = ns, u = j, d = _o, f = ds, p = e.f, m = e.deps;
	W = cs, as = is = U = null, V = p & 96 ? null : e, ns = null, go = e, lt(e.ctx), _o = !1, ds = ++us;
	var h = uc;
	uc = null;
	try {
		e.f |= l;
		var g = (0, e.fn)();
		if (e.f |= r, pc(e, p, g, !1), as !== null && pt() && !_o && cs > W && !(e.f & 6146)) for (var _ = ei(), v = 0; v < as.length; v++) lc(as[v], e, _);
		return as !== null && o !== null && o === s && o !== e && (a === null ? a = as : a.push(...as)), g;
	} catch (t) {
		var y = t;
		try {
			y = rt(t);
		} finally {
			pc(e, p, y, y === t);
		}
		return y;
	} finally {
		uc?.signal, U !== null && fc(U, U.length), m !== null && fc(m, ls()), e.f ^= l, cs = W, W = n, U = t, is = i, as = a, V = o, go = s, ns = c, lt(u), _o = d, ds = f, uc = h;
	}
}
function fc(e, t) {
	if (W === 1) for (let n = 0; n < t; n++) e[n].rv = 0;
	else for (let n = t - 1; n >= 0; n--) e[n].rv = ss.pop();
}
function pc(e, t, n, r) {
	var i = e.deps, a = cs - W, o = e.dv;
	if (!(e.f & 16384)) {
		if (t & 2 && fo) sl(i, a, t, n, r);
		else if (t & 2 && L === null && ir !== null && ir.next !== null && gc(e, t), U === null && L === null && o !== null && a === i?.length && e.edges === i && !(t & 4194320)) {
			for (var s = 0; s < a; s++) o[s] = i[s].wv;
			o.length !== a && (o.length = a), t & 2 && mc(e, n, r);
		} else hc(e, t, a, n, r);
	}
}
function mc(e, t, n) {
	var r = e.f & ~f;
	(n || r & 8388608 || !e.equals(t)) && (e.v = t, e.wv = tc(!0), r = n ? r | d : r & ~d), e.f = r, on(e);
}
function hc(e, t, n, r, i) {
	var a = !(t & 4194304) && (t & 32784) != 32784 ? !1 : R !== null && R === F, o = e.deps, s = o, c = ls();
	(U !== null || c !== o?.length) && (s = c === 0 ? U : o.slice(0, c).concat(U ?? []));
	var l = (!a && L === null ? e.dv : is) ?? [];
	if (L === null) for (var u = 0; u < n; u++) l[u] = s[u].wv;
	else for (u = 0; u < n; u++) {
		var d = s[u];
		d.f & 2 ? l[u] ??= -1 : l[u] = (L.get(d) ?? d).wv;
	}
	if (L !== null && t & 2) {
		var f = e, p = L.get(f);
		for (a = p !== void 0 && p.wv !== f.wv, u = 0; !a && u < n; u++) d = s[u], a = l[u] !== d.wv || !!(d.f & 6144);
		a || gc(f, t);
	}
	l.length !== n && (l.length = n);
	var m = a || el(e), h = V !== null && !_o && !!(e.f & 512), g = e.edges;
	if (a && g !== null) {
		if (U !== null) {
			e.edges = g = g.slice();
			for (d of U) le.call(g, d) || (g.push(d), h && (d.reactions ??= []).push(e));
		}
	} else if (!m && g === o) {
		if (g !== null) for (u = c; u < g.length; u++) rl(e, g[u]);
		if (h && U !== null) for (d of U) (d.reactions ??= []).push(e);
		e.edges = s;
	} else {
		var _ = new Set(s);
		if (m) for (var v = ir; v !== null; v = v.next) for (d of v.records?.get(e)?.deps ?? []) _.add(d);
		var y = m ? Array.from(_) : s;
		for (d of g ?? []) _.delete(d) || rl(e, d);
		if (h) for (d of _) (d.reactions ??= []).push(e);
		e.edges = y;
	}
	if (a) {
		var b = R;
		(b.records ??= /* @__PURE__ */ new Map()).set(e, t & 2 ? {
			deps: s,
			dv: l,
			v: r,
			e: i,
			wv: function(e, t, n, r) {
				return e.wv;
			}(e, b, r, i),
			ac: uc
		} : {
			deps: s,
			dv: l,
			ac: uc
		});
	} else e.deps = s, e.dv = l, t & 2 && (mc(e, r, i), R?.records?.delete(e));
}
function gc(e, t) {
	var n = e.dv;
	if (!(n === null || n.length === 0 || t & 67108864)) for (var r, i = ir; i !== null; i = i.next) i !== R && !i.records?.has(e) && (r ??= {
		deps: e.deps,
		dv: n.slice(),
		v: e.v,
		wv: e.wv,
		e: (t & d) !== 0
	}, (i.records ??= /* @__PURE__ */ new Map()).set(e, r));
}
function _c(e, t) {
	if (e.deps = t.deps, e.dv = e.f & 2 ? t.dv.slice() : t.dv, e.f & 2) {
		var n = e;
		n.v = t.v, n.wv = t.wv, n.f = (t.e ? n.f | d : n.f & ~d) & ~f, on(n);
	}
	e.ac = t.ac ?? null, t.ac = null;
}
function el(e) {
	for (var t = ir; t !== null; t = t.next) if (t.records?.has(e)) return !0;
	return !1;
}
function tl(e) {
	var t = e.edges, n = e.deps;
	if (!(t === n || el(e))) {
		for (var r of t) n !== null && le.call(n, r) || rl(e, r);
		e.edges = n;
	}
}
function nl(e, t) {
	var n = e.reactions ??= [];
	le.call(n, t) || n.push(t);
}
function rl(e, t) {
	let n = t.reactions;
	if (n !== null) {
		var r = ce.call(n, e);
		if (r !== -1) {
			var i = n.length - 1;
			i === 0 ? n = t.reactions = null : (n[r] = n[i], n.pop());
		}
	}
	if (n === null && t.f & 2 && (U === null || !le.call(U, t))) {
		var a = t;
		a.f & 512 && (a.f ^= 512, dr?.delete(a)), a.v !== S && on(a), function(e) {
			if (e.effects !== null) for (let t of e.effects) (t.teardown || t.f & 0x8000000) && (t.teardown?.(), t.fn !== null && (t.teardown = tt), il(t), eo(t));
		}(a), il(a);
	}
}
function il(e) {
	var t = e.edges;
	if (t !== null) for (var n = 0; n < t.length; n++) rl(e, t[n]);
}
function al(e) {
	var t = e.f;
	if (!(t & 16384)) {
		M(e, 0);
		var n = H;
		H = e;
		try {
			if (t & 16777232 ? to(e) : eo(e), _a(e), e.f & 16384) return;
			var r = dc(e);
			e.teardown = typeof r == "function" ? r : null, t & 96 || (e.wv = os);
		} finally {
			H = n;
		}
	}
}
function G(e) {
	var t = e.f, n = !!(t & 2), r = !1;
	uo?.add(e);
	var i = null, a = !1;
	if (V !== null && !_o && !(H !== null && H.f & 16384) && (ns === null || !ns.has(e))) {
		r = n && !(e.f & 512) && !!(V.f & 512);
		var o = V.deps;
		if (V.f & 2097152) e.rv < W && (W !== 1 && ss.push(e.rv), e.rv = cs++, U === null ? (o === null || o[e.rv - W] !== e) && (U = [e]) : U.push(e)), a = !0;
		else {
			i = V;
			var s = V.edges;
			s !== null && le.call(s, e) || (V.edges = s === null ? [e] : [...s, e]), nl(e, V);
		}
	}
	if (fo) {
		var c = cl(e);
		if (c !== void 0) {
			if (c.e) throw c.v;
			return c.v;
		}
	}
	var l;
	if (n) {
		var u = e, d = !(t & 32768) && u.edges === null;
		if (r && (u.f |= 512), !(t & 512) && !d) {
			var f = ps === 0;
			f && (ps = 1, hs = ei());
			try {
				L === null ? fn(u) : l = pn(u);
			} finally {
				f && ec(), r && (mn(u), ol(u));
			}
		} else L === null ? fn(u) : l = pn(u);
		if (l !== void 0 && a) {
			var p = e.rv - W, m = is ??= Array(p + 1), h = m[p];
			h === void 0 ? m[p] = l.wv : h !== l.wv && (m[p] = -1);
		}
	} else L !== null && (l = L.get(e));
	if (i !== null && function(e, t, n) {
		var r = ac(e), i = r.deps;
		r.dv === null || i !== null && le.call(i, t) || (r.deps = i === null ? [t] : [...i, t], r.dv.push(n));
	}(i, e, l === void 0 ? e.wv : l.wv), l !== void 0 && l !== e) {
		if (l.e) throw l.v;
		return l.v;
	}
	if (e.f & 8388608) throw e.v;
	return e.v;
}
function ol(e) {
	if (e.f |= 512, e.edges !== null) for (let t of e.edges) nl(t, e), t.f & 2 && !(t.f & 512) && (mn(t), ol(t));
}
function sl(e, t, n, r, i) {
	for (var a = 0, o = ls(), s = 0; s < t; s++) {
		var c = s < o ? e[s] : U[s - o];
		a = Math.max(a, ll(c));
	}
	ho = {
		v: r,
		wv: a,
		e: i,
		assigned: (n & f) !== 0
	};
}
function cl(e) {
	var t = e.wv > po ? void 0 : I?.reverted_values.get(e);
	if (!(e.f & 2)) return t;
	var n = e, r = (I ?? cr()).derived_cache ??= /* @__PURE__ */ new Map(), i = r.get(n);
	if (i !== void 0) return i;
	var a = t ?? L?.get(n), o = a === void 0 ? (n.f & f) !== 0 : a.assigned, s = a === void 0 && !o ? n.dv : null, c = n.deps ?? [], l = o || s !== null, u = s?.length ?? c.length;
	a ??= {
		v: n.v,
		wv: n.wv,
		e: (n.f & d) !== 0,
		assigned: (n.f & f) !== 0
	};
	for (var p = 0; l && p < u; p++) {
		var m = ll(c[p]);
		l = s === null ? m <= a.wv : m === s[p];
	}
	return l ? i = a : (dn(n), i = ho, a.wv < i.wv && !a.e && !i.e && n.equals.call(a, i.v) && (i.wv = a.wv)), r.set(n, i), i;
}
function ll(e) {
	return (cl(e) ?? L?.get(e) ?? e).wv;
}
function K(e) {
	var t = _o;
	try {
		return _o = !0, e();
	} finally {
		_o = t;
	}
}
function ul(e) {
	return ((fo && e.wv <= po ? I?.reverted_values.get(e) : void 0) ?? L?.get(e) ?? e).v;
}
function q(e) {
	if (typeof e != "object" || !e || p in e || m in e) return e;
	let t = ge(e);
	if (t !== me && t !== he) return e;
	var n = /* @__PURE__ */ new Map(), r = se(e), i = /* @__PURE__ */ N(0), a = null, o = ds, s = (e) => {
		if (ds === o) return e();
		var t = V, n = ds;
		es(null), fs(o);
		var r = e();
		return es(t), fs(n), r;
	}, c = e;
	r && n.set("length", /* @__PURE__ */ N(e.length, a));
	var l = (e, t) => s(() => {
		var e = t?.writable ? t.value : S, n = /* @__PURE__ */ N(e, a);
		try {
			n.v = q(e);
		} catch {}
		return n;
	});
	return new Proxy(c, {
		defineProperty(e, t, r) {
			"value" in r && r.configurable !== !1 && r.enumerable !== !1 && r.writable !== !1 || function(e) {
				throw Error("https://svelte.dev/e/state_descriptors_fixed");
			}(), _n(i);
			var o = n.get(t);
			return o === void 0 ? s(() => {
				var e = /* @__PURE__ */ N(r.value, a);
				return n.set(t, e), e;
			}) : er(o, r.value, !0), !0;
		},
		deleteProperty(e, t) {
			_n(i);
			var r = n.get(t);
			if (r === void 0) {
				var a = A(e, t);
				if (a === void 0) return !0;
				r = l(t, a), n.set(t, r);
			} else if (ur(r) === S) return fo && lr(r, i), !0;
			return er(r, S), rr(i), !0;
		},
		get(r, i, o) {
			if (i === p) return e;
			var c = n.get(i);
			if (c === void 0) {
				var l = i in r, u = l ? A(r, i) : void 0;
				(!l || u?.writable || !u && V !== null) && (c = s(() => /* @__PURE__ */ N(u ? q(r[i]) : S, a)), n.set(i, c));
			}
			if (c !== void 0) {
				var d = G(c);
				return d === S ? Reflect.get(t, i, o) : d;
			}
			return Reflect.get(r, i, o);
		},
		getOwnPropertyDescriptor(e, t) {
			this.has?.(e, t);
			var r = Reflect.getOwnPropertyDescriptor(e, t), i = n.get(t);
			if (i === void 0 && r === void 0 && V !== null && (i = l(t, r), n.set(t, i)), i !== void 0) {
				var a = G(i);
				if (a === S) return;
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
			if (r === p) return !0;
			var i = n.get(r), o = i === void 0 && Reflect.has(e, r);
			return i !== void 0 || (H !== null || V !== null) && (!o || A(e, r)?.writable) ? (i === void 0 && (i = s(() => /* @__PURE__ */ N(o ? q(e[r]) : S, a)), n.set(r, i)), G(i) !== S || r in t) : o;
		},
		set(e, a, o, c) {
			_n(i);
			var u = n.get(a), d = A(e, a), f = u === void 0 ? d !== void 0 : ur(u) !== S;
			if (!f && d === void 0 && a in e && (!(A(t, a) ?? A(me, a))?.writable || !_e(e))) return !0;
			if (r && a === "length") for (var p = o; p < ur(u); p += 1) {
				var m = n.get(p + "");
				m === void 0 && p in e && (m = l(p + "", A(e, p)), n.set(p + "", m)), m !== void 0 && er(m, S);
			}
			if (u === void 0) (!f || d?.writable) && (u = l(a, d), er(u, q(o)), n.set(a, u));
			else {
				var h = s(() => q(o));
				er(u, h);
			}
			if (d?.set && d.set.call(c, o), !f) {
				if (r && typeof a == "string") {
					var g = n.get("length"), _ = Number(a);
					Number.isInteger(_) && _ >= ur(g) && er(g, _ + 1);
				}
				rr(i);
			}
			return !0;
		},
		ownKeys(e) {
			G(i);
			var t = Reflect.ownKeys(e).filter((e) => {
				var t = n.get(e);
				return t === void 0 || ul(t) !== S;
			});
			for (var [r, a] of n) ul(a) !== S && !et.call(e, r) && t.push(r);
			return t;
		},
		setPrototypeOf() {
			(function(e) {
				throw Error("https://svelte.dev/e/state_prototype_fixed");
			})();
		}
	});
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/operations.js
var dl, fl = st, pl = st;
function ml() {
	return document.createTextNode("");
}
function hl() {
	return document.createTextNode("");
}
/*@__NO_SIDE_EFFECTS__*/
function J(e) {
	return fl.call(e);
}
/*@__NO_SIDE_EFFECTS__*/
function gl(e) {
	return pl.call(e);
}
function _l(e, t) {
	if (!T) return /* @__PURE__ */ J(e);
	var n = /* @__PURE__ */ J(D);
	if (n === null) n = mu(D, ml());
	else if (t && uu(n) !== 3) {
		var r = ml();
		return hu(n, r), O(r), r;
	}
	return t && lu(n), O(n), n;
}
function eu(e, t = !1) {
	if (!T) {
		var n = /* @__PURE__ */ J(e);
		return n instanceof Comment && _u(n) === "" ? /* @__PURE__ */ gl(n) : n;
	}
	if (t) {
		if (uu(D) !== 3) {
			var r = ml();
			return D && hu(D, r), O(r), r;
		}
		lu(D);
	}
	return D;
}
function tu(e, t = !1) {
	if (!T) return /* @__PURE__ */ J(e);
	var n = _l(e, t);
	return ae(e), n;
}
function nu(e, t = 1, n = !1) {
	let r = T ? D : e;
	for (var i; t--;) i = r, r = /* @__PURE__ */ gl(r);
	if (!T) return r;
	if (n) {
		if (uu(r) !== 3) {
			var a = ml();
			return r === null ? i && function(e, t) {
				e.after(t);
			}(i, a) : hu(r, a), O(a), a;
		}
		lu(r);
	}
	return O(r), r;
}
function ru(e) {
	e.textContent = "";
}
function iu() {
	return fi !== null && !!(H.f & r);
}
function au(e, t, n) {
	return t == null || t === "http://www.w3.org/1999/xhtml" ? n ? document.createElement(e, { is: n }) : document.createElement(e) : n ? document.createElementNS(t, e, { is: n }) : document.createElementNS(t, e);
}
function ou() {
	return document.createDocumentFragment();
}
function su(e = "") {
	return document.createComment(e);
}
function cu(e, t, n = "") {
	if (t.startsWith("xlink:")) e.setAttributeNS("http://www.w3.org/1999/xlink", t, n);
	else return e.setAttribute(t, n);
}
function lu(e) {
	if (e.nodeValue.length < 65536) return;
	let t = e.nextSibling;
	for (; t !== null && uu(t) === 3;) t.remove(), e.nodeValue += t.nodeValue, t = e.nextSibling;
}
function uu(e) {
	if (e != null) return e.nodeType;
}
function du(e) {
	return e.nodeName;
}
function fu(e) {
	return e.lastChild;
}
function pu(e) {
	return e.parentNode;
}
function mu(e, t) {
	return e.appendChild(t);
}
function hu(e, t) {
	e.before(t);
}
function gu(e) {
	e.remove();
}
function _u(e) {
	return e.nodeValue;
}
function ed(e, t) {
	return e.getAttribute(t);
}
function td(e, t) {
	e.removeAttribute(t);
}
function nd(e, t) {
	e.innerHTML = t;
}
function rd(e, t, n, r) {
	e.style.setProperty(t, n, r);
}
function id(e, t) {
	e.style.removeProperty(t);
}
function ad(e, t, n) {
	e.classList.toggle(t, n);
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/disclose-version.js
(function() {
	if (dl === void 0) {
		dl = window;
		var e = Element.prototype, t = Node.prototype, n = Text.prototype;
		fl = A(t, "firstChild").get, pl = A(t, "nextSibling").get, _e(e) && (e[_] = void 0, e[g] = null, e[v] = void 0, e.__e = void 0), _e(n) && (n[y] = void 0);
	}
})(), typeof window < "u" && ((globalThis.__svelte ??= {}).v ??= /* @__PURE__ */ new Set()).add("5");
// src/editortype.ts
var od = {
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
}, sd = [
	"expanded",
	"icon",
	"arrow-color",
	"title",
	"style"
], cd = /* @__PURE__ */ function(e) {
	return e.CSS = "css", e.Object = "object", e;
}({}), ld = (e, t) => e.filter((e) => e.name !== t).map((e) => Array.isArray(e.schema) ? {
	...e,
	schema: ld(e.schema, t)
} : e), ud = {
	name: "style",
	label: "CSS text",
	selector: { text: { multiline: !0 } }
}, dd = {
	name: "style",
	label: "CSS structured object",
	selector: { object: {} }
}, fd = { icon: {} }, pd = { text: {} }, md = { boolean: {} }, hd = (e) => ({ number: { unit_of_measurement: e } }), gd = (e, t) => ({
	name: e,
	label: t,
	selector: fd
}), Y = (e, t) => ({
	name: e,
	label: t,
	selector: pd
}), _d = (e, t) => ({
	name: e,
	label: t,
	selector: md
}), ef = (e, t, n) => ({
	name: e,
	label: t,
	selector: hd(n)
}), tf = [{
	type: "expandable",
	label: "Expander Card Settings",
	icon: "mdi:arrow-down-bold-box-outline",
	schema: [
		{ ...Y("title", "Title") },
		{ ...gd("icon", "Icon") },
		{
			type: "expandable",
			label: "Expander control",
			icon: "mdi:cog-outline",
			schema: [{
				type: "grid",
				schema: [
					{ ..._d("expanded", "Start expanded") },
					{ ..._d("animation", "Enable animation") },
					{ ...ef("auto-close", "Auto-close delay (0 disables)", "s") },
					{ ..._d("auto-close-reset-on-interaction", "Restart auto-close timer on interaction") },
					{ ..._d("auto-close-pause-on-hover", "Pause auto-close while the mouse is over the card") },
					{ ..._d("close-on-outside-click", "Close on click outside") },
					{ ..._d("outside-click-includes-title", "Click on title-card also closes") },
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
					{ ...ef("min-width-expanded", "Min width expanded", "px") },
					{ ...ef("max-width-expanded", "Max width expanded", "px") },
					{ ...Y("storage-id", "Storage ID") },
					{ ...Y("expander-card-id", "Expander card ID") }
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
					{ ...Y("arrow-color", "Icon color") },
					{ ...Y("icon-rotate-degree", "Icon rotate degree") },
					{ ...Y("header-color", "Header color") },
					{ ...Y("button-background", "Button background color") },
					{ ...Y("expander-card-background", "Background") },
					{ ...Y("expander-card-background-expanded", "Background when expanded") },
					{ ...Y("expander-card-display", "Expander card display") },
					{ ..._d("clear", "Clear border and background") },
					{ ...Y("gap", "Gap") },
					{ ...Y("padding", "Padding") }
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
					{ ...Y("expanded-gap", "Card gap") },
					{ ...Y("child-padding", "Card padding") },
					{ ...Y("child-margin-top", "Card margin top") },
					{ ..._d("clear-children", "Clear card border and background") }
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
					{ ..._d("title-card-clickable", "Make title card clickable to expand/collapse") },
					{ ..._d("title-card-button-overlay", "Overlay expand button on title card") },
					{ ...Y("overlay-margin", "Overlay margin") },
					{ ...Y("title-card-padding", "Title card padding") }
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
}], nf = (e, t) => new Promise((n) => {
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
}), rf = window, af = rf.cardHelpers, of = new Promise((e) => {
	af && e(), rf.loadCardHelpers && rf.loadCardHelpers().then((t) => {
		af = t, rf.cardHelpers = af, e();
	});
});
async function sf() {
	let e = document.querySelector("home-assistant")?.hass;
	if (e) return (await e.callWS({ type: "config/auth/list" })).filter((e) => !e.system_generated).map((e) => e.name);
}
var cf = async () => {
	let e = await of.then(() => af.createCardElement({
		type: "vertical-stack",
		cards: []
	})), t = await customElements.whenDefined("hui-vertical-stack-card").then(() => e.constructor.getConfigElement()), n = await sf();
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
					await nf(this, t);
				}));
			}, this._computeLabelCallback = (e) => e.label ?? e.name ?? "", this._valueChanged = (e) => {
				let t = e.detail.value, n = Object.entries(od);
				for (let [e, r] of n) typeof r == "object" && Array.isArray(r) && Array.isArray(t[e]) ? JSON.stringify(t[e]) === JSON.stringify(r) && delete t[e] : t[e] === r && delete t[e];
				this._config = t, this.dispatchEvent(new CustomEvent("config-changed", { detail: { config: this._config } }));
			}, this._users = n;
		}
		setConfig(e) {
			this._config = e;
		}
		get _schema() {
			let e = JSON.stringify(tf), t = this._users.map((e) => e.replace(/\\/g, "\\\\").replace(/"/g, "\\\"")).join("\",\""), n = e.replace(/\[\[users\]\]/g, t);
			n = n.replace(/\[\[templates\]\]/g, sd.filter((e) => !this._config.templates?.some((t) => t.template === e)).join("\",\""));
			let r = (this._config.style && typeof this._config.style == "object" ? cd.Object : cd.CSS) === cd.CSS ? JSON.stringify(ud) : JSON.stringify(dd);
			n = n.replace(/"\[\[style\]\]"/g, r);
			let i = JSON.parse(n);
			return this._config["close-on-outside-click"] ? i : ld(i, "outside-click-includes-title");
		}
		set _schema(e) {}
		connectedCallback() {
			super.connectedCallback(), this.addEventListener("show-dialog", this.showDialogCallback.bind(this), !0);
		}
		disconnectedCallback() {
			super.disconnectedCallback(), this.removeEventListener("show-dialog", this.showDialogCallback.bind(this), !0);
		}
	};
}, lf = (async () => {
	for (; customElements.get("home-assistant") === void 0;) await new Promise((e) => rf.setTimeout(e, 100));
	if (!customElements.get("expander-card-editor")) {
		let e = await cf();
		customElements.define("expander-card-editor", e);
	}
});
[.../* @__PURE__ */ "allowfullscreen.async.autofocus.autoplay.checked.controls.default.disabled.formnovalidate.indeterminate.inert.ismap.loop.multiple.muted.nomodule.novalidate.open.playsinline.readonly.required.reversed.seamless.selected.webkitdirectory.defer.disablepictureinpicture.disableremoteplayback".split(".")];
var uf = ["touchstart", "touchmove"];
function df(e) {
	return uf.includes(e);
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/elements/events.js
var ff = Symbol("events"), pf = Symbol("propagation stopped at"), mf = /* @__PURE__ */ new Set(), hf = /* @__PURE__ */ new Set();
function gf(e, t, n) {
	(t[ff] ??= {})[e] = n;
}
var _f = /* @__PURE__ */ new Map();
function ep(e) {
	var t = /* @__PURE__ */ new Set(), n = (n) => {
		for (var r = 0; r < n.length; r++) {
			var i = n[r];
			if (!t.has(i)) {
				t.add(i);
				var a = df(i);
				for (let t of [e, document]) {
					var o = _f.get(t);
					o === void 0 && (o = /* @__PURE__ */ new Map(), _f.set(t, o));
					var s = o.get(i);
					s === void 0 ? (t.addEventListener(i, rp, { passive: a }), o.set(i, 1)) : o.set(i, s + 1);
				}
			}
		}
	};
	return n(ue(mf)), hf.add(n), () => {
		for (var r of t) for (let t of [e, document]) {
			var i = _f.get(t), a = i.get(r);
			--a == 0 ? (t.removeEventListener(r, rp), i.delete(r), i.size === 0 && _f.delete(t)) : i.set(r, a);
		}
		hf.delete(n);
	};
}
var tp = null, np = !1;
function rp(e) {
	var t = this, n = e.cancelBubble;
	if (!(n && e[pf] === t)) {
		n || delete e[pf];
		var r = t.ownerDocument, i = e.type, a = e.composedPath?.() || [], o = a[0] || e.target;
		tp = e, np || (np = !0, setTimeout(() => {
			np = !1, tp = null;
		}));
		var s = 0, c = tp === e && e[ff];
		if (c) {
			var l = a.indexOf(c);
			if (l !== -1 && (t === document || t === window)) {
				e[ff] = t;
				return;
			}
			var u = a.indexOf(t);
			if (u === -1) return;
			l <= u && (s = l);
		}
		if ((o = a[s] || e.target) !== t) {
			fe(e, "currentTarget", {
				configurable: !0,
				get() {
					return o || r;
				}
			});
			var d = V, f = H;
			es(null), ts(null);
			try {
				for (var p, m = []; o !== null && o !== t;) {
					try {
						var h = o[ff]?.[i];
						h == null || o.disabled && e.target !== o || h.call(o, e);
					} catch (e) {
						p ? m.push(e) : p = e;
					}
					if (e.cancelBubble) {
						n || (e[pf] = t);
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
				o = null, e[ff] = t, delete e.currentTarget, es(d), ts(f);
			}
		}
	}
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/reconciler.js
var ip = globalThis?.window?.trustedTypes && /* @__PURE__ */ globalThis.window.trustedTypes.createPolicy("svelte-trusted-html", { createHTML: (e) => e });
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/template.js
function ap(e, t) {
	var n = H;
	n.nodes === null && (n.nodes = {
		start: e,
		end: t,
		a: null,
		t: null
	});
}
/*#__NO_SIDE_EFFECTS__*/
function op(e, t) {
	var n = !!(t & 1), r, i = !e.startsWith("<!>");
	return () => {
		if (T) return ap(D, null), D;
		r === void 0 && (r = function(e) {
			var t, n = au("template");
			return nd(n, (t = e.replaceAll("<!>", "<!---->"), ip?.createHTML(t) ?? t)), n.content;
		}(i ? e : "<!>" + e), n || (r = /* @__PURE__ */ J(r)));
		var t = function(e, t) {
			return document.importNode(e, t);
		}(r, !0);
		return n ? ap(/* @__PURE__ */ J(t), fu(t)) : ap(t, t), t;
	};
}
function sp() {
	if (T) return ap(D, null), D;
	var e = ou(), t = su(""), n = hl();
	return mu(e, t), mu(e, n), ap(t, n), e;
}
function cp(e, t) {
	if (T) {
		var n = H;
		n.f & 32768 && n.nodes.end !== null || (n.nodes.end = D), ie();
	} else e !== null && hu(e, t);
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/blocks/boundary.js
var lp = a | s, up = class {
	parent;
	is_pending = !1;
	transform_error;
	#e;
	#t = T ? D : null;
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
			var t = H;
			t.b = this, t.f |= 128, n(e);
		}, this.parent = H.b, this.transform_error = r ?? this.parent?.transform_error ?? ((e) => e), this.#i = ha(() => {
			if (T) {
				let e = k(this.#t);
				if (ie(), e.startsWith("[?")) {
					let t = JSON.parse(e.slice(2));
					this.#d(t);
				} else this.#u();
			} else this.#m();
		}, lp), T && (this.#e = D);
	}
	#u() {
		var e = T;
		try {
			this.#a = ga(() => this.#r(this.#e));
		} catch (t) {
			e && E(!0), this.error(t);
		}
	}
	#d(e) {
		let t = this.#n.failed, { reset: n, invoke_onerror: r } = this.#f(e);
		gt(r), t && (this.#s = ga(() => {
			t(this.#e, () => e, () => n);
		}));
	}
	#f(e) {
		var t = !1, n = !1;
		let r = () => {
			this.#p() || (t ? te() : (t = !0, n && ct(), this.#s !== null && ao(this.#s, () => {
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
					it(e, this.#i && this.#i.parent);
				}
			}
		};
	}
	#p() {
		return !!(this.#i.f & 33570816);
	}
	#m() {
		try {
			this.local_pending_count = 0, this.#a = ga(() => {
				this.#r(this.#e);
			}), oi.ensure();
		} catch (e) {
			this.error(e);
		}
	}
	defer_effect(e) {
		this.#l.push(e);
	}
	#h(e) {
		var t = H, n = V, r = j;
		ts(this.#i), es(this.#i), lt(this.#i.ctx);
		try {
			return oi.ensure().with_view(e);
		} finally {
			ts(t), es(n), lt(r);
		}
	}
	is_ready(e) {
		return e.is_boundary_ready(this.#a);
	}
	reveal() {
		if (this.is_pending = !1, this.#o && ao(this.#o, () => {
			this.#o = null;
		}), this.#c) try {
			hu(this.#e, this.#c), this.#c = null;
		} finally {}
	}
	queue_effects(t) {
		for (let n of this.#l) M(n, e), t.push(n);
		this.#l.length = 0;
	}
	update_effect_pending(e) {}
	error(e) {
		throw e;
	}
};
function dp(e, t) {
	return pp(e, t);
}
function fp(e, t) {
	t.intro = t.intro ?? !1;
	let n = t.target, r = T, i = D;
	try {
		for (var a = /* @__PURE__ */ J(n); a && (uu(a) !== 8 || _u(a) !== "[");) a = /* @__PURE__ */ gl(a);
		if (!a) throw x;
		E(!0), O(a);
		let r = pp(e, {
			...t,
			anchor: a
		});
		return E(!1), r;
	} catch (r) {
		if (r instanceof Error && r.message.split("\n").some((e) => e.startsWith("https://svelte.dev/e/"))) throw r;
		return r !== x && console.warn("Failed to hydrate: ", r), t.recover === !1 && ot(), ru(n), E(!1), dp(e, t);
	} finally {
		E(r), O(i);
	}
}
function pp(e, t) {
	var n = ne;
	re(!1);
	try {
		return mp(e, t);
	} finally {
		re(n);
	}
}
function mp(e, { target: t, anchor: n, props: r = {}, events: i, context: a, intro: o = !0, transformError: s, renderer: c }) {
	var l = void 0, u = da(() => {
		var o = n ?? mu(t, hl());
		new up(o, { pending: () => {} }, (t) => {
			ut({});
			var n = j;
			if (a && (n.c = a), i && (r.$$events = i), T && ap(t, null), l = e(t, r) || ft(), T && (H.nodes.end = D, D === null || uu(D) !== 8 || _u(D) !== "]")) throw w(), x;
			dt();
		}, s);
		var u = c ? null : ep(t);
		return () => {
			if (u?.(), o !== n) {
				var e = pu(o);
				e && function(e, t) {
					return e.removeChild(t);
				}(e, o);
			}
		};
	});
	return hp.set(l, u), l;
}
var hp = /* @__PURE__ */ new WeakMap();
function gp(e, t) {
	let n = hp.get(e);
	return n ? (hp.delete(e), n(t)) : Promise.resolve();
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/blocks/branches.js
var _p = class {
	anchor;
	#e = /* @__PURE__ */ new Map();
	#t = /* @__PURE__ */ new Map();
	#n = /* @__PURE__ */ new Map();
	#r = /* @__PURE__ */ new Set();
	#i = !0;
	#a = null;
	#o = null;
	constructor(e, t = !0) {
		this.anchor = e, this.#i = t, this.#a = nn;
	}
	#s(t, n) {
		if (this.#e.has(n)) {
			if (t && n.is_skipped(t)) M(t, e), this.#c(n);
			else try {
				var r = this.#e.get(n), i = this.#t.get(r);
				if (i) so(i), this.#r.delete(r);
				else {
					var a = this.#n.get(r);
					a && (this.#t.set(r, a.effect), this.#n.delete(r), gu(fu(a.fragment)), hu(this.anchor, a.fragment), i = a.effect, i.f &= ~c, so(i));
				}
				this.#c(n);
				for (let [e, t] of this.#t) {
					if (e === r || this.#r.has(e)) continue;
					let n = () => {
						if (Array.from(this.#e.values()).includes(e)) {
							var n = ou();
							lo(t, n), t.f |= c, so(t), mu(n, hl()), this.#n.set(e, {
								effect: t,
								fragment: n
							});
						} else B(t);
						this.#r.delete(e), this.#t.delete(e);
					};
					this.#i || !i ? (this.#r.add(e), ao(t, n, !1)) : n();
				}
			} finally {}
		}
	}
	#c = (e) => {
		for (let t of this.#e.keys()) t !== e && t.linked || this.#e.delete(t);
		let t = Array.from(this.#e.values());
		for (let [e, n] of this.#n) t.includes(e) || (B(n.effect), this.#n.delete(e));
	};
	ensure(e, t) {
		var n = F, r = iu();
		if (t && !this.#t.has(e) && !this.#n.has(e)) {
			if (r) {
				var i = ou(), a = hl();
				mu(i, a);
				var o = ga(() => t(a));
				o.f |= c, n.unskip_new_effect(o), this.#n.set(e, {
					effect: o,
					fragment: i
				});
			} else this.#t.set(e, ga(() => t(this.anchor)));
		}
		if (this.#e.set(n, e), T && (this.anchor = D), r) {
			for (let [t, r] of this.#t) t === e ? n.unskip_effect(r) : n.skip_effect(r);
			for (let [t, r] of this.#n) t === e ? n.unskip_effect(r.effect) : n.skip_effect(r.effect);
			this.#o ??= this.#s.bind(this, H), n.oncommit(this.#o), n.ondiscard(this.#c);
		} else if (this.#s(null, n), n !== null && n.has_skipped_branches) {
			var s = this.#t.get(e);
			s !== void 0 && n.unskip_effect(s);
		}
	}
};
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.74.0/node_modules/svelte/src/index-client.js
function em(e) {
	j === null && function(e) {
		throw Error("https://svelte.dev/e/lifecycle_outside_component");
	}({ name: "onMount" }), sa(() => {
		let t = K(e);
		if (typeof t == "function") return t;
	});
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/blocks/if.js
function tm(e, t, n = !1) {
	var r;
	T && (r = D, ie());
	var i = new _p(e);
	function o(e, t) {
		if (T) {
			var n = k(r);
			if (e !== parseInt(n.substring(1))) {
				var a = oe();
				O(a), i.anchor = a, E(!1), i.ensure(e, t), E(!0);
				return;
			}
		}
		i.ensure(e, t);
	}
	ha(() => {
		var e = !1;
		t((t, n = 0) => {
			e = !0, o(n, t);
		}), e || o(-1, null);
	}, n ? a : 0);
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/shared/attributes.js
var nm = /[ \t\n\r\f\v\u00a0\ufeff]+/;
function rm(e, t) {
	for (var n = 0; (n = e.indexOf(t, n)) >= 0;) {
		var r = n + t.length;
		if ((n === 0 || nm.test(e[n - 1])) && (r === e.length || nm.test(e[r]))) {
			if (r === e.length) return e.substring(0, n - 1);
			e = e.substring(0, n) + e.substring(r + 1);
		} else n = r;
	}
	return e;
}
function im(e, t, n) {
	var r = e == null ? "" : "" + e;
	if (t && (r = r ? r + " " + t : t), n) for (var i of Object.keys(n)) n[i] ? r = r ? r + " " + i : i : r.length && (r = rm(r, i));
	return r === "" ? null : r;
}
function am(e, t = !1) {
	var n = t ? " !important;" : ";", r = "";
	for (var i of Object.keys(e)) {
		var a = e[i];
		a != null && a !== "" && (r += " " + i + ": " + a + n);
	}
	return r;
}
function om(e) {
	return e[0] !== "-" || e[1] !== "-" ? e.toLowerCase() : e;
}
function sm(e, t) {
	if (t) {
		var n = "", r, i;
		if (Array.isArray(t) ? (r = t[0], i = t[1]) : r = t, e) {
			e = String(e).trim();
			var a = !1, o = 0, s = [];
			r && s.push(...Object.keys(r).map(om)), i && s.push(...Object.keys(i).map(om));
			var c = 0, l = "", u = null;
			let t = e.length;
			for (var d = 0; d <= t; d++) {
				var f = e[d];
				if (a) a === f && (a = !1);
				else if (f === "/" && e[d + 1] === "*") {
					var p = e.indexOf("*/", d + 2);
					if (p === -1) break;
					l += e.slice(c, d), d = p + 1, c = d + 1;
				} else f === "\"" || f === "'" ? a = f : f === "(" ? o++ : f === ")" ? o-- : o === 0 && (f === ":" && u === null ? u = om((l + e.slice(c, d)).trim()) : (f === ";" || d === t) && (u !== null && !s.includes(u) && (l += e.slice(c, d), n += " " + l.trim() + ";"), c = d + 1, l = "", u = null));
			}
		}
		return r && (n += am(r)), i && (n += am(i, !0)), (n = n.trim()) === "" ? null : n;
	}
	return e == null ? null : String(e);
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/blocks/each.js
function cm(e, t, n) {
	for (var r = [], i = t.length, a, o = 0; o < i; o++) {
		let n = t[o];
		ao(n, () => {
			if (a) {
				if (a.pending.delete(n), a.done.add(n), a.pending.size === 0) {
					var t = e.outrogroups;
					um(e, ue(a.done)), t.delete(a), t.size === 0 && (e.outrogroups = null);
				}
			} else r.push(n);
		}, !1);
	}
	if (r.length === i) {
		var s = n !== null && e.pending.size === 0;
		if (s) {
			var c = n, l = pu(c);
			ru(l), mu(l, c), e.items.clear();
		}
		um(e, t, !s);
	} else {
		a = {
			pending: new Set(t),
			done: new Set(r)
		};
		for (let e of r) a.pending.delete(e);
		(e.outrogroups ??= /* @__PURE__ */ new Set()).add(a);
	}
}
function lm(e) {
	var t = /* @__PURE__ */ new Set();
	for (let n of e.pending.values()) for (let r of n) t.add(e.items.get(r).e);
	return t;
}
function um(e, t, n = !0) {
	for (var r = e.pending.size > 0 ? lm(e) : void 0, i = 0; i < t.length; i++) {
		var a = t[i];
		r?.has(a) ? (a.f |= c, lo(a, ou()), so(a), a !== e.effect.last && (nh(e, a.prev, a.next), nh(e, e.effect.last, a), nh(e, a, null))) : B(t[i], n);
	}
}
function dm(e, t) {
	if (e.outrogroups !== null) {
		for (let n of e.outrogroups) if (n.pending.has(t) || n.done.has(t)) return !0;
	}
	return !1;
}
var fm = /* @__PURE__ */ new WeakMap(), pm = {};
function mm() {
	var e = fm.get(nn ?? pm);
	if (e) return e;
	var t = hl();
	return fm.set(nn ?? pm, t), t;
}
function hm(e, t, n, r, i, a = null) {
	var o = e, s = /* @__PURE__ */ new Map();
	if (t & 4) {
		var l = e;
		o = T ? O(/* @__PURE__ */ J(l)) : mu(l, hl());
	}
	T && ie();
	var u = null, d = /* @__PURE__ */ ln(() => {
		var e = n();
		return se(e) ? e : e == null ? [] : ue(e);
	}), f = /* @__PURE__ */ new Map(), p = 0;
	function m(e) {
		if (!(_.effect.f & 16384)) {
			try {
				if (_.pending.delete(e), p === 1) return;
				var n = G(d);
				_.fallback = u, _m(_, n, o, t, r), u !== null && (n.length === 0 ? u.f & 268435456 ? (u.f ^= c, th(u, null, o)) : so(u) : ao(u, () => {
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
				if (!(t.f & 268435456)) break;
				!(e ??= lm(_)).has(t) && !dm(_, t) && B(t);
			}
			t = n;
		}
	}
	var _ = {
		effect: ha(() => {
			var e = ++p === 1, l = G(d), g = l.length;
			let _ = !1;
			T && k(o) === "[!" != (g === 0) && (o = oe(), O(o), E(!1), _ = !0);
			for (var v = /* @__PURE__ */ new Set(), y = F, b = iu() || !1, x = 0; x < g; x += 1) {
				T && uu(D) === 8 && _u(D) === "]" && (o = D, _ = !0, E(!1));
				var S = l[x], ee = r(S, x), C = e ? null : s.get(ee);
				C ? (C.v && tr(C.v, S), C.i && tr(C.i, x), b && y.unskip_effect(C.e)) : (C = eh(s, e ? o : mm(), S, ee, x, i, t, n), e || (C.e.f |= c), b && y.unskip_new_effect(C.e), s.set(ee, C)), v.add(ee);
			}
			if (g === 0 && a && !u && (e ? u = ga(() => a(o)) : (u = ga(() => a(mm())), u.f |= c, b && y.unskip_new_effect(u))), b && u !== null && (g === 0 ? y.unskip_effect(u) : y.skip_effect(u)), g > v.size && function(e) {
				throw Error("https://svelte.dev/e/each_key_duplicate");
			}({
				a: "",
				b: "",
				value: ""
			}), T && g > 0 && O(oe()), !e || b) {
				if (f.set(y, v), b) {
					if (s.size !== v.size) for (let [e, t] of s) v.has(e) || y.skip_effect(t.e);
					y.oncommit(m), y.ondiscard(h);
				} else if (m(y), y !== null && y.has_skipped_branches) {
					for (let e of v) {
						var w = s.get(e);
						w !== void 0 && y.unskip_effect(w.e);
					}
					g === 0 && u !== null && y.unskip_effect(u);
				}
			}
			_ && E(!0), G(d);
		}),
		flags: t,
		items: s,
		pending: f,
		outrogroups: null,
		fallback: u
	};
	T && (o = D);
}
function gm(e) {
	for (; e !== null && !(e.f & 32);) e = e.next;
	return e;
}
function _m(e, t, n, r, i) {
	var a = !!(r & 8), o = t.length, s = e.items, l = gm(e.effect.first), u, d = null, f, p = [], m = [], h, g, _, v;
	if (a) for (v = 0; v < o; v += 1) h = t[v], g = i(h, v), (_ = s.get(g).e).f & 268435456 || (_.nodes?.a?.measure(), (f ??= /* @__PURE__ */ new Set()).add(_));
	for (v = 0; v < o; v += 1) {
		if (h = t[v], g = i(h, v), _ = s.get(g).e, e.outrogroups !== null) for (let t of e.outrogroups) t.pending.delete(_), t.done.delete(_);
		if (_.f & 8192 && (so(_), a && (_.nodes?.a?.unfix(), (f ??= /* @__PURE__ */ new Set()).delete(_))), _.f & 268435456) {
			if (_.f ^= c, a && _.nodes?.a?.unfix(), _ === l) th(_, null, n), so(_);
			else {
				var y = d ? d.next : l;
				_ === e.effect.last && (e.effect.last = _.prev), _.prev && (_.prev.next = _.next), _.next && (_.next.prev = _.prev), nh(e, d, _), nh(e, _, y), th(_, y, n), so(_), d = _, p = [], m = [], l = gm(d.next);
				continue;
			}
		}
		if (_ !== l) {
			if (u !== void 0 && u.has(_)) {
				if (p.length < m.length) {
					var b = m[0], x;
					d = b.prev;
					var S = p[0], ee = p[p.length - 1];
					for (x = 0; x < p.length; x += 1) th(p[x], b, n);
					for (x = 0; x < m.length; x += 1) u.delete(m[x]);
					nh(e, S.prev, ee.next), nh(e, d, S), nh(e, ee, b), l = b, d = ee, --v, p = [], m = [];
				} else u.delete(_), th(_, l, n), nh(e, _.prev, _.next), nh(e, _, d === null ? e.effect.first : d.next), nh(e, d, _), d = _;
				continue;
			}
			for (p = [], m = []; l !== null && l !== _;) (u ??= /* @__PURE__ */ new Set()).add(l), m.push(l), l = gm(l.next);
			if (l === null) continue;
		}
		_.f & 268435456 || p.push(_), d = _, l = gm(_.next);
	}
	if (e.outrogroups !== null) {
		for (let t of e.outrogroups) t.pending.size === 0 && (um(e, ue(t.done)), e.outrogroups?.delete(t));
		e.outrogroups.size === 0 && (e.outrogroups = null);
	}
	if (l !== null || u !== void 0) {
		var C = [];
		if (u !== void 0) for (_ of u) _.f & 8192 || C.push(_);
		for (; l !== null;) !(l.f & 268443648) && l !== e.fallback && C.push(l), l = gm(l.next);
		var w = C.length;
		if (w > 0) {
			var te = r & 4 && o === 0 ? n : null;
			if (a) {
				for (v = 0; v < w; v += 1) {
					var T = C[v].nodes?.a;
					T?.measure(), T?.capture_size();
				}
				for (v = 0; v < w; v += 1) C[v].nodes?.a?.set_position();
				for (v = 0; v < w; v += 1) C[v].nodes?.a?.set_transform();
			}
			cm(e, C, te);
		}
	}
	a && gt(() => {
		if (f !== void 0) for (_ of f) _.nodes?.a?.apply();
	});
}
function eh(e, t, n, r, i, a, o, s) {
	var c = o & 1 ? o & 16 ? hn(n) : /* @__PURE__ */ gn(n, !1, !1) : null, l = o & 2 ? hn(i) : null;
	return {
		v: c,
		i: l,
		e: ga(() => (a(t, c ?? n, l ?? i, s), () => {
			e.delete(r);
		}))
	};
}
function th(e, t, n) {
	if (e.nodes) for (var r = e.nodes.start, i = e.nodes.end, a = t && !(t.f & 268435456) ? t.nodes.start : n; r !== null;) {
		var o = /* @__PURE__ */ gl(r);
		if (hu(a, r), r === i) return;
		r = o;
	}
}
function nh(e, t, n) {
	t === null ? e.effect.first = n : t.next = n, n === null ? e.effect.last = t : n.prev = t;
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/blocks/html.js
function rh(e, t, n = !1, r = !1, i = !1, a = !1, o) {
	var s = e, c = "";
	if (n) {
		var l = e;
		T && (s = O(/* @__PURE__ */ J(l)));
	}
	ma(() => {
		var e = H;
		if (c === (c = t() ?? "")) T && ie();
		else if (n && !T) e.nodes = null, nd(l, c), c !== "" && ap(/* @__PURE__ */ J(l), fu(l));
		else if (e.nodes !== null && (ro(e.nodes.start, e.nodes.end), e.nodes = null), c !== "") {
			if (T) {
				_u(D);
				for (var a = ie(), o = a; a !== null && (uu(a) !== 8 || _u(a) !== "");) o = a, a = /* @__PURE__ */ gl(a);
				if (a === null) throw w(), x;
				ap(D, o), s = O(a);
			} else {
				var u = au(r ? "svg" : i ? "math" : "template", r ? ee : i ? C : void 0);
				nd(u, c);
				var d = r || i ? u : u.content;
				if (ap(/* @__PURE__ */ J(d), fu(d)), r || i) for (; /* @__PURE__ */ J(d);) hu(s, /* @__PURE__ */ J(d));
				else hu(s, d);
			}
		}
	});
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/css.js
function ih(e, t) {
	fa(() => {
		e = H?.parent?.nodes?.start ?? e;
		var n = e.getRootNode(), r = n.host ? n : n.head ?? n.ownerDocument.head;
		if (!r.querySelector("#" + t.hash)) {
			let e = au("style");
			e.id = t.hash, function(e, t) {
				e.textContent = t;
			}(e, t.code), mu(r, e);
		}
	});
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/elements/class.js
function ah(e, t, n, r, i, a) {
	var o = e[_];
	if (T || o !== n || o === void 0) {
		var s = im(n, r, a);
		T && s === ed(e, "class") || (s == null ? td(e, "class") : t ? e.className = s : cu(e, "class", s)), e[_] = n;
	} else if (a && i !== a) for (var c in a) {
		var l = !!a[c];
		(i == null || l !== !!i[c]) && ad(e, c, l);
	}
	return a;
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/elements/style.js
function oh(e, t = {}, n, r) {
	for (var i in n) {
		var a = n[i];
		t[i] !== a && (n[i] == null ? id(e, i) : rd(e, i, a, r));
	}
}
function sh(e, t, n, r) {
	var i = e[v];
	if (T || i !== t) {
		var a = sm(t, r);
		T && a === ed(e, "style") || (a == null ? td(e, "style") : function(e, t) {
			e.style.cssText = t;
		}(e, a)), e[v] = t;
	} else r && (Array.isArray(r) ? (oh(e, n?.[0], r[0]), oh(e, n?.[1], r[1], "important")) : oh(e, n, r));
	return r;
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/elements/attributes.js
var ch = Symbol("is custom element"), lh = Symbol("is html"), uh = b ? "link" : "LINK";
function dh(e, t, n, r) {
	var i = e, a = i[g] ??= {
		[ch]: du(i).includes("-"),
		[lh]: nn == null && i.namespaceURI === "http://www.w3.org/1999/xhtml"
	};
	if (!(T && (a[t] = ed(e, t), t === "src" || t === "srcset" || t === "href" && du(e) === uh))) {
		var o = a[t];
		o !== (a[t] = n) && (n == null ? td(e, t) : typeof n != "string" && mh(e).has(t) ? e[t] = n : (!T || typeof n != "number" && typeof n != "boolean" || o !== String(n)) && cu(e, t, n));
	}
}
function fh(e, t, n) {
	var r = V, i = H;
	let a = T;
	T && E(!1), es(null), ts(null);
	try {
		t !== "style" && (ph.has(ed(e, "is") || du(e)) || !customElements || customElements.get(ed(e, "is") || du(e).toLowerCase()) ? mh(e).has(t) : n && typeof n == "object") ? e[t] = n : dh(e, t, n == null ? n : String(n));
	} finally {
		es(r), ts(i), a && E(!0);
	}
}
var ph = /* @__PURE__ */ new Map();
function mh(e) {
	var t = ed(e, "is"), n = t || du(e), r = ph.get(n);
	if (r) return r;
	r = /* @__PURE__ */ new Set(), customElements && (t || n.includes("-")) && !customElements.get(t || n.toLowerCase()) || ph.set(n, r);
	for (var i, a = e, o = Element.prototype; o !== a;) {
		for (var s in i = pe(a)) i[s].set && s !== "innerHTML" && s !== "textContent" && s !== "innerText" && r.add(s);
		a = ge(a);
	}
	return r;
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/dom/elements/bindings/this.js
function hh(e, t) {
	return e === t || e?.[p] === t;
}
function gh(e = ft(), t, n, r) {
	var i = j.r, a = H;
	return fa(() => {
		var o, s;
		return pa(() => {
			o = s, s = r?.() || [], K(() => {
				hh(n(...s), e) || (t(e, ...s), o && hh(n(...o), e) && t(null, ...o));
			});
		}), () => {
			let r = a;
			for (; r !== i && r.parent !== null && r.parent.f & 33554432;) r = r.parent;
			let o = () => {
				s && hh(n(...s), e) && t(null, ...s);
			}, c = r.teardown;
			r.teardown = () => {
				o(), c?.();
			};
		};
	}), e;
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/reactivity/store.js
var _h = !1;
function eg(e) {
	var t = _h;
	try {
		return _h = !1, [e(), _h];
	} finally {
		_h = t;
	}
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.74.0/node_modules/svelte/src/internal/client/reactivity/props.js
function tg(e, t, n, r) {
	var i = !!(n & 8), a = !!(n & 16), o = r, s = !0, c = void 0, l = () => a ? (c ??= /* @__PURE__ */ sn(r), G(c)) : (s && (s = !1, o = a ? K(r) : r), o);
	let u;
	if (i) {
		var d = p in e || h in e;
		u = A(e, t)?.set ?? (d && t in e ? (n) => e[t] = n : void 0);
	}
	var f, m = !1;
	i ? [f, m] = eg(() => e[t]) : f = e[t], f === void 0 && r !== void 0 && (f = l(), u && (function(e) {
		throw Error("https://svelte.dev/e/props_invalid_value");
	}({ key: t }), u(f)));
	var g = () => {
		var n = e[t];
		return n === void 0 ? l() : (s = !0, n);
	};
	if (!(n & 4)) return g;
	if (u) {
		var _ = e.$$legacy;
		return (function(e, t) {
			return arguments.length > 0 ? ((!t || _ || m) && u(t ? g() : e), e) : g();
		});
	}
	var v = (n & 1 ? sn : ln)(g);
	i && G(v);
	var y = H;
	return (function(e, t) {
		if (arguments.length > 0) {
			let n = t ? G(v) : i ? q(e) : e;
			return P(v, n), o !== void 0 && (o = n), e;
		}
		return y.f & 16384 ? v.v : G(v);
	});
}
// node_modules/.pnpm/svelte@5.63.0_@typescript-eslint+types@8.74.0/node_modules/svelte/src/legacy/legacy-client.js
function ng(e) {
	return new rg(e);
}
var rg = class {
	#e;
	#t;
	constructor(e) {
		var t = /* @__PURE__ */ new Map(), n = (e, n) => {
			var r = /* @__PURE__ */ gn(n, !1, !1);
			return t.set(e, r), r;
		};
		let r = new Proxy({
			...e.props || {},
			$$events: {}
		}, {
			get(e, r) {
				return G(t.get(r) ?? n(r, Reflect.get(e, r)));
			},
			has(e, r) {
				return r === h || (G(t.get(r) ?? n(r, Reflect.get(e, r))), Reflect.has(e, r));
			},
			set(e, r, i) {
				return P(t.get(r) ?? n(r, i), i), Reflect.set(e, r, i);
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
		this.#t = e.hydrate ? fp(e.component, i) : dp(e.component, i), e?.props?.$$host && e.sync !== !1 || z(), this.#e = r.$$events;
		for (let e of Object.keys(this.#t)) e !== "$set" && e !== "$destroy" && e !== "$on" && fe(this, e, {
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
			gp(this.#t);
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
}, ig;
typeof HTMLElement == "function" && (ig = class extends HTMLElement {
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
					let n = au("slot");
					e !== "default" && (n.name = e), cp(t, n);
				};
			}
			let t = {}, n = og(this);
			for (let r of this.$$s) r in n && (r === "default" && !this.$$d.children ? (this.$$d.children = e(r), t.default = !0) : t[r] = e(r));
			for (let e of this.attributes) {
				let t = this.$$g_p(e.name);
				t in this.$$d || (this.$$d[t] = ag(t, e.value, this.$$p_d, "toProp"));
			}
			for (let e in this.$$p_d) !(e in this.$$d) && this[e] !== void 0 && (this.$$d[e] = this[e], delete this[e]);
			this.$$c = ng({
				component: this.$$ctor,
				target: this.$$shadowRoot || this,
				props: {
					...this.$$d,
					$$slots: t,
					$$host: this
				}
			}), this.$$me = ua(() => {
				pa(() => {
					this.$$r = !0;
					for (let e of de(this.$$c)) {
						if (!this.$$p_d[e]?.reflect) continue;
						this.$$d[e] = this.$$c[e];
						let t = ag(e, this.$$d[e], this.$$p_d, "toAttribute");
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
		this.$$r || (e = this.$$g_p(e), this.$$d[e] = ag(e, n, this.$$p_d, "toProp"), this.$$c?.$set({ [e]: this.$$d[e] }));
	}
	disconnectedCallback() {
		this.$$cn = !1, Promise.resolve().then(() => {
			!this.$$cn && this.$$c && (this.$$c.$destroy(), this.$$me(), this.$$c = void 0);
		});
	}
	$$g_p(e) {
		return de(this.$$p_d).find((t) => this.$$p_d[t].attribute === e || !this.$$p_d[t].attribute && t.toLowerCase() === e) || e;
	}
});
function ag(e, t, n, r) {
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
function og(e) {
	let t = {};
	return e.childNodes.forEach((e) => {
		t[e.slot || "default"] = !0;
	}), t;
}
function sg(e, t, n, r, i, a) {
	let o = class extends ig {
		constructor() {
			super(e, n, i), this.$$p_d = t;
		}
		static get observedAttributes() {
			return de(t).map((e) => (t[e].attribute || e).toLowerCase());
		}
	};
	return de(t).forEach((e) => {
		fe(o.prototype, e, {
			get() {
				return this.$$c && e in this.$$c ? this.$$c[e] : this.$$d[e];
			},
			set(n) {
				n = ag(e, n, t), this.$$d[e] = n;
				var r = this.$$c;
				r && (A(r, e)?.get ? r[e] = n : r.$set({ [e]: n }));
			}
		});
	}), r.forEach((e) => {
		fe(o.prototype, e, { get() {
			return this.$$c?.[e];
		} });
	}), a && (o = a(o)), e.element = o, o;
}
// src/helpers/promise-timeout.ts
var cg = class e extends Error {
	constructor(t, ...n) {
		super(...n), Error.captureStackTrace && Error.captureStackTrace(this, e), this.name = "TimeoutError", this.timeout = t, this.message = `Timed out in ${t} ms.`;
	}
}, lg = (e, t) => {
	let n = new Promise((t, n) => {
		setTimeout(() => {
			n(new cg(e));
		}, e);
	});
	return Promise.race([t, n]);
}, ug = (e) => {
	if (typeof e.getCardSize == "function") try {
		return lg(500, e.getCardSize()).catch(() => 1);
	} catch {
		return 1;
	}
	return customElements.get(e.localName) ? 1 : customElements.whenDefined(e.localName).then(() => ug(e));
}, dg = /* @__PURE__ */ op("<span class=\"loading svelte-lv9s7p\">Loading...</span>"), fg = /* @__PURE__ */ op("<div><!></div>"), pg = {
	hash: "svelte-lv9s7p",
	code: ".loading.svelte-lv9s7p {padding:1em;display:block;}.animation.svelte-lv9s7p {hui-card {display:flex;flex-direction:column;}}.outer-container.animation.svelte-lv9s7p {transition:margin-bottom 0.35s ease;}.outer-container.animation.open.svelte-lv9s7p,\n  .outer-container.animation.opening.svelte-lv9s7p {margin-bottom:inherit;}.outer-container.animation.close.svelte-lv9s7p,\n  .outer-container.animation.closing.svelte-lv9s7p {margin-bottom:var(--expander-animation-height, -100%);}.outer-container.animation.opening.svelte-lv9s7p {\n    animation: svelte-lv9s7p-fadeInOpacity 0.5s forwards ease;\n    -webkit-animation: svelte-lv9s7p-fadeInOpacity 0.5s forwards ease;}.outer-container.animation.closing.svelte-lv9s7p {\n      animation: svelte-lv9s7p-fadeOutOpacity 0.5s forwards ease;\n      -webkit-animation: svelte-lv9s7p-fadeOutOpacity 0.5s forwards ease;}.outer-container.svelte-lv9s7p > hui-card {margin-top:var(--child-card-margin-top, 0px);}\n  @keyframes svelte-lv9s7p-fadeInOpacity {\n      0% {\n          opacity: 0;\n      }\n      100% {\n          opacity: 1;\n      }\n  }\n  @-webkit-keyframes svelte-lv9s7p-fadeInOpacity {\n      0% {\n          opacity: 0;\n      }\n      100% {\n          opacity: 1;\n      }\n  }\n    @keyframes svelte-lv9s7p-fadeOutOpacity {\n      0% {\n          opacity: 1;\n      }\n      100% {\n          opacity: 0;\n      }\n  }\n  @-webkit-keyframes svelte-lv9s7p-fadeOutOpacity {\n      0% {\n          opacity: 1;\n      }\n      100% {\n          opacity: 0;\n      }\n  }"
};
function mg(e, t) {
	ut(t, !0), ih(e, pg);
	let n = tg(t, "config", 7), r = tg(t, "hass", 7), i = tg(t, "preview", 7), a = tg(t, "marginTop", 7, "0px"), o = tg(t, "open", 7), s = tg(t, "animation", 7, !0), c = tg(t, "animationState", 7), l = tg(t, "clearCardCss", 7, !1), u = null, d = /* @__PURE__ */ N(null), f = /* @__PURE__ */ N(!0), p = /* @__PURE__ */ N(0), m = K(() => JSON.parse(JSON.stringify(n())));
	sa(() => {
		G(d) && (G(d).hass = r());
	}), sa(() => {
		G(d) && i() !== void 0 && (G(d).preview = i());
	}), sa(() => {
		G(d) && (m.disabled = !o(), G(d)._element?.dispatchEvent(new CustomEvent("card-visibility-changed", {
			detail: { value: o() },
			bubbles: !0,
			composed: !1
		})));
	}), em(async () => {
		let e = document.createElement("hui-card");
		e.hass = r(), e.preview = i(), m.disabled = !o(), e.config = m, e.load(), u?.appendChild(e), P(d, e, !0), P(f, !1), G(d).addEventListener("ll-upgrade", (e) => {
			e.stopPropagation(), G(d)?._element && r() && (G(d)._element.hass = r());
		}, { capture: !0 }), l() && (e.style.setProperty("--ha-card-background", "transparent"), e.style.setProperty("--ha-card-box-shadow", "none"), e.style.setProperty("--ha-card-border-color", "transparent"), e.style.setProperty("--ha-card-border-width", "0px"), e.style.setProperty("--ha-card-backdrop-filter", "none")), s() && (P(p, await ug(e) * 56), u && P(p, G(p) + (window.getComputedStyle(u).marginTop ? parseFloat(window.getComputedStyle(u).marginTop) : 0)), new ResizeObserver((e) => {
			for (let t of e) if (t.contentBoxSize) {
				let e = Array.isArray(t.contentBoxSize) ? t.contentBoxSize[0] : t.contentBoxSize;
				e.blockSize && (P(p, e.blockSize, !0), G(d) && P(p, G(p) + (window.getComputedStyle(G(d)).marginTop ? parseFloat(window.getComputedStyle(G(d)).marginTop) : 0)));
			} else t.contentRect && (P(p, t.contentRect.height, !0), G(d) && P(p, G(p) + (window.getComputedStyle(G(d)).marginTop ? parseFloat(window.getComputedStyle(G(d)).marginTop) : 0)));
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
	}, g = fg(), _ = _l(g), v = (e) => {
		cp(e, dg());
	};
	return tm(_, (e) => {
		G(f) && e(v);
	}), ae(g), gh(g, (e) => u = e, () => u), ma(() => {
		ah(g, 1, `outer-container${o() ? " open" : " close"}${s() ? " animation " + c() : ""}`, "svelte-lv9s7p"), sh(g, `--child-card-margin-top: ${(o() ? a() : "0px") ?? ""};${G(p) ? ` --expander-animation-height: -${G(p)}px;` : ""}`);
	}), cp(e, g), dt(h);
}
customElements.define("expander-sub-card", sg(mg, {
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
var hg = (e, t) => {
	e.dispatchEvent?.(new CustomEvent("haptic", {
		detail: t,
		bubbles: !0,
		composed: !0
	}));
}, gg = 10, _g = 10, e_ = (e, t, n = {}) => {
	let { retries: r = gg, delay: i = _g, shouldReject: a = !0, signal: o } = n, s = n.rejectMessage ?? "Could not get the result after {{ retries }} retries";
	return new Promise((n, c) => {
		let l = 0, u = () => {
			let o = e();
			t(o) ? n(o) : ++l < r ? setTimeout(u, i) : a ? c(Error(s.replace(/\{\{\s*retries\s*\}\}/g, `${r}`))) : n(o);
		};
		o?.throwIfAborted(), o?.addEventListener("abort", () => {
			c(o.reason);
		}, { once: !0 }), u();
	});
}, t_ = "[home-assistant-javascript-templates]", n_ = /^(?!ref\.)([a-z_]+)\.(\w+)$/, r_, i_, a_, o_;
(function(e) {
	e.UNKNOWN = "unknown", e.UNAVAILABLE = "unavailable";
})(r_ ||= {}), function(e) {
	e.AREA_ID = "area_id", e.NAME = "name";
}(i_ ||= {}), function(e) {
	e.PANEL_URL = "panel_url", e.LANG = "lang";
}(a_ ||= {}), function(e) {
	e.LOCATION_CHANGED = "location-changed", e.TRANSLATIONS_UPDATED = "translations-updated", e.POPSTATE = "popstate", e.SUBSCRIBE_ENTITIES = "subscribe_entities";
}(o_ ||= {});
var s_ = "refs", c_ = (e) => e.reduce((e, t) => {
	let [n, r] = t;
	return e[n.replace(n_, "$2")] = r, e;
}, {}), l_ = (e) => e.includes("."), u_ = "ref", d_ = "value", f_ = "toJSON", p_ = (e) => `${u_}.${e}`;
function m_(e, t, n) {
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
			if (l_(t)) return f(t), m(e.hass.states[t], n);
			throw SyntaxError(`${t_}: states method cannot be used with a domain, use it as an object instead.`);
		}, { get(t, n) {
			if (l_(n)) return f(n), h(e.hass.states[n]);
			let r = Object.entries(e.hass.states).filter(([e]) => e.startsWith(n));
			return r.length || u(n), new Proxy(c_(r), { get: (e, t) => (f(`${n}.${t}`), h(e[t])) });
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
			return this.states(e) ? !(this.is_state(e, r_.UNKNOWN) || this.is_state(e, r_.UNAVAILABLE)) : (l(e), !1);
		},
		entities: new Proxy((t) => {
			if (t === void 0) return e.hass.entities;
			if (l_(t)) return f(t), e.hass.entities[t];
			let n = a().filter(([e]) => e.startsWith(t));
			return n.length || u(t), new Proxy(c_(n), { get: (e, n) => (f(`${t}.${n}`), e[n]) });
		}, { get: (e, t) => e(t) }),
		entity_prop(t, n) {
			return f(t), e.hass.entities[t]?.[n];
		},
		is_entity_prop(e, t, n) {
			return this.entity_prop(e, t) === n;
		},
		devices: new Proxy((t) => {
			if (t === void 0) return e.hass.devices;
			if (l_(t)) throw SyntaxError(`${t_}: devices method cannot be used with an entity id, you should use a device id instead.`);
			return e.hass.devices[t];
		}, { get(t, n) {
			if (l_(n)) throw SyntaxError(`${t_}: devices cannot be accesed using an entity id, you should use a device id instead.`);
			return e.hass.devices[n];
		} }),
		device_attr(t, n) {
			if (l_(t)) {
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
			return l_(t) ? (f(t), e.hass.entities[t]?.device_id) : i().find((e) => e[1].name === t)?.[0];
		},
		device_name(t) {
			if (l_(t)) {
				f(t);
				let n = e.hass.entities[t]?.device_id;
				return e.hass.devices[n]?.name ?? void 0;
			}
			return e.hass.devices[t]?.name ?? void 0;
		},
		areas: () => r().map(([, e]) => e.area_id),
		area_id(t) {
			if (t in e.hass.devices) return this.device_attr(t, i_.AREA_ID);
			let n = e.hass.entities[t]?.device_id;
			return n ? this.device_attr(n, i_.AREA_ID) : r().find(([, e]) => e.name === t)?.[1]?.area_id;
		},
		area_name(t) {
			let n;
			t in e.hass.devices && (n = this.device_attr(t, i_.AREA_ID));
			let i = e.hass.entities[t]?.device_id;
			return i && (n = this.device_attr(i, i_.AREA_ID)), r().find(([, e]) => e.area_id === t || e.area_id === n)?.[1]?.name;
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
			let r = p_(t);
			if (s.has(t)) return s.get(t);
			let i = new Proxy({
				[d_]: n,
				[f_]() {
					return this[d_];
				}
			}, {
				get(e, t, n) {
					if (t === d_ || t === f_) return p(r), Reflect.get(e, t, n);
					d(`${t} is not a valid ${u_} property. A ${u_} only exposes a "${d_}" property`);
				},
				set: (t, n, i) => n === d_ ? (t[d_] = i, e({ c: { [r]: {} } }), !0) : (d(`property "${n}" cannot be set in a ${u_}`), !1)
			});
			return s.set(t, i), i;
		},
		unref(e, t) {
			let n = p_(t);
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
			switch (Object.values(a_).includes(r) && p(r), r) {
				case a_.PANEL_URL: return window.location.pathname;
				case a_.LANG: return e.hass.language;
			}
			n && console.warn(`clientSideProxy should only be used to access these variables: ${Object.values(a_).join(", ")}`);
		} })
	};
}
function h_(e, t, n, r) {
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
var g_ = class {
	constructor(e) {
		this._clientSideEntities = Object.values(a_), this._updateSubscriptionsTimeoutTimer = void 0, this._updateSubscriptionsTimeoutDelay = 1, this._callback = e, this._subscriptions = /* @__PURE__ */ new Map(), this._panelUrlCallbackBinded = this._panelUrlCallback.bind(this), this._langCallbackBinded = this._langCallback.bind(this);
	}
	_buildSubscribeEntityEvent(e) {
		return { c: { [e]: {} } };
	}
	_isHomeAssistantEntity(e) {
		return n_.test(e);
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
		this._callback(this._buildSubscribeEntityEvent(a_.PANEL_URL));
	}
	_langCallback() {
		this._callback(this._buildSubscribeEntityEvent(a_.LANG));
	}
	_updateWebSocketSubscription(e) {
		let t = () => h_(this, void 0, void 0, function* () {
			try {
				if (e.length > 0) return yield (yield window.hassConnection).conn.subscribeMessage((e) => this._callback(e), {
					type: o_.SUBSCRIBE_ENTITIES,
					entity_ids: e
				});
			} catch (e) {
				console.error(`${t_}: ${e}`);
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
		e.includes(a_.PANEL_URL) ? (window.addEventListener(o_.LOCATION_CHANGED, this._panelUrlCallbackBinded), window.addEventListener(o_.POPSTATE, this._panelUrlCallbackBinded)) : (window.removeEventListener(o_.LOCATION_CHANGED, this._panelUrlCallbackBinded), window.removeEventListener(o_.POPSTATE, this._panelUrlCallbackBinded)), e.includes(a_.LANG) ? window.addEventListener(o_.TRANSLATIONS_UPDATED, this._langCallbackBinded) : window.removeEventListener(o_.TRANSLATIONS_UPDATED, this._langCallbackBinded);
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
}, __ = class {
	constructor(e, t) {
		let { throwErrors: n = !1, throwWarnings: r = !0, variables: i = {}, refs: a = {}, refsVariableName: o = s_, autoReturn: s = !0 } = t;
		this._templateSubscriber = new g_(this._entityWatchCallback.bind(this)), this._throwErrors = n, this._throwWarnings = r, this._variables = i, this._refsVariableName = o, this._autoReturn = s, this._clientSideEntitiesRegExp = RegExp(`(^|[ \\?(+:\\{\\[><,])(${Object.values(a_).join("|")})($|[ \\?)+:\\}\\]><.,])`, "gm"), this._scopped = m_(e, n, r), this.refs = a;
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
}, e1 = class {
	constructor(e, t = {}) {
		this._renderer = e_(() => e.hass, (e) => !!(e && e.areas && e.devices && e.entities && e.states && e.user), {
			retries: 100,
			delay: 50,
			rejectMessage: "The provided element doesn't contain a proper or initialised hass object"
		}).then(() => new __(e, t));
	}
	getRenderer() {
		return this._renderer;
	}
};
// src/helpers/templates.ts
function t1(e = {}, t = {}) {
	return new e1(document.querySelector("home-assistant"), {
		autoReturn: !1,
		variables: e,
		refs: t,
		refsVariableName: "variables"
	}).getRenderer();
}
function n1(e) {
	return !e || typeof e != "string" ? !1 : String(e).trim().startsWith("[[[") && String(e).trim().endsWith("]]]");
}
function r1(e, t, n, r = {}) {
	if (!n1(n)) throw Error("Not a valid JS template");
	return n = String(n).trim().slice(3, -3), e.then((e) => e.trackTemplate(n, t, { variables: r }));
}
function i1(e, t, n) {
	e.then((e) => {
		e.refs[t] = n;
	});
}
function a1(e, t) {
	e.then((e) => {
		let n = t.detail;
		Object.keys(n).forEach((t) => {
			let r = n[t].property, i = n[t].value, a = `${t}_${r}`;
			e.refs[a] = i;
		});
	});
}
// node_modules/.pnpm/shadow-dom-selector@6.2.4_get-promisable-result@2.1.1/node_modules/shadow-dom-selector/dist/esm/index.js
function o1(e, t, n, r) {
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
var s1 = "$", c1 = ":host", l1 = "invalid selector", u1 = 10, d1 = 10, f1 = !1, p1 = "Wrong parameters have been provided.", m1 = () => `You can not select a shadowRoot (${s1}) of the document.`, h1 = () => `You can not select a shadowRoot (${s1}) of a shadowRoot.`, g1 = (e) => typeof e == "string", _1 = (e) => !!e && (e instanceof Document || e instanceof Element || e instanceof ShadowRoot), e0 = (e) => {
	return t = e, Object.prototype.toString.call(t) === "[object Object]" && (Object.keys(e).length === 0 || [
		"retries",
		"delay",
		"shouldReject"
	].some((t) => t in e));
	var t;
}, t0 = (e, t, n) => {
	if (g1(e)) return e0(t) ? [
		document,
		e,
		t.retries ?? u1,
		t.delay ?? d1,
		t.shouldReject ?? f1
	] : [
		document,
		e,
		u1,
		d1,
		f1
	];
	if (_1(e) && g1(t)) return e0(n) ? [
		e,
		t,
		n.retries ?? u1,
		n.delay ?? d1,
		n.shouldReject ?? f1
	] : [
		e,
		t,
		u1,
		d1,
		f1
	];
	throw TypeError(p1);
};
function n0(e, t) {
	return e.split(",").map((e) => e.trim()).map((e) => t(e.split(s1).map((e) => e.trim())));
}
function r0(e, t) {
	return `${e} cannot be used with a selector ending in a shadowRoot (${s1}).${t ? ` If you want to select a shadowRoot, use ${t} instead.` : ""}`;
}
function i0(e) {
	return e instanceof Promise ? e : Promise.resolve(e);
}
function a0(e, t) {
	let n = null, r = e.length;
	for (let i = 0; i < r; i++) {
		if (i === 0) {
			if (e[i].length) n = t.querySelector(e[i]);
			else {
				if (t instanceof Document) throw SyntaxError(m1());
				if (t instanceof ShadowRoot) throw SyntaxError(h1());
				n = t.shadowRoot?.querySelector(e[++i]) || null;
			}
		} else n = n.shadowRoot?.querySelector(`${c1} ${e[i]}`) || null;
		if (n === null) return null;
	}
	return n;
}
function o0(e, t) {
	let n = [...e], r = n.pop();
	return n.length ? (a0(n, t)?.shadowRoot)?.querySelectorAll(`${c1} ${r}`) || null : t.querySelectorAll(r);
}
function s0(e, t) {
	if (e.length === 1 && !e[0].length) {
		if (t instanceof Document) throw SyntaxError(m1());
		if (t instanceof ShadowRoot) throw SyntaxError(h1());
		return t.shadowRoot;
	}
	return a0(e, t)?.shadowRoot || null;
}
function c0(e, t, n = "querySelector", r = "shadowRootQuerySelector") {
	let i = n0(t, (e) => {
		if (!e[e.length - 1].length) throw SyntaxError(r0(n, r));
		return e;
	}), a = i.length;
	for (let t = 0; t < a; t++) {
		let n = a0(i[t], e);
		if (n) return n;
	}
	return null;
}
function l0(e, t, n = "querySelectorAll") {
	let r = n0(t, (e) => {
		if (!e[e.length - 1].length) throw SyntaxError(r0(n));
		return e;
	}), i = r.length;
	for (let t = 0; t < i; t++) {
		let n = o0(r[t], e);
		if (n?.length) return n;
	}
	return document.querySelectorAll(l1);
}
function u0(e, t, n = "shadowRootQuerySelector", r = "querySelector") {
	let i = n0(t, (e) => {
		if (e.pop().length) throw SyntaxError(function(e, t) {
			return `${e} must be used with a selector ending in a shadowRoot (${s1}). If you don't want to select a shadowRoot, use ${t} instead.`;
		}(n, r));
		return e;
	}), a = i.length;
	for (let t = 0; t < a; t++) {
		let n = s0(i[t], e);
		if (n) return n;
	}
	return null;
}
var d0 = (e, t) => {
	let n = e.querySelectorAll(t);
	if (n.length) return n;
	if (e instanceof Element && e.shadowRoot) {
		let n = d0(e.shadowRoot, t);
		if (n.length) return n;
	}
	let r = Array.from(e.querySelectorAll("*"));
	for (let e of r) {
		let n = d0(e, t);
		if (n.length) return n;
	}
	return document.querySelectorAll(l1);
}, f0 = (e, t, n, r, i) => e_(() => d0(e, t), (e) => !!e.length, {
	retries: n,
	delay: r,
	shouldReject: i
});
function p0(e, t, n) {
	return o1(this, void 0, void 0, function* () {
		return yield function(e, t, n, r, i) {
			return o1(this, void 0, void 0, function* () {
				return e_(() => c0(e, t, "asyncQuerySelector", "asyncShadowRootQuerySelector"), (e) => !!e, {
					retries: n,
					delay: r,
					shouldReject: i
				});
			});
		}(...t0(e, t, n));
	});
}
function m0(e, t, n) {
	return o1(this, void 0, void 0, function* () {
		return function(e, t, n, r, i) {
			return o1(this, void 0, void 0, function* () {
				return e_(() => l0(e, t, "asyncQuerySelectorAll"), (e) => !!e.length, {
					retries: n,
					delay: r,
					shouldReject: i
				});
			});
		}(...t0(e, t, n));
	});
}
function h0(e, t, n) {
	return o1(this, void 0, void 0, function* () {
		return function(e, t, n, r, i) {
			return o1(this, void 0, void 0, function* () {
				return e_(() => u0(e, t, "asyncShadowRootQuerySelector", "asyncQuerySelector"), (e) => !!e, {
					retries: n,
					delay: r,
					shouldReject: i
				});
			});
		}(...t0(e, t, n));
	});
}
var g0 = class e {
	constructor(e, t) {
		e instanceof Node || e instanceof Promise ? (this._element = e, this._asyncParams = Object.assign({
			retries: u1,
			delay: d1,
			shouldReject: f1
		}, t || {})) : (this._element = document, this._asyncParams = Object.assign({
			retries: u1,
			delay: d1,
			shouldReject: f1
		}, e || {}));
	}
	get element() {
		return i0(this._element).then((e) => {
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
		let t = i0(this._element).then((e) => {
			if (e instanceof Document || e instanceof ShadowRoot || e === null || e instanceof NodeList && e.length === 0) {
				if (!this._asyncParams.shouldReject) return null;
				throw SyntaxError("The \"$\" method can only be called in an element with a ShadowRoot.");
			}
			return e instanceof NodeList ? h0(e[0], s1, this._asyncParams) : h0(e, s1, this._asyncParams);
		});
		return new e(t, this._asyncParams);
	}
	get all() {
		return i0(this._element).then((e) => {
			if (e instanceof NodeList) {
				if (e.length === 0 && this._asyncParams.shouldReject) throw SyntaxError("The \"all\" method can only be called in a valid element.");
				return e;
			}
			if (!this._asyncParams.shouldReject) return document.querySelectorAll(l1);
			throw SyntaxError("The \"all\" method can only be called in a NodeList element.");
		});
	}
	get asyncParams() {
		return this._asyncParams;
	}
	eq(e) {
		return o1(this, void 0, void 0, function* () {
			return i0(this._element).then((t) => {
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
		let n = i0(this._element).then((e) => {
			if (e === null || e instanceof NodeList && e.length === 0) {
				if (!this._asyncParams.shouldReject) return null;
				throw SyntaxError("The \"query\" method can only be called from a defined element.");
			}
			return e instanceof NodeList ? m0(e[0], t, this._asyncParams) : m0(e, t, this._asyncParams);
		});
		return new e(n, this._asyncParams);
	}
	deepQuery(t) {
		let n = i0(this._element).then((e) => {
			if (e === null || e instanceof NodeList && e.length === 0) {
				if (!this._asyncParams.shouldReject) return null;
				throw SyntaxError("The \"deepQuery\" method can only be called from a defined element.");
			}
			return e instanceof NodeList ? Promise.race(Array.from(e).map((e) => f0(e, t, this._asyncParams.retries, this._asyncParams.delay, this._asyncParams.shouldReject))) : f0(e, t, this._asyncParams.retries, this._asyncParams.delay, this._asyncParams.shouldReject);
		});
		return new e(n, this._asyncParams);
	}
};
// node_modules/.pnpm/home-assistant-query-selector@8.0.0_shadow-dom-selector@6.2.4_get-promisable-result@2.1.1_/node_modules/home-assistant-query-selector/dist/esm/index.js
function _0(e, t, n, r) {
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
var ev = "$", tv = {
	retries: 100,
	delay: 50,
	shouldReject: !1
}, nv, rv, X, iv, Z;
(function(e) {
	e.HOME_ASSISTANT = "HOME_ASSISTANT", e.HOME_ASSISTANT_MAIN = "HOME_ASSISTANT_MAIN", e.HA_DRAWER = "HA_DRAWER", e.HA_SIDEBAR = "HA_SIDEBAR", e.PARTIAL_PANEL_RESOLVER = "PARTIAL_PANEL_RESOLVER";
})(nv ||= {}), function(e) {
	e.HA_PANEL_LOVELACE = "HA_PANEL_LOVELACE", e.HUI_ROOT = "HUI_ROOT", e.HEADER = "HEADER", e.HUI_VIEW = "HUI_VIEW";
}(rv ||= {}), function(e) {
	e.HA_MORE_INFO_DIALOG = "HA_MORE_INFO_DIALOG", e.HA_DIALOG = "HA_DIALOG", e.HA_DIALOG_CONTENT = "HA_DIALOG_CONTENT", e.HA_MORE_INFO_DIALOG_INFO = "HA_MORE_INFO_DIALOG_INFO", e.HA_DIALOG_MORE_INFO_HISTORY_AND_LOGBOOK = "HA_DIALOG_MORE_INFO_HISTORY_AND_LOGBOOK", e.HA_DIALOG_MORE_INFO_SETTINGS = "HA_DIALOG_MORE_INFO_SETTINGS";
}(X ||= {}), function(e) {
	e.ON_LISTEN = "onListen", e.ON_PANEL_LOAD = "onPanelLoad", e.ON_LOVELACE_PANEL_LOAD = "onLovelacePanelLoad", e.ON_MORE_INFO_DIALOG_OPEN = "onMoreInfoDialogOpen", e.ON_HISTORY_AND_LOGBOOK_DIALOG_OPEN = "onHistoryAndLogBookDialogOpen", e.ON_SETTINGS_DIALOG_OPEN = "onSettingsDialogOpen";
}(iv ||= {}), function(e) {
	e.HOME_ASSISTANT = "home-assistant", e.HOME_ASSISTANT_MAIN = "home-assistant-main", e.HA_DRAWER = "ha-drawer", e.HA_SIDEBAR = "ha-sidebar", e.PARTIAL_PANEL_RESOLVER = "partial-panel-resolver", e.HA_PANEL_LOVELACE = "ha-panel-lovelace", e.HUI_ROOT = "hui-root", e.HEADER = ".header", e.HUI_VIEW = "hui-view", e.HA_MORE_INFO_DIALOG = "ha-more-info-dialog", e.HA_DIALOG = "ha-dialog", e.HA_ADAPTATIVE_DIALOG = "ha-adaptive-dialog", e.HA_DIALOG_CONTENT = ".content", e.HA_MORE_INFO_DIALOG_INFO = "ha-more-info-info", e.HA_DIALOG_MORE_INFO_HISTORY_AND_LOGBOOK = "ha-more-info-history-and-logbook", e.HA_DIALOG_MORE_INFO_SETTINGS = "ha-more-info-settings", e.DIV = "div", e.FIRST_CHILD = ":scope > *";
}(Z ||= {});
var av = { [nv.HOME_ASSISTANT]: {
	selector: Z.HOME_ASSISTANT,
	children: { shadowRoot: {
		selector: ev,
		children: { [nv.HOME_ASSISTANT_MAIN]: {
			selector: Z.HOME_ASSISTANT_MAIN,
			children: { shadowRoot: {
				selector: ev,
				children: { [nv.HA_DRAWER]: {
					selector: Z.HA_DRAWER,
					children: {
						[nv.HA_SIDEBAR]: {
							selector: Z.HA_SIDEBAR,
							children: { shadowRoot: { selector: ev } }
						},
						[nv.PARTIAL_PANEL_RESOLVER]: { selector: Z.PARTIAL_PANEL_RESOLVER }
					}
				} }
			} }
		} }
	} }
} }, ov = { [rv.HA_PANEL_LOVELACE]: {
	selector: Z.HA_PANEL_LOVELACE,
	children: { shadowRoot: {
		selector: ev,
		children: { [rv.HUI_ROOT]: {
			selector: Z.HUI_ROOT,
			children: { shadowRoot: {
				selector: ev,
				children: {
					[rv.HEADER]: { selector: Z.HEADER },
					[rv.HUI_VIEW]: { selector: Z.HUI_VIEW }
				}
			} }
		} }
	} }
} }, sv = { shadowRoot: {
	selector: ev,
	children: { [X.HA_MORE_INFO_DIALOG]: {
		selector: Z.HA_MORE_INFO_DIALOG,
		children: { shadowRoot: {
			selector: ev,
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
} }, cv = (e, t, n, r = !1) => Object.entries(t || {}).reduce((t, i) => {
	let [a, o] = i;
	if (o.selector === ev && n) return o.children ? Object.assign(Object.assign({}, t), cv(e, o.children, n, !0)) : t;
	let s = n ? n.then((t) => {
		return t ? p0(t, (n = o.selector, r ? "$ " + n : n), e) : null;
		var n;
	}) : p0(o.selector, e);
	return t[a] = {
		element: s,
		children: cv(e, o.children, s),
		selector: new g0(s, e)
	}, t;
}, {}), lv = (e, t) => {
	let n = Object.entries(t);
	for (let t of n) {
		if (t[0] === e) return t[1];
		{
			let n = lv(e, t[1].children);
			if (n) return n;
		}
	}
}, uv = (e, t) => Object.keys(e).reduce((e, n) => {
	let r = lv(n, t);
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
}, {}), dv = class {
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
}, fv = new class extends dv {
	constructor(e = {}) {
		super(), this._config = Object.assign(Object.assign({}, tv), e);
	}
	_dispatchEvent(e, t) {
		return _0(this, void 0, void 0, function* () {
			this.dispatchEvent(new CustomEvent(e, { detail: t }));
		});
	}
	_updateDialogElements() {
		return _0(this, arguments, void 0, function* (e = X.HA_MORE_INFO_DIALOG_INFO) {
			let t = {
				[X.HA_MORE_INFO_DIALOG_INFO]: iv.ON_MORE_INFO_DIALOG_OPEN,
				[X.HA_DIALOG_MORE_INFO_HISTORY_AND_LOGBOOK]: iv.ON_HISTORY_AND_LOGBOOK_DIALOG_OPEN,
				[X.HA_DIALOG_MORE_INFO_SETTINGS]: iv.ON_SETTINGS_DIALOG_OPEN
			};
			this._dialogTree = cv(this._config, sv, this._haRootElements.HOME_ASSISTANT.element);
			let n = uv(X, this._dialogTree);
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
		this._homeAssistantRootTree = cv(this._config, av), this._haRootElements = uv(nv, this._homeAssistantRootTree), this._haRootElements[nv.HOME_ASSISTANT].selector.$.element.then((e) => {
			this._dialogsObserver.disconnect(), this._dialogsObserver.observe(e, { childList: !0 });
		}), this._haRootElements[nv.PARTIAL_PANEL_RESOLVER].element.then((e) => {
			this._panelResolverObserver.disconnect(), e && this._panelResolverObserver.observe(e, {
				subtree: !0,
				childList: !0
			});
		}), this._dispatchEvent(iv.ON_LISTEN, this._haRootElements), this._dispatchEvent(iv.ON_PANEL_LOAD, this._haRootElements);
	}
	_updateLovelaceElements() {
		return _0(this, void 0, void 0, function* () {
			this._homeAssistantResolverTree = cv(this._config, ov, this._haRootElements[nv.HA_DRAWER].element), this._haResolverElements = uv(rv, this._homeAssistantResolverTree);
			let e = yield this._haResolverElements[rv.HA_PANEL_LOVELACE].element;
			yield this._haResolverElements[rv.HUI_ROOT].element, e && (this._lovelaceObserver.observe(e.shadowRoot, { childList: !0 }), this._dispatchEvent(iv.ON_LOVELACE_PANEL_LOAD, Object.assign(Object.assign({}, this._haRootElements), this._haResolverElements)));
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
				this._dispatchEvent(iv.ON_PANEL_LOAD, this._haRootElements), e instanceof Element && e.localName === Z.HA_PANEL_LOVELACE && this._updateLovelaceElements();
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
}(), pv = {};
fv.addEventListener("onLovelacePanelLoad", ({ detail: e }) => {
	e.HUI_ROOT.element.then((e) => {
		let t = e?.lovelace;
		t?.config && (pv = t.config["expander-card"] || {});
	}).catch(() => {
		pv = {};
	}).finally(() => {
		document.body.dispatchEvent(new CustomEvent("expander-card-raw-config-updated", {
			detail: { rawConfig: pv },
			bubbles: !0,
			composed: !0
		}));
	});
}), fv.listen();
var mv = () => pv, hv = (e) => e ? typeof e == "string" ? e : Object.entries(e).map(([e, t]) => Array.isArray(t) ? `${e} {
${t.map((e) => {
	if (typeof e == "string") return `  ${e};`;
	let [t, n] = Object.entries(e)[0];
	return `  ${t}: ${n};`;
}).join("\n")}
}` : null).filter((e) => e !== null).join("\n") : null, gv = {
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
}, _v = /* @__PURE__ */ op("<ha-ripple></ha-ripple>"), ey = /* @__PURE__ */ op("<button aria-label=\"Toggle button\"><ha-icon></ha-icon> <!></button>"), ty = /* @__PURE__ */ op("<div id=\"id1\"><div id=\"id2\"><!></div> <!> <!></div>"), ny = /* @__PURE__ */ op("<button><div> </div> <ha-icon></ha-icon> <ha-ripple></ha-ripple></button>"), ry = /* @__PURE__ */ op("<div><div></div></div>"), iy = /* @__PURE__ */ op("<ha-card><!> <!> <!></ha-card>"), ay = {
	hash: "svelte-1jqiztq",
	code: ".expander-card.svelte-1jqiztq {display:var(--expander-card-display,block);gap:var(--gap);padding:var(--padding);background:var(--card-background,#fff);-webkit-tap-highlight-color:transparent;}.expander-card.animation.svelte-1jqiztq {transition:gap 0.35s ease, background-color var(--background-animation-duration, 0) ease;}.children-wrapper.svelte-1jqiztq {display:flex;flex-direction:column;}.children-wrapper.animation.opening.svelte-1jqiztq,\n    .children-wrapper.animation.closing.svelte-1jqiztq {overflow:hidden;}.children-container.animation.svelte-1jqiztq {transition:padding 0.35s ease, gap 0.35s ease;}.children-container.svelte-1jqiztq {padding:var(--child-padding);display:var(--expander-card-display,block);gap:var(--gap);}.clear.svelte-1jqiztq {background:none !important;background-color:transparent !important;border-style:none !important;box-shadow:none !important;}.title-card-header.svelte-1jqiztq {display:flex;align-items:center;justify-content:space-between;flex-direction:row;position:relative;}.title-card-header.clickable.svelte-1jqiztq {cursor:pointer;border-style:none;border-radius:var(--ha-card-border-radius, var(--ha-border-radius-lg));}.title-card-header-overlay.svelte-1jqiztq {display:block;}.title-card-container.svelte-1jqiztq {width:100%;padding:var(--title-padding);}.header.svelte-1jqiztq {display:flex;flex-direction:row;align-items:center;padding:0.85em 0.85em;background:var(--button-background);border-style:none;border-radius:var(--ha-card-border-radius, var(--ha-border-radius-lg));width:var(--header-width,auto);color:var(--header-color,#fff);cursor:pointer;position:relative;font-family:var(--ha-font-family-body);font-size:var(--ha-font-size-m);}.header-overlay.svelte-1jqiztq {position:absolute;top:0;right:0;margin:var(--overlay-margin);height:var(--expander-card-overlay-height, auto);z-index:1;}.title-card-header-overlay.clickable.svelte-1jqiztq  > .header-overlay:where(.svelte-1jqiztq) {width:calc(100% - var(--overlay-margin) * 2);justify-content:flex-end;}.title-card-header-overlay.clickable.svelte-1jqiztq > .title-card-container:where(.svelte-1jqiztq) {width:calc(100% - var(--overlay-margin) * 2);}.title.svelte-1jqiztq {width:100%;text-align:left;}.ico.animation.svelte-1jqiztq {transition-property:transform;transition-duration:0.35s;}.ico.svelte-1jqiztq {color:var(--arrow-color,var(--primary-text-color,#fff));}.flipped.svelte-1jqiztq {transform:rotate(var(--icon-rotate-degree,180deg));}"
};
function oy(e, t) {
	ut(t, !0), ih(e, ay);
	let n = tg(t, "hass", 7), r = tg(t, "preview", 7), i = tg(t, "config", 7, gv), a = /* @__PURE__ */ N(!1), o = /* @__PURE__ */ N(null), s = /* @__PURE__ */ N(q(!!K(() => r()))), c = /* @__PURE__ */ N(q(!!K(() => r()))), l = /* @__PURE__ */ N(q(K(() => r() || (de(i()["show-button-users"]) ?? !0)))), u = /* @__PURE__ */ N("idle"), d = /* @__PURE__ */ N(null), f = /* @__PURE__ */ N(0), p = /* @__PURE__ */ N(0), m = /* @__PURE__ */ N(null), h = /* @__PURE__ */ N(null), g = /* @__PURE__ */ N(null), _ = /* @__PURE__ */ N(null), v = /* @__PURE__ */ N(null), b = /* @__PURE__ */ N(null), x = {}, S = {}, ee = {}, C = /* @__PURE__ */ N(q({})), w = /* @__PURE__ */ N(q(mv())), te = /* @__PURE__ */ cn(() => {
		let e = G(C).style, t = i().style, n = null;
		return e === void 0 ? t && (n = hv(t)) : n = typeof e == "string" ? e : typeof e == "object" && e ? hv(e) : String(e), n ? `<style>${n}</style>` : null;
	}), T = /* @__PURE__ */ cn(() => G(C).icon === void 0 ? i().icon : String(G(C).icon)), E = /* @__PURE__ */ cn(() => G(C).title === void 0 ? i().title : String(G(C).title)), ne = /* @__PURE__ */ cn(() => G(C)["arrow-color"] === void 0 ? i()["arrow-color"] : String(G(C)["arrow-color"])), re = K(() => i()["storage-id"]), D = "expander-open-" + re;
	sa(() => {
		if (G(C).expanded === void 0 || K(() => r() && G(w)["preview-expanded"] !== !1)) return;
		let e = !!G(C).expanded;
		queueMicrotask(() => {
			e !== G(s) && pe(e);
		});
	}), sa(() => {
		if (r() !== G(c) && r() !== void 0) {
			if (P(c, r(), !0), G(c) && G(w)["preview-expanded"] !== !1) he(!0), P(l, !0);
			else if (P(l, de(i()["show-button-users"]) ?? !0, !0), le("expanded")) {
				let e = K(() => G(C).expanded);
				e !== void 0 && pe(!!e);
			} else fe();
		}
	});
	let O = /* @__PURE__ */ cn(() => G(s) && !r() && G(u) !== "closing");
	sa(() => {
		let e = (i()["auto-close"] ?? gv["auto-close"]) * 1e3;
		if (!Number.isFinite(e) || e <= 0 || e > 0x7fffffff) return;
		let t = G(m);
		if (!t || !G(O)) return;
		let n = i()["auto-close-pause-on-hover"] === !0, r = i()["auto-close-reset-on-interaction"] === !0, a = n || r ? new AbortController() : null, o = n && matchMedia("(hover: hover)").matches && t.matches(":hover"), s, c = () => {
			clearTimeout(s), o || (s = setTimeout(() => {
				t.isConnected && G(O) && pe(!1);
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
	let ie = (e) => e instanceof Element && (/(^|-)DIALOG(-|$)/.test(e.tagName) || ["dialog", "alertdialog"].includes(e.getAttribute("role") ?? "") || e.classList.contains("bubble-pop-up"));
	function oe(e) {
		let n = t.$$host;
		for (; n;) {
			if (n === e) return !0;
			n = n.parentNode ?? (n instanceof ShadowRoot ? n.host : null);
		}
		return !1;
	}
	let k = null;
	function se() {
		k?.timer && clearTimeout(k.timer), k = null;
	}
	function ce(e) {
		return ![
			en(),
			G(_),
			i()["outside-click-includes-title"] ? null : G(g)
		].some((t) => t && e.includes(t)) && !e.some((e) => ie(e) && !oe(e));
	}
	sa(() => {
		if (!G(s) || r() || G(u) === "closing" || !i()["close-on-outside-click"] || !en()) return;
		let e = (e) => {
			se(), ce(e.composedPath()) && (k = { pointerId: e.pointerId });
		}, t = (e) => {
			k && k.pointerId === e.pointerId && !k.timer && (ce(e.composedPath()) ? k.timer = setTimeout(() => {
				k = null, pe(!1);
			}, 0) : se());
		}, n = (e) => {
			k?.pointerId === e.pointerId && se();
		}, a = new AbortController(), o = {
			capture: !0,
			signal: a.signal
		};
		return document.addEventListener("pointerdown", e, o), document.addEventListener("pointerup", t, o), document.addEventListener("pointercancel", n, o), () => {
			a.abort(), se();
		};
	});
	function le(e) {
		let t = i().templates && Array.isArray(i().templates) ? i().templates.find((t) => t.template === e) : void 0;
		if (t && n1(t.value_template)) return t;
	}
	function ue(e) {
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
	function de(e) {
		if (e !== void 0) return n()?.user?.name !== void 0 && e.includes(n()?.user?.name);
	}
	function fe() {
		if (!le("expanded")) {
			if (de(i()["start-expanded-users"])) me(!0);
			else if (re === void 0) A();
			else try {
				let e = localStorage.getItem(D);
				if (e === null) {
					A();
					return;
				}
				me(e ? e === "true" : G(s));
			} catch (e) {
				console.error(e), me(!1);
			}
		}
	}
	function A() {
		i().expanded === void 0 ? me(!1) : me(i().expanded);
	}
	function pe(e) {
		G(d) && (clearTimeout(G(d)), P(d, null));
		let t = e === void 0 ? !G(s) : e;
		i().animation ? (ue(t), P(u, t ? "opening" : "closing", !0), t ? (he(!0), P(d, setTimeout(() => {
			P(u, "idle"), P(d, null);
		}, 350), !0)) : P(d, setTimeout(() => {
			he(!1), P(u, "idle"), P(d, null);
		}, 350), !0)) : me(t);
	}
	function me(e) {
		he(e), ue(e);
	}
	function he(e) {
		if (P(s, e, !0), !r() && re !== void 0) try {
			localStorage.setItem(D, G(s) ? "true" : "false");
		} catch (e) {
			console.error(e);
		}
		G(s) && G(f) === 0 && P(f, .35);
	}
	function ge(e) {
		let t = e.detail?.rawConfig;
		t && JSON.stringify(t) !== JSON.stringify(G(w)) && P(w, t, !0);
	}
	function _e(e) {
		let t = e.detail?.["expander-card"]?.data;
		if (t?.["expander-card-id"] && t["expander-card-id"] === i()["expander-card-id"]) {
			if (se(), t.action === "open" && !G(s)) {
				pe(!0);
				return;
			}
			if (t.action === "close" && G(s)) {
				pe(!1);
				return;
			}
			t.action === "toggle" && pe();
		}
	}
	function et(e) {
		e.stopPropagation();
	}
	function tt() {
		t.$$host.removeEventListener("card-updated", et), document.body.removeEventListener("ll-custom", _e), document.body.removeEventListener("expander-card-raw-config-updated", ge), Object.entries(ee).forEach(([e, t]) => {
			t.then((t) => {
				t(), delete ee[e];
			}).catch(() => {});
		}), Object.entries(S).forEach(([e, t]) => {
			t.then((t) => {
				t(), delete S[e];
			}).catch(() => {});
		}), Object.entries(x).forEach(([e, t]) => {
			t(), delete x[e];
		});
	}
	let nt = (e) => {
		i().haptic && i().haptic !== "none" && hg(e, i().haptic);
	}, rt, it = !1, at = 0, ot = 0, st = (e) => {
		G(b) && (G(b).disabled = !0), rt = e.target, at = e.touches[0].clientX, ot = e.touches[0].clientY, it = !1;
	}, ct = (e) => {
		let t = e.touches[0].clientX, n = e.touches[0].clientY;
		it = Math.abs(t - at) > 10 || Math.abs(n - ot) > 10;
	}, j = () => {
		G(b) && (G(b).disabled = !1), rt = void 0, it = !1;
	}, lt = () => {
		G(b) && (G(b).disabled = !1);
	}, ft = (e) => {
		!it && rt === e.target && i()["title-card-clickable"] && (nt(rt), pe(), P(a, !0), P(o, window.setTimeout(() => {
			P(a, !1), P(o, null);
		}, 100), !0), G(b) && (G(b).startPressAnimation && G(b).startPressAnimation(), G(b).endPressAnimation && G(b).endPressAnimation(), G(b)._startPress && G(b)._startPress(), G(b)._endPress && G(b)._endPress())), rt = void 0, it = !1;
	}, pt = (e) => {
		for (let t of Object.values(i().variables ?? {})) n1(t.value_template) ? S[t.variable] = r1(e, (n) => {
			i1(e, t.variable, n);
		}, t.value_template, { config: i() }) : i1(e, t.variable, t.value_template);
	}, mt = (e) => {
		x["expander-card"] = function(e, t) {
			let n = a1.bind(null, e);
			return document.addEventListener(t, n), () => {
				document.removeEventListener(t, n);
			};
		}(e, "expander-card");
	}, ht = () => {
		if (!i().templates) return;
		let e = Object.values(i().variables || {}).reduce((e, t) => (e[t.variable] = void 0, e), {}), t = t1({
			config: i(),
			expanderCard: {}
		}, e);
		pt(t), mt(t), Object.values(i().templates || {}).forEach((e) => {
			n1(e.value_template) ? ee[e.template] = r1(t, (t) => {
				G(C)[e.template] = t;
			}, e.value_template, { config: i() }) : G(C)[e.template] = e.value_template;
		});
	};
	function gt() {
		if (le("expanded")) return;
		let e = i()["min-width-expanded"], t = i()["max-width-expanded"], n = document.body.offsetWidth;
		e && t ? i().expanded = n >= e && n <= t : e ? i().expanded = n >= e : t && (i().expanded = n <= t);
	}
	function _t() {
		if (r() && G(w)["preview-expanded"] !== !1) he(!0);
		else if (le("expanded")) {
			let e = K(() => G(C).expanded);
			me(e !== void 0 && !!e);
		} else fe();
	}
	function en() {
		if (i()["title-card-clickable"] && !i()["title-card-button-overlay"] && G(h)) return G(h);
		if (G(v)) return G(v);
	}
	em(() => {
		ht(), ue(!1), gt(), _t(), t.$$host.addEventListener("card-updated", et), document.body.addEventListener("ll-custom", _e), document.body.addEventListener("expander-card-raw-config-updated", ge);
		let e = en();
		return e && (e.addEventListener("touchstart", st, {
			passive: !0,
			capture: !0
		}), e.addEventListener("touchmove", ct, {
			passive: !0,
			capture: !0
		}), e.addEventListener("touchcancel", j, {
			passive: !0,
			capture: !0
		}), e.addEventListener("touchend", lt, {
			passive: !0,
			capture: !0
		}), e.addEventListener("touchend", ft, {
			passive: !1,
			capture: !1
		})), i()["title-card-clickable"] && i()["title-card-button-overlay"] && G(h) && new ResizeObserver(() => {
			if (G(v) && G(h) && G(m)) {
				let e = G(h).getBoundingClientRect();
				P(p, e.height - parseFloat(getComputedStyle(G(v)).marginTop) - parseFloat(getComputedStyle(G(v)).marginBottom) + parseFloat(getComputedStyle(G(m)).paddingTop) + parseFloat(getComputedStyle(G(m)).paddingBottom));
			}
		}).observe(G(h)), tt;
	});
	let tn = (e) => {
		if (!G(a)) nt(e.currentTarget), pe();
		else return e.preventDefault(), e.stopImmediatePropagation(), P(a, !1), G(o) && (clearTimeout(G(o)), P(o, null)), !1;
	};
	var nn = {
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
		set config(e = gv) {
			i(e), z();
		}
	}, rn = iy(), an = _l(rn), M = (e) => {
		var t = ty(), a = _l(t);
		mg(_l(a), {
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
		}), ae(a), gh(a, (e) => P(g, e), () => G(g));
		var o = nu(a, 2), c = (e) => {
			var t = ey(), n = _l(t);
			ma(() => fh(n, "icon", G(T)));
			var r = nu(n, 2), a = (e) => {
				var t = _v();
				gh(t, (e) => P(b, e), () => G(b)), cp(e, t);
			};
			tm(r, (e) => {
				(!i()["title-card-clickable"] || i()["title-card-button-overlay"]) && e(a);
			}), ae(t), gh(t, (e) => P(v, e), () => G(v)), ma(() => {
				sh(t, `--overlay-margin:${i()["overlay-margin"] ?? ""}; --button-background:${i()["button-background"] ?? ""}; --header-color:${i()["header-color"] ?? ""};`), ah(t, 1, `header ${i()["title-card-button-overlay"] ? " header-overlay" : ""}${G(s) ? " open" : " close"}${i().animation ? " animation " + G(u) : ""}`, "svelte-1jqiztq"), sh(n, `--arrow-color:${G(ne) ?? ""}`), ah(n, 1, `ico${G(s) && G(u) !== "closing" ? " flipped open" : " close"}${i().animation ? " animation " + G(u) : ""}`, "svelte-1jqiztq");
			}), gf("click", t, function(...e) {
				(!i()["title-card-clickable"] || i()["title-card-button-overlay"] ? tn : null)?.apply(this, e);
			}), cp(e, t);
		};
		tm(o, (e) => {
			G(l) && e(c);
		});
		var d = nu(o, 2), f = (e) => {
			var t = _v();
			gh(t, (e) => P(b, e), () => G(b)), cp(e, t);
		};
		tm(d, (e) => {
			i()["title-card-clickable"] && !i()["title-card-button-overlay"] && e(f);
		}), ae(t), gh(t, (e) => P(h, e), () => G(h)), ma(() => {
			ah(t, 1, `title-card-header${i()["title-card-button-overlay"] ? "-overlay" : ""}${G(s) ? " open" : " close"}${i().animation ? " animation " + G(u) : ""}${i()["title-card-clickable"] ? " clickable" : ""}`, "svelte-1jqiztq"), dh(t, "role", i()["title-card-clickable"] && !i()["title-card-button-overlay"] ? "button" : void 0), ah(a, 1, `title-card-container${G(s) ? " open" : " close"}${i().animation ? " animation " + G(u) : ""}`, "svelte-1jqiztq"), sh(a, `--title-padding:${(i()["title-card-padding"] ? i()["title-card-padding"] : "0px") ?? ""};`);
		}), gf("click", t, function(...e) {
			(i()["title-card-clickable"] && !i()["title-card-button-overlay"] ? tn : null)?.apply(this, e);
		}), cp(e, t);
	}, on = (e) => {
		var t = sp(), n = eu(t), r = (e) => {
			var t = ny(), n = _l(t), r = tu(n, !0), a = nu(n, 2);
			ma(() => fh(a, "icon", G(T))), gh(nu(a, 2), (e) => P(b, e), () => G(b)), ae(t), gh(t, (e) => P(v, e), () => G(v)), ma(() => {
				ah(t, 1, `header${G(s) ? " open" : " close"}${i().animation ? " animation " + G(u) : ""}`, "svelte-1jqiztq"), sh(t, `--header-width:100%; --button-background:${i()["button-background"] ?? ""};--header-color:${i()["header-color"] ?? ""};`), ah(n, 1, `primary title${G(s) ? " open" : " close"}`, "svelte-1jqiztq"), function(e, t) {
					var n = t == null ? "" : typeof t == "object" ? `${t}` : t;
					n !== (e[y] ??= _u(e)) && (e[y] = n, function(e, t) {
						e.nodeValue = t;
					}(e, `${n}`));
				}(r, G(E)), sh(a, `--arrow-color:${G(ne) ?? ""}`), ah(a, 1, `ico${G(s) && G(u) !== "closing" ? " flipped open" : " close"}${i().animation ? " animation " + G(u) : ""}`, "svelte-1jqiztq");
			}), gf("click", t, tn), cp(e, t);
		};
		tm(n, (e) => {
			G(l) && e(r);
		}), cp(e, t);
	};
	tm(an, (e) => {
		i()["title-card"] ? e(M) : e(on, -1);
	});
	var sn = nu(an, 2), ln = (e) => {
		var t = ry(), a = _l(t);
		hm(a, 20, () => i().cards, (e) => e, (e, t) => {
			{
				let a = /* @__PURE__ */ cn(() => G(s) && r());
				mg(e, {
					get hass() {
						return n();
					},
					get preview() {
						return G(a);
					},
					get config() {
						return t;
					},
					get marginTop() {
						return i()["child-margin-top"];
					},
					get open() {
						return G(s);
					},
					get animation() {
						return i().animation;
					},
					get animationState() {
						return G(u);
					},
					get clearCardCss() {
						return i()["clear-children"];
					}
				});
			}
		}), ae(a), gh(a, (e) => P(_, e), () => G(_)), ae(t), ma(() => {
			ah(t, 1, `children-wrapper ${i().animation ? "animation " + G(u) : ""}${G(s) ? " open" : " close"}`, "svelte-1jqiztq"), sh(a, `--expander-card-display:${i()["expander-card-display"] ?? ""};
                --gap:${(G(s) && G(u) !== "closing" ? i()["expanded-gap"] : i().gap) ?? ""};
                --child-padding:${(G(s) && G(u) !== "closing" ? i()["child-padding"] : "0px") ?? ""};`), ah(a, 1, `children-container${G(s) ? " open" : " close"}${i().animation ? " animation " + G(u) : ""}`, "svelte-1jqiztq");
		}), cp(e, t);
	};
	tm(sn, (e) => {
		i().cards && e(ln);
	});
	var un = nu(sn, 2), dn = (e) => {
		var t = sp();
		rh(eu(t), () => G(te)), cp(e, t);
	};
	return tm(un, (e) => {
		G(te) && e(dn);
	}), ae(rn), gh(rn, (e) => P(m, e), () => G(m)), ma(() => {
		ah(rn, 1, `expander-card${i().clear ? " clear" : ""}${G(s) ? " open" : " close"} ${G(u)}${i().animation ? " animation " + G(u) : ""}`, "svelte-1jqiztq"), sh(rn, `--expander-card-display:${i()["expander-card-display"] ?? ""};
     --gap:${(G(s) && G(u) !== "closing" ? i()["expanded-gap"] : i().gap) ?? ""}; --padding:${i().padding ?? ""};
     --expander-state:${G(s) ?? ""};
     --icon-rotate-degree:${i()["icon-rotate-degree"] ?? ""};
     --card-background:${(G(s) && G(u) !== "closing" && i()["expander-card-background-expanded"] ? i()["expander-card-background-expanded"] : i()["expander-card-background"]) ?? ""};
     --background-animation-duration:${G(f) ?? ""}s;
     --expander-card-overlay-height:${G(p) ? `${G(p)}px` : "auto"};
    `);
	}), cp(e, rn), dt(nn);
}
(function(e) {
	for (var t = 0; t < e.length; t++) mf.add(e[t]);
	for (var n of hf) n(e);
})(["click"]), customElements.define("expander-card", sg(oy, {
	hass: {},
	preview: {},
	config: {}
}, [], [], { mode: "open" }, (e) => class extends e {
	config;
	static async getConfigElement() {
		return await lf(), document.createElement("expander-card-editor");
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
			...gv,
			...e
		};
	}
}));
// node_modules/.pnpm/@lit+reactive-element@2.1.2/node_modules/@lit/reactive-element/css-tag.js
var sy = globalThis, cy = sy.ShadowRoot && (sy.ShadyCSS === void 0 || sy.ShadyCSS.nativeShadow) && "adoptedStyleSheets" in Document.prototype && "replace" in CSSStyleSheet.prototype, ly = Symbol(), uy = /* @__PURE__ */ new WeakMap(), dy = class {
	constructor(e, t, n) {
		if (this._$cssResult$ = !0, n !== ly) throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");
		this.cssText = e, this.t = t;
	}
	get styleSheet() {
		let e = this.o, t = this.t;
		if (cy && e === void 0) {
			let n = t !== void 0 && t.length === 1;
			n && (e = uy.get(t)), e === void 0 && ((this.o = e = new CSSStyleSheet()).replaceSync(this.cssText), n && uy.set(t, e));
		}
		return e;
	}
	toString() {
		return this.cssText;
	}
}, fy = (e) => new dy(typeof e == "string" ? e : e + "", void 0, ly), py = (e, ...t) => new dy(e.length === 1 ? e[0] : t.reduce((t, n, r) => t + ((e) => {
	if (!0 === e._$cssResult$) return e.cssText;
	if (typeof e == "number") return e;
	throw Error("Value passed to 'css' function must be a 'css' function result: " + e + ". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.");
})(n) + e[r + 1], e[0]), e, ly), my = (e, t) => {
	if (cy) e.adoptedStyleSheets = t.map((e) => e instanceof CSSStyleSheet ? e : e.styleSheet);
	else for (let n of t) {
		let t = document.createElement("style"), r = sy.litNonce;
		r !== void 0 && t.setAttribute("nonce", r), t.textContent = n.cssText, e.appendChild(t);
	}
}, hy = cy ? (e) => e : (e) => e instanceof CSSStyleSheet ? ((e) => {
	let t = "";
	for (let n of e.cssRules) t += n.cssText;
	return fy(t);
})(e) : e, { is: gy, defineProperty: _y, getOwnPropertyDescriptor: e2, getOwnPropertyNames: t2, getOwnPropertySymbols: n2, getPrototypeOf: r2 } = Object, i2 = globalThis, a2 = i2.trustedTypes, o2 = a2 ? a2.emptyScript : "", s2 = i2.reactiveElementPolyfillSupport, c2 = (e, t) => e, l2 = {
	toAttribute(e, t) {
		switch (t) {
			case Boolean:
				e = e ? o2 : null;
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
}, u2 = (e, t) => !gy(e, t), d2 = {
	attribute: !0,
	type: String,
	converter: l2,
	reflect: !1,
	useDefault: !1,
	hasChanged: u2
};
Symbol.metadata ??= Symbol("metadata"), i2.litPropertyMetadata ??= /* @__PURE__ */ new WeakMap();
var f2 = class extends HTMLElement {
	static addInitializer(e) {
		this._$Ei(), (this.l ??= []).push(e);
	}
	static get observedAttributes() {
		return this.finalize(), this._$Eh && [...this._$Eh.keys()];
	}
	static createProperty(e, t = d2) {
		if (t.state && (t.attribute = !1), this._$Ei(), this.prototype.hasOwnProperty(e) && ((t = Object.create(t)).wrapped = !0), this.elementProperties.set(e, t), !t.noAccessor) {
			let n = Symbol(), r = this.getPropertyDescriptor(e, n, t);
			r !== void 0 && _y(this.prototype, e, r);
		}
	}
	static getPropertyDescriptor(e, t, n) {
		let { get: r, set: i } = e2(this.prototype, e) ?? {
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
		return this.elementProperties.get(e) ?? d2;
	}
	static _$Ei() {
		if (this.hasOwnProperty(c2("elementProperties"))) return;
		let e = r2(this);
		e.finalize(), e.l !== void 0 && (this.l = [...e.l]), this.elementProperties = new Map(e.elementProperties);
	}
	static finalize() {
		if (this.hasOwnProperty(c2("finalized"))) return;
		if (this.finalized = !0, this._$Ei(), this.hasOwnProperty(c2("properties"))) {
			let e = this.properties, t = [...t2(e), ...n2(e)];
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
			for (let e of n) t.unshift(hy(e));
		} else e !== void 0 && t.push(hy(e));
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
		return my(e, this.constructor.elementStyles), e;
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
			let i = (n.converter?.toAttribute === void 0 ? l2 : n.converter).toAttribute(t, n.type);
			this._$Em = e, i == null ? this.removeAttribute(r) : this.setAttribute(r, i), this._$Em = null;
		}
	}
	_$AK(e, t) {
		let n = this.constructor, r = n._$Eh.get(e);
		if (r !== void 0 && this._$Em !== r) {
			let e = n.getPropertyOptions(r), i = typeof e.converter == "function" ? { fromAttribute: e.converter } : e.converter?.fromAttribute === void 0 ? l2 : e.converter;
			this._$Em = r;
			let a = i.fromAttribute(t, e.type);
			this[r] = a ?? this._$Ej?.get(r) ?? a, this._$Em = null;
		}
	}
	requestUpdate(e, t, n, r = !1, i) {
		if (e !== void 0) {
			let a = this.constructor;
			if (!1 === r && (i = this[e]), n ??= a.getPropertyOptions(e), !((n.hasChanged ?? u2)(i, t) || n.useDefault && n.reflect && i === this._$Ej?.get(e) && !this.hasAttribute(a._$Eu(e, n)))) return;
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
f2.elementStyles = [], f2.shadowRootOptions = { mode: "open" }, f2[c2("elementProperties")] = /* @__PURE__ */ new Map(), f2[c2("finalized")] = /* @__PURE__ */ new Map(), s2?.({ ReactiveElement: f2 }), (i2.reactiveElementVersions ??= []).push("2.1.2");
// node_modules/.pnpm/lit-html@3.3.3/node_modules/lit-html/lit-html.js
var p2 = globalThis, m2 = (e) => e, h2 = p2.trustedTypes, g2 = h2 ? h2.createPolicy("lit-html", { createHTML: (e) => e }) : void 0, _2 = "$lit$", e4 = `lit$${Math.random().toFixed(9).slice(2)}$`, t4 = "?" + e4, n4 = `<${t4}>`, r4 = document, i4 = () => r4.createComment(""), a4 = (e) => e === null || typeof e != "object" && typeof e != "function", o4 = Array.isArray, s4 = (e) => o4(e) || typeof e?.[Symbol.iterator] == "function", c4 = "[ 	\n\f\r]", l4 = /<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g, u4 = /-->/g, d4 = />/g, f4 = RegExp(`>|${c4}(?:([^\\s"'>=/]+)(${c4}*=${c4}*(?:[^ 	
\r"'\`<>=]|("|')|))|$)`, "g"), p4 = /'/g, m4 = /"/g, h4 = /^(?:script|style|textarea|title)$/i, g4 = ((e) => (t, ...n) => ({
	_$litType$: e,
	strings: t,
	values: n
}))(1), _4 = Symbol.for("lit-noChange"), Q = Symbol.for("lit-nothing"), e3 = /* @__PURE__ */ new WeakMap(), t3 = r4.createTreeWalker(r4, 129);
function n3(e, t) {
	if (!o4(e) || !e.hasOwnProperty("raw")) throw Error("invalid template strings array");
	return g2 === void 0 ? t : g2.createHTML(t);
}
var r3 = (e, t) => {
	let n = e.length - 1, r = [], i, a = t === 2 ? "<svg>" : t === 3 ? "<math>" : "", o = l4;
	for (let t = 0; t < n; t++) {
		let n = e[t], s, c, l = -1, u = 0;
		for (; u < n.length && (o.lastIndex = u, (c = o.exec(n)) !== null);) u = o.lastIndex, o === l4 ? c[1] === "!--" ? o = u4 : c[1] === void 0 ? c[2] === void 0 ? c[3] !== void 0 && (o = f4) : (h4.test(c[2]) && (i = RegExp("</" + c[2], "g")), o = f4) : o = d4 : o === f4 ? c[0] === ">" ? (o = i ?? l4, l = -1) : c[1] === void 0 ? l = -2 : (l = o.lastIndex - c[2].length, s = c[1], o = c[3] === void 0 ? f4 : c[3] === "\"" ? m4 : p4) : o === m4 || o === p4 ? o = f4 : o === u4 || o === d4 ? o = l4 : (o = f4, i = void 0);
		let d = o === f4 && e[t + 1].startsWith("/>") ? " " : "";
		a += o === l4 ? n + n4 : l >= 0 ? (r.push(s), n.slice(0, l) + _2 + n.slice(l) + e4 + d) : n + e4 + (l === -2 ? t : d);
	}
	return [n3(e, a + (e[n] || "<?>") + (t === 2 ? "</svg>" : t === 3 ? "</math>" : "")), r];
}, i3 = class e {
	constructor({ strings: t, _$litType$: n }, r) {
		let i;
		this.parts = [];
		let a = 0, o = 0, s = t.length - 1, c = this.parts, [l, u] = r3(t, n);
		if (this.el = e.createElement(l, r), t3.currentNode = this.el.content, n === 2 || n === 3) {
			let e = this.el.content.firstChild;
			e.replaceWith(...e.childNodes);
		}
		for (; (i = t3.nextNode()) !== null && c.length < s;) {
			if (i.nodeType === 1) {
				if (i.hasAttributes()) for (let e of i.getAttributeNames()) if (e.endsWith(_2)) {
					let t = u[o++], n = i.getAttribute(e).split(e4), r = /([.?@])?(.*)/.exec(t);
					c.push({
						type: 1,
						index: a,
						name: r[2],
						strings: n,
						ctor: r[1] === "." ? l3 : r[1] === "?" ? u3 : r[1] === "@" ? d3 : c3
					}), i.removeAttribute(e);
				} else e.startsWith(e4) && (c.push({
					type: 6,
					index: a
				}), i.removeAttribute(e));
				if (h4.test(i.tagName)) {
					let e = i.textContent.split(e4), t = e.length - 1;
					if (t > 0) {
						i.textContent = h2 ? h2.emptyScript : "";
						for (let n = 0; n < t; n++) i.append(e[n], i4()), t3.nextNode(), c.push({
							type: 2,
							index: ++a
						});
						i.append(e[t], i4());
					}
				}
			} else if (i.nodeType === 8) {
				if (i.data === t4) c.push({
					type: 2,
					index: a
				});
				else {
					let e = -1;
					for (; (e = i.data.indexOf(e4, e + 1)) !== -1;) c.push({
						type: 7,
						index: a
					}), e += e4.length - 1;
				}
			}
			a++;
		}
	}
	static createElement(e, t) {
		let n = r4.createElement("template");
		return n.innerHTML = e, n;
	}
};
function a3(e, t, n = e, r) {
	if (t === _4) return t;
	let i = r === void 0 ? n._$Cl : n._$Co?.[r], a = a4(t) ? void 0 : t._$litDirective$;
	return i?.constructor !== a && (i?._$AO?.(!1), a === void 0 ? i = void 0 : (i = new a(e))._$AT(e, n, r), r === void 0 ? n._$Cl = i : (n._$Co ??= [])[r] = i), i !== void 0 && (t = a3(e, i._$AS(e, t.values), i, r)), t;
}
var o3 = class {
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
		let { el: { content: t }, parts: n } = this._$AD, r = (e?.creationScope ?? r4).importNode(t, !0);
		t3.currentNode = r;
		let i = t3.nextNode(), a = 0, o = 0, s = n[0];
		for (; s !== void 0;) {
			if (a === s.index) {
				let t;
				s.type === 2 ? t = new s3(i, i.nextSibling, this, e) : s.type === 1 ? t = new s.ctor(i, s.name, s.strings, this, e) : s.type === 6 && (t = new f3(i, this, e)), this._$AV.push(t), s = n[++o];
			}
			a !== s?.index && (i = t3.nextNode(), a++);
		}
		return t3.currentNode = r4, r;
	}
	p(e) {
		let t = 0;
		for (let n of this._$AV) n !== void 0 && (n.strings === void 0 ? n._$AI(e[t]) : (n._$AI(e, n, t), t += n.strings.length - 2)), t++;
	}
}, s3 = class e {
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
		e = a3(this, e, t), a4(e) ? e === Q || e == null || e === "" ? (this._$AH !== Q && this._$AR(), this._$AH = Q) : e !== this._$AH && e !== _4 && this._(e) : e._$litType$ === void 0 ? e.nodeType === void 0 ? s4(e) ? this.k(e) : this._(e) : this.T(e) : this.$(e);
	}
	O(e) {
		return this._$AA.parentNode.insertBefore(e, this._$AB);
	}
	T(e) {
		this._$AH !== e && (this._$AR(), this._$AH = this.O(e));
	}
	_(e) {
		this._$AH !== Q && a4(this._$AH) ? this._$AA.nextSibling.data = e : this.T(r4.createTextNode(e)), this._$AH = e;
	}
	$(e) {
		let { values: t, _$litType$: n } = e, r = typeof n == "number" ? this._$AC(e) : (n.el === void 0 && (n.el = i3.createElement(n3(n.h, n.h[0]), this.options)), n);
		if (this._$AH?._$AD === r) this._$AH.p(t);
		else {
			let e = new o3(r, this), n = e.u(this.options);
			e.p(t), this.T(n), this._$AH = e;
		}
	}
	_$AC(e) {
		let t = e3.get(e.strings);
		return t === void 0 && e3.set(e.strings, t = new i3(e)), t;
	}
	k(t) {
		o4(this._$AH) || (this._$AH = [], this._$AR());
		let n = this._$AH, r, i = 0;
		for (let a of t) i === n.length ? n.push(r = new e(this.O(i4()), this.O(i4()), this, this.options)) : r = n[i], r._$AI(a), i++;
		i < n.length && (this._$AR(r && r._$AB.nextSibling, i), n.length = i);
	}
	_$AR(e = this._$AA.nextSibling, t) {
		for (this._$AP?.(!1, !0, t); e !== this._$AB;) {
			let t = m2(e).nextSibling;
			m2(e).remove(), e = t;
		}
	}
	setConnected(e) {
		this._$AM === void 0 && (this._$Cv = e, this._$AP?.(e));
	}
}, c3 = class {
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
		if (i === void 0) e = a3(this, e, t, 0), (a = !a4(e) || e !== this._$AH && e !== _4) && (this._$AH = e);
		else {
			let r = e, o, s;
			for (e = i[0], o = 0; o < i.length - 1; o++) (s = a3(this, r[n + o], t, o)) === _4 && (s = this._$AH[o]), a ||= !a4(s) || s !== this._$AH[o], s === Q ? e = Q : e !== Q && (e += (s ?? "") + i[o + 1]), this._$AH[o] = s;
		}
		a && !r && this.j(e);
	}
	j(e) {
		e === Q ? this.element.removeAttribute(this.name) : this.element.setAttribute(this.name, e ?? "");
	}
}, l3 = class extends c3 {
	constructor() {
		super(...arguments), this.type = 3;
	}
	j(e) {
		this.element[this.name] = e === Q ? void 0 : e;
	}
}, u3 = class extends c3 {
	constructor() {
		super(...arguments), this.type = 4;
	}
	j(e) {
		this.element.toggleAttribute(this.name, !!e && e !== Q);
	}
}, d3 = class extends c3 {
	constructor(e, t, n, r, i) {
		super(e, t, n, r, i), this.type = 5;
	}
	_$AI(e, t = this) {
		if ((e = a3(this, e, t, 0) ?? Q) === _4) return;
		let n = this._$AH, r = e === Q && n !== Q || e.capture !== n.capture || e.once !== n.once || e.passive !== n.passive, i = e !== Q && (n === Q || r);
		r && this.element.removeEventListener(this.name, this, n), i && this.element.addEventListener(this.name, this, e), this._$AH = e;
	}
	handleEvent(e) {
		typeof this._$AH == "function" ? this._$AH.call(this.options?.host ?? this.element, e) : this._$AH.handleEvent(e);
	}
}, f3 = class {
	constructor(e, t, n) {
		this.element = e, this.type = 6, this._$AN = void 0, this._$AM = t, this.options = n;
	}
	get _$AU() {
		return this._$AM._$AU;
	}
	_$AI(e) {
		a3(this, e);
	}
};
(0, p2.litHtmlPolyfillSupport)?.(i3, s3), (p2.litHtmlVersions ??= []).push("3.3.3");
var p3 = (e, t, n) => {
	let r = n?.renderBefore ?? t, i = r._$litPart$;
	if (i === void 0) {
		let e = n?.renderBefore ?? null;
		r._$litPart$ = i = new s3(t.insertBefore(i4(), e), e, void 0, n ?? {});
	}
	return i._$AI(e), i;
}, m3 = globalThis, h3 = class extends f2 {
	constructor() {
		super(...arguments), this.renderOptions = { host: this }, this._$Do = void 0;
	}
	createRenderRoot() {
		let e = super.createRenderRoot();
		return this.renderOptions.renderBefore ??= e.firstChild, e;
	}
	update(e) {
		let t = this.render();
		this.hasUpdated || (this.renderOptions.isConnected = this.isConnected), super.update(e), this._$Do = p3(t, this.renderRoot, this.renderOptions);
	}
	connectedCallback() {
		super.connectedCallback(), this._$Do?.setConnected(!0);
	}
	disconnectedCallback() {
		super.disconnectedCallback(), this._$Do?.setConnected(!1);
	}
	render() {
		return _4;
	}
};
h3._$litElement$ = !0, h3.finalized = !0, m3.litElementHydrateSupport?.({ LitElement: h3 }), (0, m3.litElementPolyfillSupport)?.({ LitElement: h3 }), (m3.litElementVersions ??= []).push("4.2.2");
// node_modules/.pnpm/@lit+reactive-element@2.1.2/node_modules/@lit/reactive-element/decorators/custom-element.js
var g3 = (e) => (t, n) => {
	n === void 0 ? customElements.define(e, t) : n.addInitializer(() => {
		customElements.define(e, t);
	});
}, _3 = {
	attribute: !0,
	type: String,
	converter: l2,
	reflect: !1,
	hasChanged: u2
}, e6 = (e = _3, t, n) => {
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
function t6(e) {
	return (t, n) => typeof n == "object" ? e6(e, t, n) : ((e, t, n) => {
		let r = t.hasOwnProperty(n);
		return t.constructor.createProperty(n, e), r ? Object.getOwnPropertyDescriptor(t, n) : void 0;
	})(e, t, n);
}
// node_modules/.pnpm/@lit+reactive-element@2.1.2/node_modules/@lit/reactive-element/decorators/state.js
function n6(e) {
	return t6({
		...e,
		state: !0,
		attribute: !1
	});
}
// node_modules/.pnpm/@lit+reactive-element@2.1.2/node_modules/@lit/reactive-element/decorators/base.js
var r6 = (e, t, n) => (n.configurable = !0, n.enumerable = !0, Reflect.decorate && typeof t != "object" && Object.defineProperty(e, t, n), n), i6 = (e) => e ?? Q, a6 = py`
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
`, o6 = py`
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
// \0@oxc-project+runtime@0.163.0/helpers/esm/decorate.js
function s6(e, t, n, r) {
	var i = arguments.length, a = i < 3 ? t : r === null ? r = Object.getOwnPropertyDescriptor(t, n) : r, o;
	if (typeof Reflect == "object" && typeof Reflect.decorate == "function") a = Reflect.decorate(e, t, n, r);
	else for (var s = e.length - 1; s >= 0; s--) (o = e[s]) && (a = (i < 3 ? o(a) : i > 3 ? o(t, n, a) : o(t, n)) || a);
	return i > 3 && a && Object.defineProperty(t, n, a), a;
}
// src/title-card/titleCardEditForm.ts
var c6 = "custom:", l6 = (e) => e.startsWith(c6), u6 = (e) => window.customCards?.find((t) => t.type === e), d6 = (e) => e.replace(c6, ""), $ = class extends h3 {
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
			l6(this._config.type) ? (e = u6(d6(this._config.type))?.name, e?.toLowerCase().endsWith(" card") && (e = e.substring(0, e.length - 5))) : e = this.hass.localize(`ui.panel.lovelace.editor.card.${this._config.type}.name`), t = `${t} - ${this.hass.localize("ui.panel.lovelace.editor.edit_card.typed_header", { type: e })}`;
		}
		return g4`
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
                        disabled=${i6(e)}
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
		return g4`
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
		let e = this._error ? "blur" : "", t = this._error ? g4` <ha-spinner aria-label="Can't update card"></ha-spinner> ` : "";
		return g4`
        ${this._config.type ? g4`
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
            ` : g4`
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
			a6,
			o6,
			py`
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
s6([t6({ attribute: !1 })], $.prototype, "hass", void 0), s6([t6({
	type: Boolean,
	reflect: !0
})], $.prototype, "large", void 0), s6([t6({ attribute: !1 })], $.prototype, "lovelace", void 0), s6([n6()], $.prototype, "_params", void 0), s6([n6()], $.prototype, "_config", void 0), s6([n6()], $.prototype, "_cardGUIMode", void 0), s6([n6()], $.prototype, "_cardGUIModeAvailable", void 0), s6([n6()], $.prototype, "_error", void 0), s6([function(e, t) {
	return (t, n, r) => {
		let i = (t) => t.renderRoot?.querySelector(e) ?? null;
		return r6(t, n, { get() {
			return i(this);
		} });
	};
}("hui-card-element-editor")], $.prototype, "_cardEditorEl", void 0), $ = s6([g3("expander-card-title-card-edit-form")], $), console.info("%c  Expander-Card \n%c Version 7.5.1", "color: orange; font-weight: bold; background: black", "color: white; font-weight: bold; background: dimgray"), window.customCards = window.customCards || [], window.customCards.push({
	type: "expander-card",
	name: "Expander Card",
	preview: !0,
	description: "Expander card"
}), customElements.get("expander-card-title-card-edit-form") || customElements.define("expander-card-title-card-edit-form", $);
export { oy as default };

//# sourceMappingURL=expander-card.js.map