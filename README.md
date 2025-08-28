# Fast-ish Evil Sudoku Solver
Pulls a random evil puzzle from websudoku.com and typically solves it in under a millisecond. Not a very elegant solution according to the functional programming people. I think they like taking coffee breaks waiting for their solvers.

I had two goals:
1. Demonstrate step-by-step with visual debugging how a person might go about solving an evil-difficulty sudoku puzzle from websudoku.com, in a way my non-programmer parents could follow
2. Solve a puzzle on websudoku.com, using browser automation, so fast that it doesn't give me an option to compare my time

I achieved those goals. In the future, I'd like the code to be a little cleaner, a little flatter, and a little smarter about debug prints and consistency with the printed text. I'd also like to figure out a more clever way to skip the approximately one-morbillion extra requests made by websudoku.com to various tracking and advertising entities, since this takes about 10,000 times longer than the actual sudoku.