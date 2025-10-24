async function sendMessage() {
  const userInput = document.getElementById("userInput");
  const message = userInput.value.trim();
  const chatBox = document.getElementById("chatBox");

  if (message === "") return;

  // Tampilkan pesan user
  chatBox.innerHTML += `<p class="user-msg"><strong>Anda:</strong> ${message}</p>`;
  userInput.value = "";

  try {
    console.log(message);
    const response = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: message }),
    });

    if (!response.ok) throw new Error("Server error");

    const data = await response.json();
    chatBox.innerHTML += `<p class="bot-msg"><strong>Bot:</strong> ${data.reply}</p>`;
  } catch (error) {
    chatBox.innerHTML += `<p class="bot-msg error">[Error] Gagal menghubungi server.</p>`;
    console.log(error.message);
  }

  chatBox.scrollTop = chatBox.scrollHeight;
}

function handleKey(e) {
  if (e.key === "Enter") sendMessage();
}
