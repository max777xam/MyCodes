<<<<<<< HEAD
#include <bits/stdc++.h>
using namespace std;
int main()
{
    double dis;
    cin >> dis;
    double time1 = dis / 1.2;
    double time2 = dis / 3.0 + 50;
    if (time1 < time2)
    {
        cout << "Walk" << endl;
    }
    else if (time1 > time2)
    {
        cout << "Bike  " << endl;
    }
    else
    {
        cout << "All" << endl;
    }
    return 0;
=======
#include <bits/stdc++.h>
using namespace std;
int main()
{
    double dis;
    cin >> dis;
    double time1 = dis / 1.2;
    double time2 = dis / 3.0 + 50;
    if (time1 < time2)
    {
        cout << "Walk" << endl;
    }
    else if (time1 > time2)
    {
        cout << "Bike  " << endl;
    }
    else
    {
        cout << "All" << endl;
    }
    return 0;
>>>>>>> 343c46a44a4c97878748ff1394bdeed9abac4b04
}