"""
Robot Javelin - Final Exact Solution

The optimal t_j is in (0, t*), meaning Java-lin uses a LOWER threshold than Nash.
This exploits Region 2: when t_j <= X < t*, Java-lin keeps but Spears thinks b=0
(expects rethrow), so Spears uses the wrong strategy.

Let's derive the exact optimal t_j and win probability.
"""

import sympy as sp
from sympy import sqrt, Rational, symbols, integrate, simplify, N, diff, solve, Piecewise, Max

def main():
    print("="*70)
    print("ROBOT JAVELIN - FINAL EXACT SOLUTION")
    print("="*70)
    
    # Symbolic variables
    x = sp.Symbol('x', real=True)
    t_j = sp.Symbol('t_j', real=True, positive=True)
    
    # Constants
    t_star = (sp.sqrt(5) - 1) / 2  # Nash equilibrium threshold
    thresh_b1 = (5 - sp.sqrt(5)) / 4  # Spears' threshold given b=1
    
    print(f"\nConstants:")
    print(f"  t* = (√5-1)/2 = {N(t_star, 15)}")
    print(f"  thresh_b1 = (5-√5)/4 = {N(thresh_b1, 15)}")
    
    # For t_j < t* (which the numerical analysis suggests is optimal):
    
    print(f"\n" + "="*70)
    print(f"CASE: t_j < t* (Java-lin keeps MORE than Nash expects)")
    print(f"="*70)
    
    # Region 1: X < t_j (Java-lin rethrows, Spears sees b=0)
    # Win rate = 3/8
    contrib_1 = t_j * Rational(3, 8)
    print(f"\nRegion 1 (X < t_j):")
    print(f"  Contribution = t_j * 3/8 = {contrib_1}")
    
    # Region 2: t_j <= X < t* (Java-lin KEEPS, Spears sees b=0)
    # Spears uses threshold 0.5
    # For x < 0.5: win rate = 0.5 * x (Spears rethrows 50% of time, Java-lin wins if x > S')
    # For x >= 0.5: win rate = 0.5 * x + (x - 0.5) = 1.5x - 0.5
    
    # If t_j < 0.5:
    #   Integral from t_j to 0.5 of 0.5*x dx + Integral from 0.5 to t* of (1.5x - 0.5) dx
    # If t_j >= 0.5:
    #   Integral from t_j to t* of (1.5x - 0.5) dx
    
    # Let's assume t_j < 0.5 first (we'll verify)
    # But actually, optimal is around 0.58 > 0.5, so let's use that case
    
    # For t_j >= 0.5:
    contrib_2_if_tj_ge_half = integrate(Rational(3,2)*x - Rational(1,2), (x, t_j, t_star))
    contrib_2_if_tj_ge_half = simplify(contrib_2_if_tj_ge_half)
    
    print(f"\nRegion 2 (t_j <= X < t*) for t_j >= 1/2:")
    print(f"  Win rate for x >= 1/2: 3x/2 - 1/2")  
    print(f"  Contribution = ∫(3x/2 - 1/2)dx from t_j to t*")
    print(f"               = {contrib_2_if_tj_ge_half}")
    
    # Region 3: X >= t* (Java-lin keeps, Spears sees b=1)
    # Spears uses threshold thresh_b1
    # For x < thresh_b1: win rate = thresh_b1 * x
    # For x >= thresh_b1: win rate = thresh_b1 * x + (x - thresh_b1) = x(1 + thresh_b1) - thresh_b1
    
    # Since t* < thresh_b1 (0.618 < 0.691), we split:
    contrib_3a = integrate(thresh_b1 * x, (x, t_star, thresh_b1))
    contrib_3a = simplify(contrib_3a)
    
    contrib_3b = integrate(x * (1 + thresh_b1) - thresh_b1, (x, thresh_b1, 1))
    contrib_3b = simplify(contrib_3b)
    
    contrib_3 = contrib_3a + contrib_3b
    contrib_3 = simplify(contrib_3)
    
    print(f"\nRegion 3 (X >= t*):")
    print(f"  3a (t* <= X < thresh_b1): thresh_b1 * x")
    print(f"     Contribution = {contrib_3a} = {N(contrib_3a, 15)}")
    print(f"  3b (X >= thresh_b1): x(1 + thresh_b1) - thresh_b1")
    print(f"     Contribution = {contrib_3b} = {N(contrib_3b, 15)}")
    print(f"  Total Region 3 = {contrib_3} = {N(contrib_3, 15)}")
    
    # Total win probability (for t_j >= 1/2 and t_j < t*)
    total_win = contrib_1 + contrib_2_if_tj_ge_half + contrib_3
    total_win = simplify(total_win)
    
    print(f"\nTotal Win Probability (for 1/2 <= t_j < t*):")
    print(f"  = {total_win}")
    
    # Expand and simplify
    total_win_expanded = sp.expand(total_win)
    print(f"  Expanded = {total_win_expanded}")
    
    # Take derivative with respect to t_j to find optimal
    d_total = diff(total_win, t_j)
    d_total = simplify(d_total)
    print(f"\nDerivative d(WinProb)/d(t_j) = {d_total}")
    
    # Set derivative to 0 and solve
    critical_points = solve(d_total, t_j)
    print(f"\nCritical points: {critical_points}")
    
    for cp in critical_points:
        cp_simplified = simplify(cp)
        print(f"  t_j = {cp_simplified} = {N(cp_simplified, 15)}")
    
    # The critical point should be the optimal
    if critical_points:
        optimal_t_j = critical_points[0]
        optimal_t_j_simplified = simplify(optimal_t_j)
        
        print(f"\nOptimal t_j = {optimal_t_j_simplified}")
        print(f"           = {N(optimal_t_j_simplified, 15)}")
        
        # Check if it's in valid range [0.5, t*)
        opt_val = N(optimal_t_j_simplified)
        print(f"\nValidity check:")
        print(f"  0.5 <= {opt_val} < {N(t_star)} ?")
        print(f"  Answer: {0.5 <= float(opt_val) < float(N(t_star))}")
        
        # Compute win probability at optimal
        win_at_opt = total_win.subs(t_j, optimal_t_j)
        win_at_opt = simplify(win_at_opt)
        
        print(f"\nWin probability at optimal t_j:")
        print(f"  Symbolic: {win_at_opt}")
        print(f"  Numerical: {N(win_at_opt, 15)}")
        
        # Try to express in simpler form
        from sympy import nsimplify, factor, collect
        win_nsimplified = nsimplify(win_at_opt, [sp.sqrt(5)], rational=False)
        print(f"  Simplified: {win_nsimplified}")
    
    # Let's also check the case t_j < 0.5
    print(f"\n" + "="*70)
    print(f"CASE: t_j < 1/2")
    print(f"="*70)
    
    # Region 2 splits at 0.5
    # From t_j to 0.5: win rate = 0.5 * x
    # From 0.5 to t*: win rate = 1.5x - 0.5
    
    contrib_2a = integrate(Rational(1,2)*x, (x, t_j, Rational(1,2)))
    contrib_2a = simplify(contrib_2a)
    
    contrib_2b = integrate(Rational(3,2)*x - Rational(1,2), (x, Rational(1,2), t_star))
    contrib_2b = simplify(contrib_2b)
    
    total_win_v2 = contrib_1 + contrib_2a + contrib_2b + contrib_3
    total_win_v2 = simplify(total_win_v2)
    
    print(f"\nTotal Win Probability (for t_j < 1/2):")  
    print(f"  = {total_win_v2}")
    
    d_total_v2 = diff(total_win_v2, t_j)
    d_total_v2 = simplify(d_total_v2)
    print(f"\nDerivative = {d_total_v2}")
    
    critical_points_v2 = solve(d_total_v2, t_j)
    print(f"Critical points: {critical_points_v2}")
    
    for cp in critical_points_v2:
        print(f"  t_j = {cp} = {N(cp, 15)}")
    
    # Now let's verify our answer by checking boundary conditions
    print(f"\n" + "="*70)
    print(f"VERIFICATION")
    print(f"="*70)
    
    # The derivative in region [0.5, t*) is constant (linear in t_j)
    # d/dt_j [t_j * 3/8 + ∫(3x/2 - 1/2)dx from t_j to t*]
    # = 3/8 - (3*t_j/2 - 1/2)
    # = 3/8 - 3*t_j/2 + 1/2
    # = 7/8 - 3*t_j/2
    
    # Set to 0: t_j = 7/12
    
    print(f"\nSimplified derivative calculation:")
    print(f"  d(Win)/d(t_j) = 3/8 - (3*t_j/2 - 1/2) = 7/8 - 3*t_j/2")
    print(f"  Setting to 0: t_j = 7/12 = {7/12:.10f}")
    
    opt_exact = Rational(7, 12)
    print(f"\n  => Optimal t_j = 7/12 = {N(opt_exact, 15)}")
    
    # Verify this is in [0.5, t*)
    print(f"\n  Check: 1/2 = {0.5} <= 7/12 = {7/12:.6f} < t* = {float(N(t_star)):.6f}")
    print(f"  Valid: {0.5 <= 7/12 < float(N(t_star))}")
    
    # Compute win probability at t_j = 7/12
    t_j_val = Rational(7, 12)
    
    c1 = t_j_val * Rational(3, 8)
    print(f"\nRegion 1: {c1} = {N(c1, 15)}")
    
    c2 = integrate(Rational(3,2)*x - Rational(1,2), (x, t_j_val, t_star))
    c2 = simplify(c2)
    print(f"Region 2: {c2} = {N(c2, 15)}")
    
    # Region 3 contribution (already computed, doesn't depend on t_j)
    c3 = contrib_3
    print(f"Region 3: {c3} = {N(c3, 15)}")
    
    total = c1 + c2 + c3
    total = simplify(total)
    
    print(f"\n" + "="*70)
    print(f"FINAL ANSWER")
    print(f"="*70)
    print(f"\nOptimal Java-lin threshold: t_j = 7/12")
    print(f"Java-lin win probability: {total}")
    print(f"                        = {N(total, 15)}")
    
    # Let's simplify and express nicely
    total_simplified = simplify(total)
    print(f"\nSimplified form: {total_simplified}")
    
    # Try to express as a + b*sqrt(5)
    from sympy import nsimplify
    total_nsimplify = nsimplify(N(total, 20), [sp.sqrt(5)], rational=False)
    print(f"In terms of √5: {total_nsimplify}")
    
    # Let's compute each term exactly
    print(f"\nExact calculation at t_j = 7/12:")
    print(f"  c1 = (7/12)(3/8) = 7/32")
    print(f"  c2 = [3x²/4 - x/2] from 7/12 to t*")
    print(f"     = [3t*²/4 - t*/2] - [3(7/12)²/4 - (7/12)/2]")
    print(f"     = [3t*²/4 - t*/2] - [3*49/576 - 7/24]")
    print(f"     = [3t*²/4 - t*/2] - [49/192 - 7/24]")
    print(f"     = [3t*²/4 - t*/2] - [49/192 - 56/192]")
    print(f"     = [3t*²/4 - t*/2] + 7/192")
    
    # Using t*² = 1 - t*:
    # 3t*²/4 - t*/2 = 3(1-t*)/4 - t*/2 = 3/4 - 3t*/4 - t*/2 = 3/4 - 5t*/4
    print(f"\n  Using t*² = 1 - t*:")
    print(f"  3t*²/4 - t*/2 = 3/4 - 5t*/4 = (3 - 5t*)/4")
    print(f"               = (3 - 5(√5-1)/2)/4 = (3 - 5√5/2 + 5/2)/4")
    print(f"               = (11/2 - 5√5/2)/4 = (11 - 5√5)/8")
    
    val_at_t_star = (11 - 5*sp.sqrt(5)) / 8
    print(f"  Numerical check: {N(val_at_t_star, 15)}")
    
    c2_exact = (11 - 5*sp.sqrt(5)) / 8 + Rational(7, 192)
    c2_exact = simplify(c2_exact)
    print(f"\n  c2 = (11 - 5√5)/8 + 7/192")
    print(f"     = {c2_exact} = {N(c2_exact, 15)}")
    
    # c3 was already computed
    print(f"\n  c3 = {contrib_3} = {N(contrib_3, 15)}")
    
    # Total
    final_answer = Rational(7, 32) + c2_exact + contrib_3
    final_answer = simplify(final_answer)
    print(f"\n  Total = 7/32 + c2 + c3")
    print(f"        = {final_answer}")
    print(f"        = {N(final_answer, 15)}")
    
    # Express in simplest form
    print(f"\n" + "="*70)
    print(f"EXPRESSING THE ANSWER")
    print(f"="*70)
    
    # Let's compute symbolically and simplify manually
    # c1 = 7/32
    # c2 = (11 - 5√5)/8 + 7/192 = (264 - 120√5 + 7)/192 = (271 - 120√5)/192
    c2_combined = (271 - 120*sp.sqrt(5)) / 192
    print(f"c2 = (271 - 120√5)/192 = {N(c2_combined, 15)}")
    print(f"Check: {N((11 - 5*sp.sqrt(5))/8 + Rational(7,192), 15)}")
    
    # Hmm, let me recalculate
    # (11 - 5√5)/8 = (11*24 - 120√5)/192 = (264 - 120√5)/192
    # Adding 7/192: (264 - 120√5 + 7)/192 = (271 - 120√5)/192
    print(f"Verified c2 = (271 - 120√5)/192")
    
    # c3 = contrib_3 = simplify(contrib_3a + contrib_3b)
    # Let me compute this exactly
    
    # c3a = ∫ thresh_b1 * x dx from t* to thresh_b1
    #     = thresh_b1 * [x²/2] from t* to thresh_b1
    #     = thresh_b1 * (thresh_b1² - t*²)/2
    
    # thresh_b1 = (5-√5)/4, thresh_b1² = (5-√5)²/16 = (30-10√5)/16 = (15-5√5)/8
    # t*² = 1 - t* = (3-√5)/2
    # thresh_b1² - t*² = (15-5√5)/8 - (3-√5)/2 = (15-5√5)/8 - (12-4√5)/8 = (3-√5)/8
    # c3a = thresh_b1 * (3-√5)/16 = (5-√5)/4 * (3-√5)/16 = (5-√5)(3-√5)/64
    #     = (15 - 5√5 - 3√5 + 5)/64 = (20 - 8√5)/64 = (5 - 2√5)/16
    
    c3a_manual = (5 - 2*sp.sqrt(5)) / 16
    print(f"\nc3a = (5 - 2√5)/16 = {N(c3a_manual, 15)}")
    print(f"Check: {N(contrib_3a, 15)}")
    
    # c3b = ∫ [x(1 + thresh_b1) - thresh_b1] dx from thresh_b1 to 1
    #     = [(1+thresh_b1)x²/2 - thresh_b1*x] from thresh_b1 to 1
    #     = [(1+thresh_b1)/2 - thresh_b1] - [(1+thresh_b1)*thresh_b1²/2 - thresh_b1²]
    #     = (1+thresh_b1)/2 - thresh_b1 - (1+thresh_b1)*thresh_b1²/2 + thresh_b1²
    #     = (1+thresh_b1)/2 - thresh_b1 + thresh_b1²(1 - (1+thresh_b1)/2)
    #     = (1+thresh_b1)/2 - thresh_b1 + thresh_b1²(1 - 1/2 - thresh_b1/2)
    #     = (1+thresh_b1)/2 - thresh_b1 + thresh_b1²(1/2 - thresh_b1/2)
    #     = (1+thresh_b1)/2 - thresh_b1 + thresh_b1²(1-thresh_b1)/2
    
    # Let τ = thresh_b1 = (5-√5)/4
    # 1 + τ = 1 + (5-√5)/4 = (9-√5)/4
    # 1 - τ = 1 - (5-√5)/4 = (-1+√5)/4
    # τ² = (30-10√5)/16 = (15-5√5)/8
    
    # c3b = (9-√5)/8 - (5-√5)/4 + (15-5√5)/8 * (-1+√5)/4 / 2
    #     = (9-√5)/8 - (10-2√5)/8 + (15-5√5)(-1+√5)/64
    #     = (9-√5-10+2√5)/8 + (-15+15√5+5√5-25)/64
    #     = (-1+√5)/8 + (-40+20√5)/64
    #     = (-1+√5)/8 + (-10+5√5)/16
    #     = (-2+2√5)/16 + (-10+5√5)/16
    #     = (-12+7√5)/16
    
    c3b_manual = (-12 + 7*sp.sqrt(5)) / 16
    print(f"\nc3b = (-12 + 7√5)/16 = {N(c3b_manual, 15)}")
    print(f"Check: {N(contrib_3b, 15)}")
    
    # Hmm, let me double-check with sympy
    c3b_check = simplify(contrib_3b * 16)
    print(f"c3b * 16 = {c3b_check}")
    
    # Actually let me just use sympy's answer
    print(f"\nUsing sympy's exact computation:")
    print(f"  c3a = {contrib_3a}")
    print(f"  c3b = {contrib_3b}")
    print(f"  c3 = {contrib_3}")
    
    # Final answer using sympy
    c1_exact = Rational(7, 32)
    c2_exact = simplify((11 - 5*sp.sqrt(5))/8 + Rational(7, 192))
    c3_exact = contrib_3
    
    final = c1_exact + c2_exact + c3_exact
    final = simplify(final)
    
    print(f"\n" + "="*70)
    print(f"FINAL ANSWER")
    print(f"="*70)
    print(f"Optimal t_j = 7/12 = 0.5833333...")
    print(f"Win probability = {final}")
    print(f"               = {N(final, 15)}")
    
    # Round to 10 decimal places as requested
    answer_rounded = round(float(N(final)), 10)
    print(f"\nRounded to 10 decimal places: {answer_rounded}")
    
    return float(N(final, 15))

if __name__ == "__main__":
    answer = main()
    print(f"\n{'='*70}")
    print(f"SUBMIT: {answer:.10f}")
    print(f"{'='*70}")
