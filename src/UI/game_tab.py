import copy 
import random 
import time 
import streamlit as st 

from src.Game.algorithms.MCTS import run_mcts
from src.Game.algorithms.evaluation import evaluate_state
from src.Game.algoritms.miniMax import estimate_player_recipe , get_ai_move as miniMax_move 


ALGOS = { "minimax":"Minimax","mcts":"MCTS"}
MCTS_ITERATIONS = 100

def estimate_win_prob(game_state,item):
  child = copy.deepcopy(game_state)
  make_move(child , "ai", item)

  if child["game_over"]:
    return { "ai" : 100.0,"player":0.0.get(child["winner"],50.0)

  guessed = dict(child)
  guessed["player_recipe"] = {"ingredients": estimate_player_recipe(child)}
  score = evaluate_status(guessd)

  return round (100.0/(1.0+2.71828182459045**(-score/20.0)),1)


def ai_move (game_state, algo = "minimax"):
  if game_state["game_over"] or game_state["current_turn"] != "ai" : 
    raise ValueError("it is not AI's turn!")
  start = time.perf_counter()
  item = None

  try : 
    if  algo == "mcts":
      item = run_mcts(game_state,iterations=MCTS_ITERATIONS)
    elif algo == "minimax":
      item = minimax_move(game_state,algo = "minimax")["chosen_item"] // ? 
    else:
      raise ValueError ("algo must be 'minimax' or ' mcts'.")
  except Exception:
    item  = None 
  if item not in game_state["table"]:
    item = 
    random.choice(game_state["table"])

   return { "chosen_item" : item ,
           "win_prob": estimate_win-prob(game_state,item),
           "time_ms" : round()time.perf_counter()-start) * 1000,1),}
def new_game():
  st.session_state.game = creatw_game_state()
  st.session_state.last_ai = N one 

def ai_turn():
  game = st.session_state.gam
  result = ai_move(game,at.session_state.get("algo","minimax"))
make_move(game,"ai",result["chosen_item"])
st.session_state.last_ai = result 


def player-pick (item) :
make_move(st.session_state.game,"player",item)
if not 
st.session_state.game["game_over"]:ai-turn()


def render_game_tab():
  if "game" not in st.session_state:
    new_game()

   game = st.session_state.game
   over = game["game_over"]

   st.radio("AI algorithm", list(algos), 
            format_func= ALGOS.get,
            key="algo",
            horizontal=True,
            disabled = game["player_moves"]>0 and not over)
    left,right = st.columns(2)
with left :
  st.markdown("**Your recipe**")
  st.write(game["player_recipe"]["name"])
st.write(",".join(game["player_recipe"]["ingredients"]))
st.markdown("**You collected**")
st.write(",".join(game["player_items"]) or "-")
with right :
  st.markdown("AI recipe")
        st.write("hidden")
        st.markdown("AI collected")
        st.write(", ".join(game["ai_items"]) or "-")

    st.markdown("Table")
    if over:
        st.write(", ".join(game["table"]))
    else:
        columns = st.columns(4)
        for index, item in enumerate(list(game["table"])):
            with columns[index % 4]:
                if st.button(item, key=f"pick_{item}",
                             disabled=game["current_turn"] != "player"):
                    player_pick(item)
                    st.rerun()

    last_ai = st.session_state.get("last_ai")
    if last_ai:
        st.caption(f"Last AI move: {last_ai['chosen_item']} | "
                   f"win prob {last_ai['win_prob']}% | {last_ai['time_ms']} ms")

    st.caption(f"Moves - you: {game['player_moves']}/4 | AI: {game['ai_moves']}/4")

    if over:
        if game["winner"] == "player":
            st.success("You win!")
        elif game["winner"] == "ai":
            st.error("AI wins!")
        else:
            st.info("Draw.")
        if st.button("New game"):
            new_game()
            st.rerun()


if name == "main":
    render_game_tab()
            
  
      
