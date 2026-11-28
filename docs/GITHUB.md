# Publish the project to GitHub

The connected GitHub account has no accessible SmartBench repository. Its available API cannot create repositories, so this package includes an Actions workflow and a separate Git bundle instead. No unrelated repositories were touched.

Create an empty private repository named `smartbench-pro` at https://github.com/new (do not initialise with a README). Download the accompanying `SmartBench_Pro_RevF.gitbundle` and run these commands in the directory containing that file:

```sh
git clone SmartBench_Pro_RevF.gitbundle smartbench-pro
cd smartbench-pro
git remote remove origin
git remote add origin https://github.com/RV-crtl/smartbench-pro.git
git push -u origin main
```

Sign in using your normal GitHub credentials. The branch contains a Rev D baseline commit and Rev E and F optimisation commits. GitHub Actions should then run native KiCad ERC, netlist export, zone refill and DRC with schematic parity. Download the CI evidence artifact; failed checks block release. The workflow itself has not run yet. Keep the repository private until licensing and competition eligibility are settled. Do not commit credentials or supplier account information.
