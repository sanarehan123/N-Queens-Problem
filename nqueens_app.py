import streamlit as st
import time
import copy

st.set_page_config(
    page_title="N-Queens Solver",
    page_icon="♟️",
    layout="centered",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #0f1626 0%, #1a2338 100%);
    }
    .chess-container {
        background: #0f1626;
        padding: 15px;
        border-radius: 16px;
        border: 3px solid #ffd700;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)

st.title("♟️ N-Queens Solver")
st.markdown("**Classic Backtracking | Mobile Friendly**")

# ====================== SIDEBAR ======================
with st.sidebar:
    st.header("🎮 Controls")
    N = st.slider("Board Size (N)", min_value=4, max_value=12, value=8, step=1)

    mode = st.radio("Mode", ["Single Solution (Animated)", "Find All Solutions"], horizontal=True)

    speed = st.slider(
        "Animation Speed",
        0.05, 1.0, 0.25, step=0.05,
        help="Slower = better for learning",
        disabled=(mode == "Find All Solutions"),
    )

    # Always render the cap input (just disabled when not in Find All mode).
    # Keeping it always in the widget tree avoids a Streamlit re-run race
    # where MAX_SOLUTIONS would be missing on the first run after mode switch.
    MAX_SOLUTIONS = st.number_input(
        "Solution cap (0 = unlimited)",
        min_value=0, max_value=10000, value=100, step=50,
        help="Large N produces thousands of solutions; cap prevents hangs.",
        disabled=(mode != "Find All Solutions"),
    )

    st.divider()
    st.markdown("**3 Constraints checked per cell:**")
    st.markdown("""
    • Same **Column**  
    • **Left Diagonal** (↖)  
    • **Right Diagonal** (↗)
    """)


# ====================== HELPERS ======================
def is_safe(board: list, row: int, col: int, n: int) -> bool:
    """Return True if placing a queen at (row, col) is safe."""
    for i in range(row):
        if board[i][col] == 1:
            return False
    i, j = row - 1, col - 1
    while i >= 0 and j >= 0:
        if board[i][j] == 1:
            return False
        i -= 1
        j -= 1
    i, j = row - 1, col + 1
    while i >= 0 and j < n:
        if board[i][j] == 1:
            return False
        i -= 1
        j += 1
    return True


def display_board(board: list, n: int, highlight: tuple = None) -> None:
    """
    Render the board using a pure HTML/CSS grid.

    FIX: The original used st.columns(n) which Streamlit collapses into vertical
    strips on narrow mobile screens, producing the 'horizontal stripes' bug seen
    in the screenshot.  A CSS grid lives entirely in one st.markdown() call and
    is completely immune to Streamlit's responsive column behaviour.
    """
    cells_html = ""
    for i in range(n):
        for j in range(n):
            if board[i][j] == 1:
                bg = "#b58863" if (i + j) % 2 != 0 else "#f0d9b5"
                cells_html += (
                    '<div style="background:{}; display:flex; align-items:center; '
                    'justify-content:center; border:1px solid #333; border-radius:3px; '
                    'font-size:clamp(0.8rem, 3.5vw, 1.6rem);">&#x1F451;</div>'.format(bg)
                )
            else:
                if highlight and highlight == (i, j):
                    bg = "#00ff88"
                else:
                    bg = "#f0d9b5" if (i + j) % 2 == 0 else "#b58863"
                cells_html += (
                    '<div style="background:{}; border:1px solid #333; '
                    'border-radius:3px;"></div>'.format(bg)
                )

    board_html = """
    <div class="chess-container">
        <h3 style="text-align:center; color:#ffd700; margin-bottom:12px;">{n} &times; {n} Board</h3>
        <div style="
            display: grid;
            grid-template-columns: repeat({n}, 1fr);
            grid-template-rows: repeat({n}, 1fr);
            aspect-ratio: 1 / 1;
            width: 100%;
            max-width: 520px;
            margin: 0 auto;
            gap: 2px;
        ">
            {cells}
        </div>
    </div>
    """.format(n=n, cells=cells_html)

    st.markdown(board_html, unsafe_allow_html=True)


# ====================== SOLVERS ======================
def solve_animated(board: list, row: int, n: int, placeholder, anim_speed: float) -> bool:
    """Animate backtracking; stop and return True on first complete solution."""
    if row == n:
        return True

    for col in range(n):
        if is_safe(board, row, col, n):
            board[row][col] = 1
            with placeholder:
                display_board(board, n, highlight=(row, col))
            time.sleep(anim_speed)

            if solve_animated(board, row + 1, n, placeholder, anim_speed):
                return True

            board[row][col] = 0
            with placeholder:
                display_board(board, n, highlight=(row, col))
            time.sleep(anim_speed * 0.6)

    return False


def solve_all(board: list, row: int, n: int, solutions: list, max_solutions: int) -> None:
    """
    Pure backtracker with no animation — collect every solution up to max_solutions.
    cap=0 means unlimited.
    """
    if max_solutions and len(solutions) >= max_solutions:
        return

    if row == n:
        solutions.append(copy.deepcopy(board))
        return

    for col in range(n):
        if is_safe(board, row, col, n):
            board[row][col] = 1
            solve_all(board, row + 1, n, solutions, max_solutions)
            board[row][col] = 0  # backtrack


# ====================== MAIN ======================
if st.button("🚀 Start Solving", type="primary", use_container_width=True):
    board = [[0] * N for _ in range(N)]

    if mode == "Single Solution (Animated)":
        placeholder = st.empty()
        start = time.time()
        found = solve_animated(board, 0, N, placeholder, speed)
        duration = time.time() - start

        placeholder.empty()  # clear live board before final clean render

        if found:
            st.success(f"✅ Solution found in **{duration:.2f}s**!")
            display_board(board, N)
            st.balloons()
        else:
            st.error("No solution exists for this board size.")

    else:  # Find All Solutions
        solutions = []
        cap = int(MAX_SOLUTIONS)  # 0 = unlimited

        progress = st.progress(0, text="Searching…")
        start = time.time()
        solve_all(board, 0, N, solutions, cap)
        duration = time.time() - start
        progress.empty()

        capped = cap and len(solutions) >= cap
        suffix = f" (capped at {cap})" if capped else ""
        st.success(f"Found **{len(solutions)}** solutions{suffix} in {duration:.2f}s.")

        if solutions:
            idx = st.slider("Browse Solutions", 1, len(solutions), 1) - 1
            display_board(solutions[idx], N)

st.caption("---\nMobile Friendly N-Queens Solver | Task 3")





