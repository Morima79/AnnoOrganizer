/* One shared return control, visible only after leaving the page header. */
(() => {
  const control = document.querySelector('.gallery-scroll-top');
  if (!control) return;
  const update = () => { control.hidden = window.scrollY < 300; };
  window.addEventListener('scroll', update, {passive: true});
  window.addEventListener('pageshow', update);
  update();
})();
