<<<<<<< HEAD
#include <bits/stdc++.h>
using namespace std;
int main()
{
    int n, m, cnt = 0;
    cin >> n >> m;
    for (int i = 1; i <= n; i++)
    {
        int x;
        cin >> x;
        if (x == m)
            cnt++;
    }
    cout << cnt << endl;
    return 0;
=======
#include <bits/stdc++.h>
using namespace std;
int main()
{
    int n, m, cnt = 0;
    cin >> n >> m;
    for (int i = 1; i <= n; i++)
    {
        int x;
        cin >> x;
        if (x == m)
            cnt++;
    }
    cout << cnt << endl;
    return 0;
>>>>>>> 343c46a44a4c97878748ff1394bdeed9abac4b04
}