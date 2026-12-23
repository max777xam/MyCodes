<<<<<<< HEAD
#include <bits/stdc++.h>
using namespace std;
int main()
{
    int M, N, X;
    cin >> M >> N >> X;
    while (true)
    {
        int need = (M + N - 1) / N;
        if (X < need)
        {
            break;
        }
        X -= need;
        N += M / N;
    }
    cout << N << endl;
    return 0;
=======
#include <bits/stdc++.h>
using namespace std;
int main()
{
    int M, N, X;
    cin >> M >> N >> X;
    while (true)
    {
        int need = (M + N - 1) / N;
        if (X < need)
        {
            break;
        }
        X -= need;
        N += M / N;
    }
    cout << N << endl;
    return 0;
>>>>>>> 343c46a44a4c97878748ff1394bdeed9abac4b04
}