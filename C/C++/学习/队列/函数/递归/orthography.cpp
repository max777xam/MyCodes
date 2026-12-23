<<<<<<< HEAD
#include <bits/stdc++.h>
using namespace std;
string st;
void dg(string st)
{
    if (st.size() == 0)
        return;
    cout << st[(st.size() + 1) / 2 - 1];
    dg(st.substr(0, (st.size() + 1) / 2 - 1));
    dg(st.substr((st.size() + 1) / 2));
}
int main()
{
    cin >> st;
    dg(st);
    return 0;
=======
#include <bits/stdc++.h>
using namespace std;
string st;
void dg(string st)
{
    if (st.size() == 0)
        return;
    cout << st[(st.size() + 1) / 2 - 1];
    dg(st.substr(0, (st.size() + 1) / 2 - 1));
    dg(st.substr((st.size() + 1) / 2));
}
int main()
{
    cin >> st;
    dg(st);
    return 0;
>>>>>>> 343c46a44a4c97878748ff1394bdeed9abac4b04
}