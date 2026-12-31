# Stationary pair-obstruction lemma for the PC-1335 g6 test

Let Phi be a stationary locally finite point process of cell centers with intensity lambda. Assume the number of points in a unit square has finite second moment. Let each point x carry a complex mark psi_x with |psi_x| <= 1, and let U be a unit complex random variable that is invariant under translations of each realization. Suppose the Palm projected mean obeys

~~~text
E_Palm[conj(U) psi_0] >= q > 0.
~~~

For a bounded Borel set B in displacement space, define the stationary ordered-pair measure per unit area

~~~text
eta(B) = E sum_{x in Phi cap Q} sum_{y in Phi, y != x} 1_{y-x in B},
~~~

where Q is any unit square. Define eta_psi by inserting psi_x conj(psi_y) in the same sum. Let g be the Radon-Nikodym density d eta_psi / d eta, with singular radial shells retained through the measure eta. If the radialized g(r) tends to zero on the support of eta, then q cannot be positive.

For a disk W_R let Z_R=sum_{x in Phi cap W_R} psi_x and A_R=|W_R|. Cauchy-Schwarz gives

~~~text
E|Z_R|^2 >= |E[conj(U) Z_R]|^2
                 = lambda^2 A_R^2 |E_Palm[conj(U) psi_0]|^2
                 >= lambda^2 A_R^2 q^2.
~~~

The pair expansion is

~~~text
E|Z_R|^2 = E sum_{x in Phi cap W_R} |psi_x|^2
          + integral alpha_R(v) eta_psi(dv),
~~~

where alpha_R(v)=|W_R cap (W_R-v)|. Since W_R is a disk, alpha_R(v) depends only on |v|, so angular anisotropy of an individual realization causes no problem. The diagonal term is at most lambda A_R. For any fixed r0, the contribution from |v|<=r0 is at most A_R eta({|v|<=r0}), which is O(A_R). For the tail, if |g(r)|<=epsilon on the support for r>r0, then

~~~text
|tail| <= epsilon E[N_R(N_R-1)] <= epsilon E[N_R^2].
~~~

Cover W_R by m=O(A_R) unit squares. If C2 is the finite second moment of the count in one square, then

~~~text
E[N_R^2] <= m sum_i E[N_i^2] <= C2 m^2 = O(A_R^2).
~~~

Divide the pair expansion by A_R^2, send R to infinity, and then send epsilon to zero. The upper bound tends to zero, contradicting the lower bound lambda^2 q^2. This proves that pair-normalized g6 decay is impossible.

The lemma uses the unconnected correlation of actual marks. It does not replace g by a connected correlation with the realization mean subtracted. It does not require ergodicity or isotropy. If the intended g6 is complex, convergence to zero implies the same statement for its real part. If the radial pair measure has atoms, the tail condition must hold on those atoms, and the proof includes them.
