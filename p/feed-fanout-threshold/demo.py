for followers, posts, opens in [(100, 2, 800),
                                (1000000, 4, 20000)]:
    push = followers * posts
    for cost in (5, 20):
        pull = opens * cost
        print(push, pull, "push" if push < pull else "pull")
