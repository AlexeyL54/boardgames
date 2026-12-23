function boardgamesApp() {
  return {
    apiBase: "",
    games: [],
    total: 0,
    page: 1,
    pageSize: 12,
    gamesError: "",
    report: [],
    filters: { q: "", players: "", max_duration: "", difficulty: "" },
    loading: { games: false, report: false },
    busy: { save: false, delete: false },
    modal: null,
    form: {},
    genreInput: "",
    pendingDelete: null,
    picker: { players: "", max_duration: "", difficulty: "" },
    toasts: [],
    toastId: 0,

    async init() {
      await Promise.all([this.loadGames(), this.loadReport()]);
    },

    async request(path, options = {}) {
      const response = await fetch(`${this.apiBase}${path}`, {
        ...options,
        headers: {
          ...(options.body ? { "Content-Type": "application/json" } : {}),
          ...options.headers,
        },
      });
      if (!response.ok) {
        let message = `Ошибка запроса (${response.status})`;
        try {
          const body = await response.json();
          if (typeof body.detail === "string") message = body.detail;
          else if (Array.isArray(body.detail))
            message = body.detail
              .map((x) => x.msg || JSON.stringify(x))
              .join("; ");
          else if (body.error?.message) message = body.error.message;
          else if (body.message) message = body.message;
        } catch (_) {}
        throw new Error(message);
      }
      if (response.status === 204) return null;
      const type = response.headers.get("content-type") || "";
      return type.includes("application/json") ? response.json() : null;
    },

    async loadGames() {
      this.loading.games = true;
      this.gamesError = "";
      try {
        const params = new URLSearchParams({
          limit: String(this.pageSize),
          offset: String((this.page - 1) * this.pageSize),
        });
        if (this.filters.q.trim()) params.set("q", this.filters.q.trim());
        if (this.filters.players) params.set("players", this.filters.players);
        if (this.filters.max_duration)
          params.set("max_duration", this.filters.max_duration);
        if (this.filters.difficulty)
          params.set("difficulty", this.filters.difficulty);
        const data = await this.request(`/api/games?${params}`);
        const items = Array.isArray(data)
          ? data
          : (data?.items ?? data?.games ?? []);
        if (!Array.isArray(items))
          throw new Error("API вернул неожиданный формат списка игр");
        this.games = items;
        this.total = Number(data?.total ?? data?.count ?? items.length);
      } catch (error) {
        this.games = [];
        this.total = 0;
        this.gamesError = error.message;
        this.notify(`Не удалось загрузить игры: ${error.message}`, "error");
      } finally {
        this.loading.games = false;
      }
    },

    async loadReport() {
      this.loading.report = true;
      try {
        const data = await this.request("/api/reports/difficulty");
        const source = Array.isArray(data)
          ? data
          : (data?.items ?? data?.distribution ?? data?.results ?? []);
        this.report = source.map((item) => ({
          label:
            item.label ||
            item.difficulty ||
            item.name ||
            item.level ||
            "Не указано",
          count: Number(
            item.count ?? item.game_count ?? item.total ?? item.value ?? 0,
          ),
          percent: 0,
        }));
        const sum = this.report.reduce((n, item) => n + item.count, 0);
        this.report.forEach(
          (item) =>
            (item.percent = sum ? Math.round((item.count / sum) * 100) : 0),
        );
      } catch (error) {
        this.report = [];
        this.notify(`Не удалось загрузить отчёт: ${error.message}`, "error");
      } finally {
        this.loading.report = false;
      }
    },

    applyFilters() {
      this.page = 1;
      this.loadGames();
    },
    resetFilters() {
      this.filters = { q: "", players: "", max_duration: "", difficulty: "" };
      this.page = 1;
      this.loadGames();
    },
    changePage(delta) {
      this.page += delta;
      this.loadGames();
      window.scrollTo({ top: 0, behavior: "smooth" });
    },

    emptyForm() {
      return {
        id: null,
        title: "",
        description: "",
        min_players: 1,
        max_players: 4,
        duration_minutes: 60,
        difficulty: "medium",
        genres: [],
        attributes: [],
      };
    },
    openCreate() {
      this.form = this.emptyForm();
      this.genreInput = "";
      this.modal = "game";
    },
    openEdit(game) {
      const attributes = Array.isArray(game.attributes)
        ? game.attributes
        : Object.entries(game.attributes || {}).map(([name, value]) => ({
            name,
            value: String(value ?? ""),
          }));
      this.form = {
        ...this.emptyForm(),
        ...game,
        id: game.id ?? game._id,
        genres: Array.isArray(game.genres) ? [...game.genres] : [],
        attributes: attributes.map((item) => ({
          name: String(item.name ?? item.key ?? ""),
          value: String(item.value ?? ""),
        })),
      };
      this.genreInput = "";
      this.modal = "game";
    },
    addGenre() {
      const genre = this.genreInput.trim();
      if (!genre) return;
      if (!this.form.genres.some((item) => item.toLowerCase() === genre.toLowerCase())) {
        this.form.genres.push(genre);
      }
      this.genreInput = "";
    },
    removeGenre(index) {
      this.form.genres.splice(index, 1);
    },
    addAttribute() {
      this.form.attributes.push({ name: "", value: "" });
    },
    removeAttribute(index) {
      this.form.attributes.splice(index, 1);
    },
    attributeEntries(attributes) {
      if (Array.isArray(attributes)) {
        return attributes
          .map((item) => ({
            name: String(item?.name ?? item?.key ?? "").trim(),
            value: String(item?.value ?? "").trim(),
          }))
          .filter((item) => item.name && item.value);
      }
      if (attributes && typeof attributes === "object") {
        return Object.entries(attributes)
          .map(([name, value]) => ({
            name: String(name).trim(),
            value: String(value ?? "").trim(),
          }))
          .filter((item) => item.name && item.value);
      }
      return [];
    },
    closeModal() {
      this.modal = null;
      this.pendingDelete = null;
    },

    async saveGame() {
      if (this.busy.save) return;
      if (Number(this.form.min_players) > Number(this.form.max_players)) {
        this.notify(
          "Минимальное число игроков не может быть больше максимального.",
          "error",
        );
        return;
      }
      this.busy.save = true;
      const payload = {
        title: this.form.title.trim(),
        description: this.form.description || "",
        min_players: Number(this.form.min_players),
        max_players: Number(this.form.max_players),
        duration_minutes: Number(this.form.duration_minutes),
        difficulty: this.form.difficulty,
        genres: [...new Set(
          (this.form.genres || [])
            .map((genre) => String(genre).trim())
            .filter(Boolean),
        )],
        attributes: (this.form.attributes || [])
          .map((item) => ({
            name: String(item.name || "").trim(),
            value: String(item.value || "").trim(),
          }))
          .filter((item) => item.name && item.value),
      };
      try {
        if (this.form.id)
          await this.request(`/api/games/${encodeURIComponent(this.form.id)}`, {
            method: "PATCH",
            body: JSON.stringify(payload),
          });
        else
          await this.request("/api/games", {
            method: "POST",
            body: JSON.stringify(payload),
          });
        this.closeModal();
        this.notify(this.form.id ? "Игра обновлена." : "Игра добавлена.");
        await Promise.all([this.loadGames(), this.loadReport()]);
      } catch (error) {
        this.notify(`Не удалось сохранить игру: ${error.message}`, "error");
      } finally {
        this.busy.save = false;
      }
    },

    askDelete(game) {
      this.pendingDelete = game;
      this.modal = "confirm";
    },
    async deleteGame() {
      if (!this.pendingDelete || this.busy.delete) return;
      this.busy.delete = true;
      try {
        const id = this.pendingDelete.id ?? this.pendingDelete._id;
        await this.request(`/api/games/${encodeURIComponent(id)}`, {
          method: "DELETE",
        });
        this.closeModal();
        this.notify("Игра удалена из коллекции.");
        if (this.games.length === 1 && this.page > 1) this.page--;
        await Promise.all([this.loadGames(), this.loadReport()]);
      } catch (error) {
        this.notify(`Не удалось удалить игру: ${error.message}`, "error");
      } finally {
        this.busy.delete = false;
      }
    },

    difficultyLabel(value) {
      const key = String(value ?? "").toLowerCase();
      return (
        {
          easy: "Лёгкая",
          beginner: "Лёгкая",
          low: "Лёгкая",
          medium: "Средняя",
          moderate: "Средняя",
          normal: "Средняя",
          hard: "Сложная",
          advanced: "Сложная",
          high: "Сложная",
        }[key] ||
        value ||
        "Не указана"
      );
    },

    difficultyClass(value) {
      const key = String(value ?? "").toLowerCase();
      if (["easy", "beginner", "low"].includes(key)) return "difficulty-easy";
      if (["medium", "moderate", "normal"].includes(key))
        return "difficulty-medium";
      if (["hard", "advanced", "high"].includes(key)) return "difficulty-hard";
      return "difficulty-unknown";
    },
    playersText(game) {
      return `${game.min_players ?? "—"}–${game.max_players ?? "—"}`;
    },

    durationText(game) {
      const value =
        game.duration_minutes ??
        game.max_duration ??
        game.duration ??
        game.play_time ??
        game.playing_time;
      return value ? `${value} мин.` : "—";
    },

    notify(message, type = "success") {
      const id = ++this.toastId;
      this.toasts.push({ id, message, type });
      window.setTimeout(() => {
        this.toasts = this.toasts.filter((item) => item.id !== id);
      }, 3800);
    },
  };
}

document.addEventListener("alpine:init", () => {
  Alpine.data("boardgamesApp", boardgamesApp);
});
