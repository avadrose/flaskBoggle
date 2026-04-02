"use strict";

class BoggleGame {
  constructor() {
    this.score = 0;
    this.seconds = 60;
    this.guessedWords = new Set();
    this.timer = null;

    this.$form = $("#guess-form");
    this.$wordInput = $("#word");
    this.$message = $("#message");
    this.$score = $("#score");
    this.$timer = $("#timer");
    this.$guesses = $("#guesses");
    this.$highScore = $("#high-score");
    this.$gamesPlayed = $("#games-played");

    this.startGame();
    this.$form.on("submit", this.handleSubmit.bind(this));
  }

  startGame() {
    this.timer = setInterval(this.countdown.bind(this), 1000);
  }

  async handleSubmit(evt) {
    evt.preventDefault();

    const word = this.$wordInput.val().trim();

    if (!word || this.seconds <= 0) return;

    if (this.guessedWords.has(word)) {
      this.showMessage(`"${word}" was already guessed.`);
      this.$wordInput.val("");
      return;
    }

    const response = await axios.get("/check-word", {
      params: { word: word }
    });

    const result = response.data.result;

    if (result === "ok") {
      this.guessedWords.add(word);
      this.score += word.length;
      this.$score.text(this.score);
      this.$guesses.append(`<li>${word}</li>`);
      this.showMessage(`"${word}" is a valid word!`);
    } else if (result === "not-on-board") {
      this.showMessage(`"${word}" is not on the board.`);
    } else if (result === "not-word") {
      this.showMessage(`"${word}" is not a valid dictionary word.`);
    }

    this.$wordInput.val("");
  }

  showMessage(msg) {
    this.$message.text(msg);
  }

  countdown() {
    this.seconds -= 1;
    this.$timer.text(this.seconds);

    if (this.seconds <= 0) {
      clearInterval(this.timer);
      this.endGame();
    }
  }

  async endGame() {
    this.$form.hide();
    this.showMessage(`Game over! Your final score is ${this.score}.`);

    const response = await axios.post("/post-score", {
      score: this.score
    });

    const gamesPlayed = parseInt(this.$gamesPlayed.text()) + 1;
    this.$gamesPlayed.text(gamesPlayed);

    if (response.data.brokeRecord) {
      this.$highScore.text(this.score);
      this.showMessage(`New record: ${this.score}!`);
    }
  }
}

const game = new BoggleGame();