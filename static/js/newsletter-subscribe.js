(function () {
  function getCookie(name) {
    var value = "; " + document.cookie;
    var parts = value.split("; " + name + "=");
    if (parts.length === 2) {
      return parts.pop().split(";").shift();
    }
    return "";
  }

  document.addEventListener("DOMContentLoaded", function () {
    var form = document.getElementById("newsletter-form");
    if (!form) {
      return;
    }

    var button = form.querySelector("button[type='submit']");
    var feedback = form.querySelector(".newsletter-feedback");
    var defaultButtonText = button ? button.innerHTML : "Subscribe";

    form.addEventListener("submit", function (event) {
      event.preventDefault();

      var formData = new FormData(form);
      if (button) {
        button.disabled = true;
        button.innerHTML = "Submitting...";
      }

      fetch(form.action, {
        method: "POST",
        headers: {
          "X-CSRFToken": getCookie("csrftoken"),
        },
        body: formData,
      })
        .then(function (response) {
          return response.json().then(function (payload) {
            return { ok: response.ok, payload: payload };
          });
        })
        .then(function (result) {
          if (!feedback) {
            return;
          }
          feedback.style.display = "block";
          feedback.textContent = result.payload.message || (result.ok ? "Subscribed." : "Subscription failed.");
          feedback.style.color = result.ok ? "#b8ffb8" : "#ffd3d3";
          if (result.ok) {
            form.reset();
          }
        })
        .catch(function () {
          if (feedback) {
            feedback.style.display = "block";
            feedback.textContent = "Could not submit. Please try again.";
            feedback.style.color = "#ffd3d3";
          }
        })
        .finally(function () {
          if (button) {
            button.disabled = false;
            button.innerHTML = defaultButtonText;
          }
        });
    });
  });
})();
