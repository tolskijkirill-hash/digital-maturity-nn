from pathlib import Path

p = Path("/app/app/templates/survey.html")
s = p.read_text(encoding="utf-8")
marker = "<!-- INN_PRECHECK_V1 -->"
if marker not in s:
    js = r"""
<!-- INN_PRECHECK_V1 -->
<script>
(function () {
  function checksum(digits, weights) {
    let sum = 0;
    for (let i = 0; i < weights.length; i++) sum += Number(digits[i]) * weights[i];
    return (sum % 11) % 10;
  }
  function validInn(raw) {
    const v = String(raw || "").replace(/\\D/g, "");
    if (v.length === 10) return checksum(v, [2,4,10,3,5,9,4,6,8]) === Number(v[9]);
    if (v.length === 12) {
      const c1 = checksum(v, [7,2,4,10,3,5,9,4,6,8]);
      const c2 = checksum(v, [3,7,2,4,10,3,5,9,4,6,8,0]);
      return c1 === Number(v[10]) && c2 === Number(v[11]);
    }
    return false;
  }
  function init() {
    const inn = document.querySelector('input[name="inn"], input#inn, input[name="company_inn"]');
    if (!inn) return;
    const form = inn.form || inn.closest("form");
    if (!form) return;
    inn.setAttribute("inputmode", "numeric");
    inn.setAttribute("autocomplete", "off");
    inn.setAttribute("maxlength", "12");
    let note = document.getElementById("inn-precheck-message");
    if (!note) {
      note = document.createElement("div");
      note.id = "inn-precheck-message";
      note.setAttribute("role", "status");
      note.setAttribute("aria-live", "polite");
      note.style.cssText = "margin-top:6px;font-size:13px;line-height:1.4;color:#b42318";
      inn.insertAdjacentElement("afterend", note);
    }
    function check(showEmpty) {
      const digits = inn.value.replace(/\\D/g, "");
      const ok = validInn(digits);
      if (ok) {
        note.textContent = "ИНН проверен по контрольным цифрам.";
        note.style.color = "#167647";
        inn.setCustomValidity("");
        inn.setAttribute("aria-invalid", "false");
      } else {
        note.textContent = digits.length === 0 && !showEmpty
          ? "Введите ИНН предприятия, чтобы продолжить."
          : "Проверьте ИНН: введите 10 или 12 цифр без ошибок. Продолжить опрос можно только после проверки контрольных цифр.";
        note.style.color = "#b42318";
        inn.setCustomValidity("Введите корректный ИНН (проверка контрольных цифр).");
        inn.setAttribute("aria-invalid", "true");
      }
      return ok;
    }
    inn.addEventListener("input", function () {
      inn.value = inn.value.replace(/\\D/g, "").slice(0, 12);
      check(false);
    });
    inn.addEventListener("blur", function () { check(true); });
    form.addEventListener("submit", function (event) {
      if (!check(true)) {
        event.preventDefault();
        event.stopImmediatePropagation();
        inn.focus();
        inn.reportValidity();
      }
    }, true);
    form.addEventListener("click", function (event) {
      const button = event.target.closest("button, input[type=submit], input[type=button]");
      if (!button) return;
      const label = (button.innerText || button.value || button.getAttribute("aria-label") || "").trim().toLowerCase();
      const advances = /далее|начать|продолжить|перейти|следующ/.test(label);
      if (advances && !check(true)) {
        event.preventDefault();
        event.stopImmediatePropagation();
        inn.focus();
      }
    }, true);
    check(false);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
</script>
"""
    if "{% endblock %}" in s:
        s = s.replace("{% endblock %}", js + "\n{% endblock %}", 1)
    else:
        s += "\n" + js
    p.write_text(s, encoding="utf-8")
