import random
import tkinter as tk
from tkinter import ttk

# =========================
# 설정
# =========================

# ver3: 하이픈(-)과 아포스트로피(' ’)를 단어 안의 글자로 인식
#       (예: well-known, don't 가 쪼개지지 않고 한 단어로 추출됨)
ALLOWED_CHARS = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ[]~ -'’")

# 단어/구의 앞뒤에만 붙어 있으면 떼어낼 문자 (예: "apple -" → "apple")
EDGE_CHARS = " -'’"


def clean_phrase(raw: str) -> str:
    return raw.strip(EDGE_CHARS).lower()

# =========================
# 추출 로직
# =========================

def extract_unique_phrases(text: str) -> list[str]:
    phrases = []
    buf = []

    def flush():
        phrase_raw = "".join(buf).strip(EDGE_CHARS)
        # ✅ 영어 알파벳이 1개 이상 있을 때만 추출
        if phrase_raw and any(("a" <= c.lower() <= "z") for c in phrase_raw):
            phrases.append(phrase_raw.lower())
        buf.clear()

    for ch in text:
        if ch in ALLOWED_CHARS:
            buf.append(ch)
        else:
            flush()

    flush()

    seen = set()
    uniq = []
    for p in phrases:
        if p not in seen:
            seen.add(p)
            uniq.append(p)

    return uniq


# =========================
# GUI
# =========================

class WordToolApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("영단어 랜덤화 프로그램 ver.3")
        self.geometry("920x800")

        self.extracted_words = []

        top = ttk.Frame(self, padding=10)
        top.pack(fill="x")

        ttk.Button(top, text="추출 / 셔플", command=self.run).pack(side="left")
        ttk.Button(top, text="결과 복사", command=self.copy_result).pack(side="left", padx=(8, 0))
        ttk.Button(top, text="초기화", command=self.reset).pack(side="left", padx=(8, 0))

        self.status_message = tk.StringVar()
        ttk.Label(
            top,
            textvariable=self.status_message,
            foreground="green",
            font=("Arial", 10, "bold"),
        ).pack(side="left", padx=(20, 0))

        ttk.Label(self, text="입력 (전체 문자열을 그대로 붙여넣기 하세요):").pack(anchor="w", padx=10)
        self.input_text = tk.Text(self, height=18, wrap="word")
        self.input_text.pack(fill="both", padx=10, pady=(0, 10))

        ttk.Label(self, text="출력 :").pack(anchor="w", padx=10)
        self.output_text = tk.Text(self, height=10, wrap="word")
        self.output_text.pack(fill="both", padx=10, pady=(0, 10))

        # 출력 하이라이트 (초록)
        self.output_text.tag_config(
            "highlight",
            background="#7CFC98",
            foreground="black"
        )

        # 입력 표시
        self.input_text.tag_config(
            "found",
            background="#B6E3FF"
        )
        self.input_text.tag_config(
            "missing",
            background="#FF5C5C",
            foreground="white"
        )

        ttk.Label(self, text="디버그 (최종개수가 30개가 맞는지 확인하세요):").pack(anchor="w", padx=10)
        self.debug_text = tk.Text(self, height=4, wrap="word")
        self.debug_text.pack(fill="both", padx=10, pady=(0, 10))

        ttk.Label(self, text="사용법 안내:").pack(anchor="w", padx=10)

        self.memo_text = tk.Text(
            self,
            height=7,
            wrap="word",
            background="#F5F5F5"
        )
        self.memo_text.pack(fill="both", padx=8, pady=(0, 7))

        # 읽기 전용 설정
        self.memo_text.insert(
            "1.0",
            "1) 입력칸에 이투스 영단어 출제마스터에서 복사한 단어/구 목록을 붙여넣습니다.\n"
            "2) [추출 / 셔플] 버튼을 누르면 영어 단어·구만 순서가 랜덤화 되어 추출됩니다.\n"
            "   이때, 한글과 숫자는 모두 자동으로 걸러지며 모든 글자가 소문자로 변환됩니다.\n"
            "   특수문자 []과 ~은 유지됩니다. 한개의 구는 하나로 인식됩니다.\n"
            "   하이픈(-)이나 아포스트로피(')로 이어진 단어(well-known, don't)도 한 단어로 인식됩니다.\n"
            "3) [결과 복사] 버튼을 사용하여 문제지 파일에 붙여넣습니다.\n"
            "**입력칸 또는 출력칸에서 단어를 클릭하면 반대쪽 칸에 하이라이트로 표시됩니다.(해당 단어가 제대로 추출되었는지 확인용)"
        )
        self.memo_text.config(state="disabled")


        # 이벤트 바인딩
        self.input_text.bind("<Button-1>", self.on_input_click)
        self.output_text.bind("<Button-1>", self.on_output_click)

    # =========================
    # 실행
    # =========================

    def run(self):
        raw = self.input_text.get("1.0", "end").strip()
        if not raw:
            self.show_status("원문을 입력하세요.")
            return

        self.extracted_words = extract_unique_phrases(raw)

        if not self.extracted_words:
            self.show_status("추출된 단어가 없습니다.")
            return

        random.shuffle(self.extracted_words)

        self.output_text.delete("1.0", "end")
        self.output_text.insert("1.0", ", ".join(self.extracted_words))

        self.debug_text.delete("1.0", "end")
        self.debug_text.insert(
            "1.0",
            f"최종 추출 개수 = {len(self.extracted_words)}"
        )

        self.show_status("추출 완료")

    # =========================
    # 클릭 처리 (공통)
    # =========================

    def get_phrase_at_index(self, widget, index):
        text = widget.get("1.0", "end-1c")
        abs_index = widget.count("1.0", index, "chars")[0]

        if abs_index >= len(text):
            return ""

        if text[abs_index] not in ALLOWED_CHARS:
            return ""

        start = abs_index
        while start > 0 and text[start - 1] in ALLOWED_CHARS:
            start -= 1

        end = abs_index
        while end < len(text) and text[end] in ALLOWED_CHARS:
            end += 1

        return clean_phrase(text[start:end])

    # -------------------------
    # 입력 클릭
    # -------------------------

    def on_input_click(self, event):
        if not self.extracted_words:
            return

        self.clear_highlights()

        index = self.input_text.index(f"@{event.x},{event.y}")
        phrase = self.get_phrase_at_index(self.input_text, index)

        if not phrase:
            return

        if phrase in self.extracted_words:
            self.highlight_in_output(phrase)
        else:
            self.highlight_missing_input(phrase)
            self.show_status(f"출력에 없는 단어: {phrase}")

    # -------------------------
    # 출력 클릭
    # -------------------------

    def on_output_click(self, event):
        if not self.extracted_words:
            return

        self.clear_highlights()

        index = self.output_text.index(f"@{event.x},{event.y}")
        phrase = self.get_phrase_at_index(self.output_text, index)

        if not phrase:
            return

        self.highlight_in_input(phrase)

    # =========================
    # 하이라이트
    # =========================

    def clear_highlights(self):
        self.output_text.tag_remove("highlight", "1.0", "end")
        self.input_text.tag_remove("found", "1.0", "end")
        self.input_text.tag_remove("missing", "1.0", "end")

    def highlight_in_output(self, phrase):
        start = "1.0"
        while True:
            pos = self.output_text.search(
                phrase, start, stopindex="end", nocase=True
            )
            if not pos:
                break
            end = f"{pos}+{len(phrase)}c"
            self.output_text.tag_add("highlight", pos, end)
            start = end

    def highlight_in_input(self, phrase):
        found = False
        start = "1.0"
        while True:
            pos = self.input_text.search(
                phrase, start, stopindex="end", nocase=True
            )
            if not pos:
                break
            end = f"{pos}+{len(phrase)}c"
            self.input_text.tag_add("found", pos, end)
            start = end
            found = True

        if not found:
            self.show_status(f"입력에 없는 단어: {phrase}")

    def highlight_missing_input(self, phrase):
        start = "1.0"
        while True:
            pos = self.input_text.search(
                phrase, start, stopindex="end", nocase=True
            )
            if not pos:
                break
            end = f"{pos}+{len(phrase)}c"
            self.input_text.tag_add("missing", pos, end)
            start = end

    # =========================
    # 기타
    # =========================

    def copy_result(self):
        out = self.output_text.get("1.0", "end").strip()
        if out:
            self.clipboard_clear()
            self.clipboard_append(out)
            self.show_status("복사 완료")

    def reset(self):
        self.input_text.delete("1.0", "end")
        self.output_text.delete("1.0", "end")
        self.debug_text.delete("1.0", "end")
        self.extracted_words = []
        self.clear_highlights()
        self.show_status("초기화 완료")

    def show_status(self, msg):
        self.status_message.set(msg)

# =========================
# 실행
# =========================

if __name__ == "__main__":
    app = WordToolApp()
    try:
        ttk.Style().theme_use("clam")
    except Exception:
        pass
    app.mainloop()
