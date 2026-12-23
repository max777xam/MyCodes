<<<<<<< HEAD
#include <bits/stdc++.h>
using namespace std;
int main()
{
    int n;
    double x, y;
    cin >> n >> x >> y;
    int ans = n - ceil(y / x);
    if (ans < 0) ans = 0;
    cout << ans << endl;
    return 0;
=======
#include <bits/stdc++.h>
using namespace std;
int main()
{
    int n;
    double x, y;
    cin >> n >> x >> y;
    int ans = n - ceil(y / x);
    if (ans < 0) ans = 0;
    cout << ans << endl;
    return 0;
>>>>>>> 343c46a44a4c97878748ff1394bdeed9abac4b04
}