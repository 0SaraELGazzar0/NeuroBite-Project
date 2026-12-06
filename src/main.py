#from Search.uninformed.uninformed import run_search
#
#result = run_search(
#    ["eggs", "oil", "cheese"],
#    "BFS"
#)
#
#chart = result["graphviz_chart"]
#
#if chart is not None:
#    chart.render("search_tree", format="png", view=True)
#    print("Chart generated successfully!")
#else:
#    print("No chart was generated.")
#
#print("Goal:", result["goal_dish"])
#print("Explored:", result["nodes_explored"])


from Search.informed.informed import (
    uniform_cost_search,
    a_star_search
)


ingredients = [
    "flour",
    "water",
    "oil",
    "tomato",
    "garlic",
    "cheese"
]


def test_algorithm(name, search_function):
    print(f"\n{'=' * 50}")
    print(f"Testing {name}")
    print("=" * 50)

    result = search_function(ingredients)

    print("Algorithm:", result["algorithm"])
    print("Goal Dish:", result["goal_dish"])
    print("Steps:", result["steps"])
    print("Total Cost:", result["total_cost"])
    print("Nodes Explored:", result["nodes_explored"])
    print("Nodes Generated:", result["nodes_generated"])
    print("Execution Time:", result["time_ms"], "ms")

    chart = result["graphviz_chart"]

    if chart is not None:
        chart.render(
            filename=f"{name}_search_tree",
            format="png",
            view=True,
            cleanup=True
        )
        print(f"{name} chart generated successfully!")

    else:
        print("Chart generation failed!")


# Test UCS
test_algorithm("UCS", uniform_cost_search)

# Test A*
test_algorithm("A_STAR", a_star_search)


