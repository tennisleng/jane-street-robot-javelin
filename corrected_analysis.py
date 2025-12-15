"""
Robot Javelin - Corrected Analysis

The key insight is that Java-lin may want to use a HIGHER threshold than Nash
to exploit Spears' incorrect expectations.

When t_j > t*:
- If X < t*: Java-lin rethrows, Spears sees b=0, expects rethrow - CORRECT
- If t* <= X < t_j: Java-lin rethrows, but Spears sees b=1, expects KEEP
  - This is where Java-lin EXPLOITS Spears
  - Spears expects Java-lin to keep strong throws
  - But Java-lin is actually rethrowing!
- If X >= t_j: Java-lin keeps, Spears sees b=1, expects keep - CORRECT
"""

import numpy as np
from scipy.optimize import minimize_scalar
from scipy.integrate import quad
import sympy as sp
from sympy import sqrt, Rational, symbols, integrate, simplify, N

def main():
    print("="*70)
    print("ROBOT JAVELIN - CORRECTED ANALYSIS")
    print("="*70)
    
    # Constants
    t_star = (np.sqrt(5) - 1) / 2  # Nash threshold ~ 0.618
    
    # Spears' strategy (computed against Nash):
    # d = t* (optimal information threshold)
    # Given b=0: threshold = 1/2
    # Given b=1: threshold = (5 - sqrt(5))/4 ~ 0.691
    
    thresh_b0 = 0.5
    thresh_b1 = (5 - np.sqrt(5)) / 4  # ~ 0.691
    
    print(f"\nConstants:")
    print(f"  t* = {t_star:.10f}")
    print(f"  Spears thresh (b=0) = {thresh_b0}")
    print(f"  Spears thresh (b=1) = {thresh_b1:.10f}")
    
    def javalin_win_prob_detailed(t_j, verbose=False):
        """
        Compute Java-lin's win probability for threshold t_j.
        
        Cases:
        1. X < min(t_j, t*): Java-lin rethrows, Spears sees b=0, uses thresh_b0
        2. If t_j < t*:
           - t_j <= X < t*: Java-lin keeps, Spears sees b=0, uses thresh_b0
           - X >= t*: Java-lin keeps, Spears sees b=1, uses thresh_b1
        3. If t_j >= t*:
           - t* <= X < t_j: Java-lin RETHROWS, Spears sees b=1, uses thresh_b1
             (This is the exploitation zone!)
           - X >= t_j: Java-lin keeps, Spears sees b=1, uses thresh_b1
        """
        
        total = 0.0
        
        if t_j <= t_star:
            # Case: t_j <= t*
            
            # Region 1: X < t_j (Java-lin rethrows, b=0)
            # Java-lin gets Y ~ U[0,1]
            # Spears keeps if s >= 0.5, rethrows if s < 0.5
            # P(Y > Spears final) where Spears uses threshold 0.5
            # = integral_s [ integral_Y I(Y > Spears_final) dY ] ds
            # 
            # For s < 0.5: Spears rethrows to S' ~ U[0,1], P(Y > S') = 0.5
            # For s >= 0.5: Spears keeps s, P(Y > s) = E[Y > s | Y ~ U[0,1]] = 1-s
            #
            # Win rate = 0.5 * 0.5 + integral_{0.5}^{1} (1-s) ds
            #          = 0.25 + [s - s²/2]_{0.5}^{1}
            #          = 0.25 + (1 - 0.5) - (0.5 - 0.125)
            #          = 0.25 + 0.5 - 0.375 = 0.375
            win_rate_1 = 0.375
            contrib_1 = t_j * win_rate_1
            
            if verbose:
                print(f"  Region 1 (X < {t_j:.3f}): prob={t_j:.4f}, win_rate={win_rate_1:.4f}, contrib={contrib_1:.6f}")
            
            # Region 2: t_j <= X < t* (Java-lin KEEPS X, Spears sees b=0)
            # Java-lin keeps X ~ U[t_j, t*]
            # Spears uses threshold 0.5
            # 
            # For each x in [t_j, t*]:
            #   For s < 0.5: Spears rethrows, P(x > S') = x
            #   For s >= 0.5: Spears keeps s, P(x > s) = max(0, x - 0.5) / 0.5 = max(0, 2x - 1)
            # 
            # Win rate for x = 0.5 * x + 0.5 * max(0, 2x - 1)
            # For x < 0.5: = 0.5 * x
            # For x >= 0.5: = 0.5 * x + 0.5 * (2x - 1) = 0.5x + x - 0.5 = 1.5x - 0.5
            
            def win_rate_keep_vs_b0(x):
                if x < 0.5:
                    return 0.5 * x
                else:
                    return 1.5 * x - 0.5
            
            contrib_2, _ = quad(win_rate_keep_vs_b0, t_j, t_star)
            
            if verbose:
                print(f"  Region 2 (X in [{t_j:.3f}, {t_star:.3f}]): contrib={contrib_2:.6f}")
            
            # Region 3: X >= t* (Java-lin keeps, Spears sees b=1)
            # Java-lin keeps X ~ U[t*, 1]
            # Spears uses threshold thresh_b1 ~ 0.691
            # 
            # For each x in [t*, 1]:
            #   For s < thresh_b1: Spears rethrows, P(x > S') = x
            #   For s >= thresh_b1: Spears keeps, P(x > s) depends on range
            
            def win_rate_keep_vs_b1(x):
                # Spears rethrows if s < thresh_b1, keeps if s >= thresh_b1
                # Win rate = thresh_b1 * x + integral_{thresh_b1}^{1} I(x > s) ds
                if x <= thresh_b1:
                    return thresh_b1 * x + 0
                else:
                    return thresh_b1 * x + (x - thresh_b1)
            
            contrib_3, _ = quad(win_rate_keep_vs_b1, t_star, 1.0)
            
            if verbose:
                print(f"  Region 3 (X >= {t_star:.3f}): contrib={contrib_3:.6f}")
            
            total = contrib_1 + contrib_2 + contrib_3
            
        else:
            # Case: t_j > t*
            
            # Region 1: X < t* (Java-lin rethrows, b=0)
            win_rate_1 = 0.375  # Same as before
            contrib_1 = t_star * win_rate_1
            
            if verbose:
                print(f"  Region 1 (X < {t_star:.3f}): prob={t_star:.4f}, win_rate={win_rate_1:.4f}, contrib={contrib_1:.6f}")
            
            # Region 2: t* <= X < t_j (Java-lin RETHROWS, Spears sees b=1!)
            # This is the exploitation zone!
            # Java-lin rethrows to Y ~ U[0,1]
            # Spears sees b=1, thinks Java-lin keeps a strong throw
            # Spears uses threshold thresh_b1 ~ 0.691
            # 
            # For each s:
            #   For s < thresh_b1: Spears rethrows to S' ~ U[0,1], P(Y > S') = 0.5
            #   For s >= thresh_b1: Spears keeps s, P(Y > s) = 1-s
            #
            # Win rate = thresh_b1 * 0.5 + integral_{thresh_b1}^{1} (1-s) ds
            #          = thresh_b1 / 2 + [s - s²/2]_{thresh_b1}^{1}
            #          = thresh_b1 / 2 + (1 - 0.5) - (thresh_b1 - thresh_b1²/2)
            #          = thresh_b1 / 2 + 0.5 - thresh_b1 + thresh_b1²/2
            #          = 0.5 - thresh_b1/2 + thresh_b1²/2
            #          = (1 - thresh_b1 + thresh_b1²) / 2
            
            win_rate_2 = (1 - thresh_b1 + thresh_b1**2) / 2
            prob_region_2 = t_j - t_star
            contrib_2 = prob_region_2 * win_rate_2
            
            if verbose:
                print(f"  Region 2 (X in [{t_star:.3f}, {t_j:.3f}]): prob={prob_region_2:.4f}, win_rate={win_rate_2:.4f}, contrib={contrib_2:.6f}")
            
            # Region 3: X >= t_j (Java-lin keeps, Spears sees b=1)
            # Java-lin keeps X ~ U[t_j, 1]
            # Spears uses threshold thresh_b1 ~ 0.691
            
            def win_rate_keep_vs_b1(x):
                # Win rate = thresh_b1 * x + max(0, x - thresh_b1)
                if x <= thresh_b1:
                    return thresh_b1 * x
                else:
                    return thresh_b1 * x + (x - thresh_b1)
            
            contrib_3, _ = quad(win_rate_keep_vs_b1, t_j, 1.0)
            
            if verbose:
                print(f"  Region 3 (X >= {t_j:.3f}): contrib={contrib_3:.6f}")
            
            total = contrib_1 + contrib_2 + contrib_3
        
        if verbose:
            print(f"  TOTAL: {total:.10f}")
        
        return total
    
    # Test the function
    print("\n" + "="*70)
    print("TESTING THE WIN PROBABILITY FUNCTION")
    print("="*70)
    
    print("\nDetailed breakdown for t_j = 0.5:")
    javalin_win_prob_detailed(0.5, verbose=True)
    
    print("\nDetailed breakdown for t_j = 0.618 (Nash):")
    javalin_win_prob_detailed(t_star, verbose=True)
    
    print("\nDetailed breakdown for t_j = 0.8:")
    javalin_win_prob_detailed(0.8, verbose=True)
    
    print("\nDetailed breakdown for t_j = 0.86:")
    javalin_win_prob_detailed(0.86, verbose=True)
    
    # Optimization
    print("\n" + "="*70)
    print("OPTIMIZATION")
    print("="*70)
    
    result = minimize_scalar(
        lambda t: -javalin_win_prob_detailed(t),
        bounds=(0.01, 0.99),
        method='bounded'
    )
    
    optimal_t_j = result.x
    max_win = -result.fun
    
    print(f"\nOptimal t_j = {optimal_t_j:.10f}")
    print(f"Max win prob = {max_win:.10f}")
    
    # Fine scan
    print("\nFine scan around optimum:")
    for t_j in np.linspace(0.8, 0.9, 21):
        win = javalin_win_prob_detailed(t_j)
        marker = " <--" if abs(t_j - optimal_t_j) < 0.005 else ""
        print(f"  t_j = {t_j:.4f}: win = {win:.10f}{marker}")
    
    # Check if the optimal is at the boundary of thresh_b1
    print(f"\n\nKey boundary values:")
    print(f"  thresh_b1 = {thresh_b1:.10f}")
    print(f"  optimal_t_j = {optimal_t_j:.10f}")
    
    # Let's check at thresh_b1
    print(f"\n\nAt t_j = thresh_b1 = {thresh_b1:.10f}:")
    javalin_win_prob_detailed(thresh_b1, verbose=True)
    
    # Exact symbolic computation
    print("\n" + "="*70)
    print("EXACT SYMBOLIC COMPUTATION")
    print("="*70)
    
    # Let's compute exactly for t_j = thresh_b1 = (5-√5)/4
    t_star_sym = (sp.sqrt(5) - 1) / 2
    thresh_b1_sym = (5 - sp.sqrt(5)) / 4
    
    print(f"\nSymbolic values:")
    print(f"  t* = (√5-1)/2 = {N(t_star_sym, 15)}")
    print(f"  thresh_b1 = (5-√5)/4 = {N(thresh_b1_sym, 15)}")
    
    # For t_j = thresh_b1 > t*:
    t_j_sym = thresh_b1_sym
    
    # Region 1: X < t* (rethrow, b=0)
    # contrib_1 = t* * 3/8
    c1 = t_star_sym * Rational(3, 8)
    c1 = simplify(c1)
    print(f"\nRegion 1 contribution: {c1} = {N(c1, 15)}")
    
    # Region 2: t* <= X < thresh_b1 (rethrow!, b=1)
    # Win rate = (1 - thresh_b1 + thresh_b1²) / 2
    win_rate_2_sym = (1 - thresh_b1_sym + thresh_b1_sym**2) / 2
    win_rate_2_sym = simplify(win_rate_2_sym)
    prob_region_2_sym = thresh_b1_sym - t_star_sym
    prob_region_2_sym = simplify(prob_region_2_sym)
    c2 = prob_region_2_sym * win_rate_2_sym
    c2 = simplify(c2)
    
    print(f"\nRegion 2:")
    print(f"  prob = thresh_b1 - t* = {prob_region_2_sym} = {N(prob_region_2_sym, 15)}")
    print(f"  win_rate = (1 - thresh + thresh²)/2 = {win_rate_2_sym} = {N(win_rate_2_sym, 15)}")
    print(f"  contribution = {c2} = {N(c2, 15)}")
    
    # Region 3: X >= thresh_b1 (keep, b=1)
    # Win rate for x >= thresh_b1: thresh_b1 * x + (x - thresh_b1) = x(1 + thresh_b1) - thresh_b1
    x = sp.Symbol('x')
    integrand_3 = x * (1 + thresh_b1_sym) - thresh_b1_sym
    c3 = integrate(integrand_3, (x, thresh_b1_sym, 1))
    c3 = simplify(c3)
    print(f"\nRegion 3 contribution: {c3} = {N(c3, 15)}")
    
    total_sym = c1 + c2 + c3
    total_sym = simplify(total_sym)
    
    print(f"\n" + "="*70)
    print(f"TOTAL at t_j = thresh_b1:")
    print(f"  Symbolic: {total_sym}")
    print(f"  Numerical: {N(total_sym, 15)}")
    print(f"="*70)
    
    # Let's try to simplify the expression
    # Using substitution: let φ = (1+√5)/2, then:
    # t* = 1/φ, 1-t* = 1/φ², thresh_b1 = 1/2 + 1/(2φ²) = (φ² + 1)/(2φ²)
    
    # Actually let me just try nsimplify
    from sympy import nsimplify
    simplified = nsimplify(total_sym, [sp.sqrt(5)], rational=False)
    print(f"\nSimplified form: {simplified}")
    
    # Check if optimal is actually at thresh_b1
    print("\n" + "="*70)
    print("VERIFYING OPTIMALITY AT thresh_b1")
    print("="*70)
    
    eps = 1e-6
    win_at_thresh = javalin_win_prob_detailed(thresh_b1)
    win_below = javalin_win_prob_detailed(thresh_b1 - eps)
    win_above = javalin_win_prob_detailed(thresh_b1 + eps)
    
    print(f"  Win at thresh_b1 - ε: {win_below:.10f}")
    print(f"  Win at thresh_b1:     {win_at_thresh:.10f}")
    print(f"  Win at thresh_b1 + ε: {win_above:.10f}")
    
    # The derivative changes at thresh_b1, so let's check if it's a local max
    if win_at_thresh >= win_below and win_at_thresh >= win_above:
        print("  => thresh_b1 is a LOCAL MAXIMUM")
    else:
        print("  => thresh_b1 is NOT a local maximum, need to search more")
    
    # Super fine scan
    print("\nSuper fine scan:")
    best_t = 0
    best_win = 0
    for t_j in np.linspace(0.01, 0.99, 10000):
        win = javalin_win_prob_detailed(t_j)
        if win > best_win:
            best_win = win
            best_t = t_j
    
    print(f"  Global optimum: t_j = {best_t:.10f}, win = {best_win:.10f}")
    
    return best_win, best_t

if __name__ == "__main__":
    best_win, best_t = main()
    print(f"\n" + "="*70)
    print(f"FINAL ANSWER: {best_win:.10f}")
    print(f"="*70)
