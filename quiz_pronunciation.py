from __future__ import annotations

import random
import tkinter as tk
from tkinter import ttk, font
from dataclasses import dataclass


# ==========================================
# 1. 데이터 모델 및 로직 정의
# ==========================================

@dataclass(frozen=True)
class Word:
    term: str
    meaning: str
    pronunciation: str  # 발음 기호 (예: [ˈæpl])
    kor_pronounce: str  # 한글 발음 (예: 애플)


def normalize_answer(text: str) -> str:
    """사용자 입력값의 공백을 정리하고 소문자로 변환합니다."""
    return " ".join(text.strip().lower().split())


def check_answer(word: Word, user_input: str) -> bool:
    """정답 여부를 확인합니다."""
    return normalize_answer(user_input) == normalize_answer(word.meaning)


def draw_word(words: list[Word], rng: random.Random | None = None) -> Word:
    """단어 목록에서 무작위로 하나의 단어를 뽑습니다."""
    if not words:
        raise ValueError("Word list is empty")
    chooser = rng if rng is not None else random
    return chooser.choice(words)


# ==========================================
# 2. 퀴즈 단어 데이터셋 (발음 기호 & 한글 발음 추가)
# ==========================================

WORDS: list[Word] = [
    Word(term="apple", meaning="사과", pronunciation="[ˈæpl]", kor_pronounce="애플"),
    Word(term="book", meaning="책", pronunciation="[bʊk]", kor_pronounce="북"),
    Word(term="chair", meaning="의자", pronunciation="[tʃeə(r)]", kor_pronounce="체어"),
    Word(term="door", meaning="문", pronunciation="[dɔː(r)]", kor_pronounce="도어"),
    Word(term="flower", meaning="꽃", pronunciation="[ˈflaʊə(r)]", kor_pronounce="플라워"),
    Word(term="friend", meaning="친구", pronunciation="[frend]", kor_pronounce="프렌드"),
    Word(term="music", meaning="음악", pronunciation="[ˈmjuːzɪk]", kor_pronounce="뮤직"),
    Word(term="school", meaning="학교", pronunciation="[skuːl]", kor_pronounce="스쿨"),
    Word(term="summer", meaning="여름", pronunciation="[ˈsʌmə(r)]", kor_pronounce="서머"),
    Word(term="water", meaning="물", pronunciation="[ˈwɔːtə(r)]", kor_pronounce="워터"),
]


# ==========================================
# 3. GUI 애플리케이션 정의
# ==========================================

class VocabularyQuizApp:
    def __init__(self, root: tk.Tk, words: list[Word]) -> None:
        self.words = words
        self.rng = random.Random()
        self.current: Word | None = None
        self.checked = False
        self.score = 0
        self.total = 0

        # 단어별 예문 데이터베이스
        self.example_db = {
            "apple": "I eat an apple every morning.",
            "book": "She is reading a book.",
            "chair": "Please sit on the chair.",
            "door": "Please close the door.",
            "flower": "The flower is beautiful.",
            "friend": "He is my best friend.",
            "music": "I love listening to music.",
            "school": "I go to school by bus.",
            "summer": "I like summer very much.",
            "water": "Please drink some water."
        }

        # 기본 폰트 설정
        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="NanumGothic", size=12)

        root.title("Vocabulary Quiz")
        root.geometry("420x400")  # 화면 표시 영역에 맞게 창 크기 조절
        root.resizable(False, False)

        # 난이도 선택 기능
        ttk.Label(root, text="난이도 선택:").pack(pady=(10, 0))
        self.level_combo = ttk.Combobox(root, values=["All", "Easy", "Normal", "Hard"], state="readonly")
        self.level_combo.current(0)
        self.level_combo.pack(pady=5)
        
        self.level_label = ttk.Label(root, text="단어 난이도: [ All ]", foreground="purple")
        self.level_label.pack(pady=5)

        # 영단어 출력 레이블
        self.word_var = tk.StringVar(value="단어를 불러오는 중...")
        ttk.Label(root, text="영단어").pack(pady=(10, 4))
        ttk.Label(root, textvariable=self.word_var, font=("NanumGothic", 24)).pack()

        # [변경] 발음 표시 레이블 (영어 발음기호 | 한글 발음)
        self.pronounce_var = tk.StringVar(value="")
        ttk.Label(root, textvariable=self.pronounce_var, font=("NanumGothic", 12, "bold"), foreground="darkblue").pack(pady=5)

        # 예문 출력 레이블
        self.example_label = ttk.Label(root, text="", font=("NanumGothic", 11), foreground="gray")
        self.example_label.pack(pady=10)

        # 입력창
        self.answer_entry = ttk.Entry(root, font=("NanumGothic", 14))
        self.answer_entry.pack(pady=10, ipadx=6, ipady=4)

        # 채점 / 다음 버튼
        buttons = ttk.Frame(root)
        buttons.pack(pady=6)
        self.check_button = ttk.Button(buttons, text="채점", command=self.check_current)
        self.check_button.pack(side=tk.LEFT, padx=6)
        ttk.Button(buttons, text="다음", command=self.next_word).pack(side=tk.LEFT, padx=6)

        # 피드백 및 점수 레이블
        self.feedback_var = tk.StringVar(value="")
        self.score_var = tk.StringVar(value="Score: 0/0")
        ttk.Label(root, textvariable=self.feedback_var).pack(pady=8)
        ttk.Label(root, textvariable=self.score_var).pack()

        # 첫 번째 단어 시작
        self.next_word()

    def next_word(self) -> None:
        """다음 단어를 뽑아 화면을 갱신합니다."""
        self.current = draw_word(self.words, self.rng)
        self.word_var.set(self.current.term)
        
        # [변경] 발음 표시 업데이트 (예시: [ˈæpl] / 애플)
        display_pronounce = f"{self.current.pronunciation}  /  {self.current.kor_pronounce}"
        self.pronounce_var.set(display_pronounce)
        
        # 예문 업데이트
        example = self.example_db.get(self.current.term, "예문이 없습니다.")
        self.example_label.config(text=example)
        
        # 입력창 및 피드백 초기화
        self.answer_entry.delete(0, tk.END)
        self.feedback_var.set("")
        self.checked = False
        self.check_button.state(["!disabled"])
        self.answer_entry.focus()

    def check_current(self) -> None:
        """입력한 정답을 채점합니다."""
        if self.current is None or self.checked:
            return
        self.checked = True
        self.total += 1
        user_input = self.answer_entry.get()
        
        if check_answer(self.current, user_input):
            self.score += 1
            self.feedback_var.set("정답입니다!")
        else:
            self.feedback_var.set(f"오답입니다. 정답: {self.current.meaning}")
            
        self.score_var.set(f"Score: {self.score}/{self.total}")
        self.check_button.state(["disabled"])


# ==========================================
# 4. 프로그램 시작점
# ==========================================

def main() -> int:
    root = tk.Tk()
    VocabularyQuizApp(root, WORDS)
    root.mainloop()
    return 0


if __name__ == "__main__":
    main()
    