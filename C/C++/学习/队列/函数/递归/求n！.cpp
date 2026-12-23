<<<<<<< HEAD
#include <iostream>
using namespace std;
long jiecheng(int n)
{
    if (n == 1)
        return 1;
    else
        return n * jiecheng(n - 1);
}
int main()
{
    int n;
    cin >> n;
    cout << n << "!=" << jiecheng(n) << endl;
    return 0;
=======
#include <iostream>
using namespace std;
long jiecheng(int n)
{
    if (n == 1)
        return 1;
    else
        return n * jiecheng(n - 1);
}
int main()
{
    int n;
    cin >> n;
    cout << n << "!=" << jiecheng(n) << endl;
    return 0;
>>>>>>> 343c46a44a4c97878748ff1394bdeed9abac4b04
}