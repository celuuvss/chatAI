document
  .getElementById("sopForm")
  .addEventListener("submit", async function (e) {
    e.preventDefault();

    const formData = new FormData(this);

    const response = await fetch("/submit", {
      method: "POST",
      body: formData,
    });

    const result = await response.json();
    const msg = document.getElementById("result");

    if (response.ok) {
      msg.style.color = "green";
      msg.textContent = result.message;
      this.reset();
    } else {
      msg.style.color = "red";
      msg.textContent = "Gagal menambahkan SOP: " + result.error;
    }
  });
