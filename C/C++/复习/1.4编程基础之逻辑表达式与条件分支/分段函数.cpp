<<<<<<< HEAD
#include <bits/stdc++.h>
using namespace std;
int main()
{
    double x;
    cin >> x;
    if (x >= 0 && x < 5)
        printf("%.3lf\n", -x + 2.5);
    else if (x >= 5 && x < 10)
        printf("%.3lf\n", 2 - 1.5 * (x - 3) * (x - 3));
    else if (x >= 10 && x < 20)
        printf("%.3lf\n", x / 2 - 1.5);
    return 0;
=======
#include <bits/stdc++.h>
using namespace std;
int main()
{
    double x;
    cin >> x;
    if (x >= 0 && x < 5)
        printf("%.3lf\n", -x + 2.5);
    else if (x >= 5 && x < 10)
        printf("%.3lf\n", 2 - 1.5 * (x - 3) * (x - 3));
    else if (x >= 10 && x < 20)
        printf("%.3lf\n", x / 2 - 1.5);
    return 0;
>>>>>>> 343c46a44a4c97878748ff1394bdeed9abac4b04
}