var e=(e,t,n)=>{let r=document.createElement(e);return t&&(r.className=t),n!==void 0&&(r.textContent=n),r},t=(t,n)=>{let r;if(`stateObj`in t)r=Object.assign(document.createElement(`ha-state-icon`),{hass:n.hass,stateObj:t.stateObj});else if(`icon`in t)r=Object.assign(document.createElement(`ha-icon`),{icon:t.icon});else{let e=`http://www.w3.org/2000/svg`;(r=document.createElementNS(e,`svg`)).setAttribute(`viewBox`,`0 0 24 24`),r.setAttribute(`aria-hidden`,`true`);let n=document.createElementNS(e,`path`);n.setAttribute(`d`,t.path),r.append(n)}t.colour&&(r.style.color=t.colour);let i=e(`span`,`row-icon`);return i.append(r),i},n=`\0footer`,r=(r,i,a)=>{let o=e(`dialog`,`spook-list`);o.setAttribute(`aria-labelledby`,`spook-list-title`);let s=e(`style`);s.textContent=`
  dialog {
    box-sizing: border-box;
    width: min(400px, calc(100vw - 32px));
    max-height: min(560px, calc(100vh - 64px));
    padding: 0;
    border: none;
    border-radius: var(--ha-dialog-border-radius, 24px);
    background: var(
      --ha-dialog-surface-background,
      var(--mdc-theme-surface, var(--card-background-color, white))
    );
    color: var(--primary-text-color);
    box-shadow: var(--ha-card-box-shadow, 0 8px 32px rgb(0 0 0 / 30%));
  }
  dialog[open] {
    display: flex;
    flex-direction: column;
  }
  dialog::backdrop {
    background: var(--ha-dialog-scrim-color, rgb(0 0 0 / 32%));
  }
  header {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 16px 12px 8px 24px;
  }
  h2 {
    flex: 1;
    margin: 0;
    font-size: var(--ha-font-size-xl, 20px);
    font-weight: var(--ha-font-weight-normal, 400);
    line-height: var(--ha-line-height-condensed, 1.2);
  }
  button {
    font: inherit;
    color: inherit;
    background: none;
    border: none;
    cursor: pointer;
  }
  .close {
    display: flex;
    padding: 8px;
    border-radius: 50%;
    color: var(--secondary-text-color);
  }
  .body {
    display: flex;
    flex-direction: column;
    flex: 1;
    min-height: 0;
  }
  ul {
    flex: 1;
    overflow-y: auto;
    margin: 0;
    padding: 0 8px;
    list-style: none;
  }
  .row {
    box-sizing: border-box;
    display: flex;
    align-items: center;
    gap: 16px;
    width: 100%;
    min-height: 48px;
    padding: 4px 16px;
    border-radius: 12px;
    text-align: start;
  }
  .row-icon {
    display: flex;
    color: var(--state-icon-color, var(--secondary-text-color));
  }
  .row-icon svg {
    width: 24px;
    height: 24px;
    fill: currentColor;
  }
  .name {
    flex: 1;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .state {
    /* On a phone, a long state gives way before the name does. */
    max-width: 50%;
    overflow: hidden;
    text-overflow: ellipsis;
    color: var(--secondary-text-color);
    white-space: nowrap;
  }
  .close:hover,
  .row:hover,
  .details:hover {
    background: var(--secondary-background-color, rgb(0 0 0 / 6%));
  }
  .close:focus-visible,
  .row:focus-visible,
  .details:focus-visible {
    outline: 2px solid var(--primary-color);
    outline-offset: -2px;
  }
  .empty {
    margin: 8px 24px 16px;
    color: var(--secondary-text-color);
  }
  footer {
    display: flex;
    justify-content: flex-end;
    padding: 8px 16px 16px;
  }
  .details {
    padding: 8px 16px;
    border-radius: 20px;
    /* The primary colour of the default theme is 3.1 to 1 on white. */
    color: var(--ha-color-text-link, var(--primary-color));
    font-weight: var(--ha-font-weight-medium, 500);
  }
`;let c=e(`header`),l=e(`h2`);l.id=`spook-list-title`;let u=e(`button`,`close`);u.append(Object.assign(document.createElement(`ha-icon`),{icon:`mdi:close`})),c.append(l,u);let d=e(`div`,`body`);o.append(s,c,d);let f=!1,p=()=>{f||(f=!0,o.open&&o.close(),o.remove(),a())},m=e=>()=>{p(),e()},h=n=>{let r=e(`li`),a=n.select?e(`button`,`row`):e(`div`,`row`);return a.dataset.key=n.key,a.append(t(n.icon,i),e(`span`,`name`,n.name)),n.state&&a.append(e(`span`,`state`,n.state)),n.select&&a.addEventListener(`click`,()=>{let e=i.rows.find(e=>e.key===n.key)?.select;e&&m(e)()}),r.append(a),r},g=``,_=t=>{i=t,u.setAttribute(`aria-label`,i.closeLabel);let a=(e=>JSON.stringify([e.title,e.empty,e.footer?.label,e.rows.map(e=>[e.key,!!e.select,e.name,e.state,e.icon])]))(i);if(a===g)return;g=a;let o=r.activeElement,s=o instanceof HTMLElement&&d.contains(o)?o.dataset.key??``:void 0;l.textContent=i.title;let c=[];if(i.rows.length){let t=e(`ul`);t.append(...i.rows.map(h)),c.push(t)}else c.push(e(`p`,`empty`,i.empty??``));if(i.footer){let t=e(`footer`),r=e(`button`,`details`,i.footer.label);r.dataset.key=n,r.addEventListener(`click`,()=>{i.footer&&m(i.footer.select)()}),t.append(r),c.push(t)}let f=d.querySelector(`ul`)?.scrollTop??0;d.replaceChildren(...c);let p=d.querySelector(`ul`);p&&(p.scrollTop=f),s!==void 0&&([...d.querySelectorAll(`button`)].find(e=>e.dataset.key===s)??u).focus()};return u.addEventListener(`click`,p),o.addEventListener(`close`,p),o.addEventListener(`click`,e=>{e.target===o&&p()}),_(i),r.append(o),o.showModal(),{update:_,close:p}};export{r as showList};