/* Мінімалістичний клієнт API /allUkraine/ */
const API = "/allUkraine";

function token() {
  return localStorage.getItem("access") || "";
}

function headers(json = true) {
  const h = {};
  if (json) h["Content-Type"] = "application/json";
  if (token()) h["Authorization"] = "Bearer " + token();
  return h;
}

async function api(path, opts = {}) {
  const r = await fetch(API + path, {
    ...opts,
    headers: { ...headers(), ...(opts.headers || {}) },
  });
  const data = await r.json().catch(() => ({}));
  if (!r.ok) {
    throw new Error(
      data.detail || JSON.stringify(data) || r.status
    );
  }
  return data;
}

function showApp(me) {
  document.getElementById("auth").classList.add("hidden");
  document.getElementById("app").classList.remove("hidden");
  document.getElementById("me-line").textContent =
    me.username + " — " + (me.full_address || "");
}

document.getElementById("btn-login").onclick = async () => {
  const msg = document.getElementById("auth-msg");
  try {
    const data = await api("/auth/login/", {
      method: "POST",
      body: JSON.stringify({
        username: document.getElementById("username").value,
        password: document.getElementById("password").value,
      }),
    });
    localStorage.setItem("access", data.access);
    const me = await api("/me/");
    showApp(me);
    msg.textContent = "";
  } catch (e) {
    msg.textContent = "Помилка: " + e.message;
  }
};

document.getElementById("btn-logout").onclick = () => {
  localStorage.removeItem("access");
  location.reload();
};

document.querySelectorAll(".tabs button").forEach((btn) => {
  btn.onclick = () => {
    document.querySelectorAll(".tab").forEach((t) =>
      t.classList.add("hidden")
    );
    document
      .getElementById("tab-" + btn.dataset.tab)
      .classList.remove("hidden");
  };
});

document.getElementById("btn-search").onclick = async () => {
  const params = new URLSearchParams();
  ["region", "city", "street", "building", "corpus"].forEach((k) => {
    const el = document.getElementById("q-" + k);
    if (el && el.value.trim()) params.set(k, el.value.trim());
  });
  const box = document.getElementById("search-results");
  try {
    const data = await api("/search/?" + params.toString());
    box.innerHTML =
      "<p>Знайдено: " +
      data.count +
      "</p>" +
      (data.results || [])
        .map(
          (u) =>
            '<div class="item"><b>' +
            u.username +
            "</b> (id=" +
            u.id +
            ")<br/>" +
            (u.full_address || "") +
            "</div>"
        )
        .join("");
  } catch (e) {
    box.textContent = "Помилка: " + e.message;
  }
};

document.getElementById("btn-post").onclick = async () => {
  const text = document.getElementById("post-text").value;
  try {
    await api("/posts/", {
      method: "POST",
      body: JSON.stringify({ text }),
    });
    document.getElementById("post-text").value = "";
    loadPosts();
  } catch (e) {
    alert(e.message);
  }
};

async function loadPosts() {
  const box = document.getElementById("posts-list");
  try {
    const data = await api("/posts/?scope=building");
    const list = data.results || data;
    box.innerHTML = (list || [])
      .map(
        (p) =>
          '<div class="item"><b>' +
          p.author.username +
          "</b><br/>" +
          p.text +
          "</div>"
      )
      .join("");
  } catch (e) {
    box.textContent = e.message;
  }
}

document.getElementById("btn-pm").onclick = async () => {
  try {
    await api("/messages/", {
      method: "POST",
      body: JSON.stringify({
        recipient_id: Number(
          document.getElementById("pm-id").value
        ),
        text: document.getElementById("pm-text").value,
      }),
    });
    document.getElementById("pm-text").value = "";
    loadPm();
  } catch (e) {
    alert(e.message);
  }
};

async function loadPm() {
  const box = document.getElementById("pm-list");
  try {
    const data = await api("/conversations/");
    box.innerHTML = (data.results || [])
      .map(
        (c) =>
          '<div class="item"><b>' +
          c.user.username +
          "</b> (id=" +
          c.user.id +
          ")<br/>" +
          c.last_message.text +
          "</div>"
      )
      .join("");
  } catch (e) {
    box.textContent = e.message;
  }
}

document.getElementById("btn-tg-link").onclick = async () => {
  const msg = document.getElementById("tg-msg");
  try {
    const data = await api("/telegram/link/", {
      method: "POST",
      body: JSON.stringify({
        telegram_id: Number(
          document.getElementById("tg-id").value
        ),
      }),
    });
    msg.textContent =
      "Привʼязано: " + data.telegram_id;
  } catch (e) {
    msg.textContent = "Помилка: " + e.message;
  }
};

document.getElementById("btn-tg-unlink").onclick = async () => {
  const msg = document.getElementById("tg-msg");
  try {
    await api("/telegram/link/", { method: "DELETE" });
    msg.textContent = "Telegram відвʼязано";
  } catch (e) {
    msg.textContent = "Помилка: " + e.message;
  }
};

// Авто-вхід, якщо є токен
(async () => {
  if (!token()) return;
  try {
    const me = await api("/me/");
    showApp(me);
  } catch (_) {
    localStorage.removeItem("access");
  }
})();
