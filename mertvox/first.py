"""The first start: log in to Hugging Face, accept the conditions of the model, download it. Each step is skipped if it is already done."""
import os
import time
import webbrowser

from .screen import WAVES, Live, clock, paint

SIZE = "5.1 GB"


def access():
    """May this computer download the model? "open", "login" (nobody is logged in), "closed" (conditions not accepted yet) or "offline"."""
    from huggingface_hub import HfApi, get_token
    from huggingface_hub.errors import GatedRepoError, HfHubHTTPError

    from .engine import MODEL_REPO

    if not get_token():
        return "login"
    try:
        HfApi().auth_check(MODEL_REPO)
        return "open"
    except GatedRepoError:
        return "closed"
    except HfHubHTTPError as error:
        return "login" if getattr(error.response, "status_code", 0) == 401 else "offline"  # 401: the saved login is no longer valid
    except Exception:
        return "offline"


def wait_for_access(every=3, most=600):
    """Look again and again until the conditions are accepted on the page."""
    start = time.monotonic()

    def lines(state, turn):
        if state == "done" or state == "failed":
            return []
        return [f"{paint(WAVES[turn % len(WAVES)], 'violet')} Waiting for your click on the page  " + paint(f"({clock(time.monotonic() - start)} · ctrl-c to do it later)", "dim")]

    with Live(lines):
        while time.monotonic() - start < most:
            if access() != "closed":
                return
            time.sleep(every)


def first_start(ask=True):
    """Returns True when the model is on this computer. ask: first ask whether to do it now."""
    from .engine import MODEL_REPO, local_model, model_folder

    if os.environ.get("MERTVOX_MODEL") or not local_model()[1]:
        return True
    from .ask import pick
    from .progress import Step

    page = f"https://huggingface.co/{MODEL_REPO}"
    if ask and pick(f"First start: the voice model has to come to this computer, once ({SIZE})",
                    ["Start now      log in to Hugging Face (free), accept the conditions, download", "Look around    start it later with /setup"],
                    note="After that everything works without the internet, and nothing you write leaves this computer.") != 0:
        return False
    try:
        state = access()
        if state == "login":
            from huggingface_hub import interpreter_login

            print(f"\n{paint('●', 'violet')} {paint('1 of 3', 'dim')}  {paint('Log in to Hugging Face', 'bold')}  (no account yet? It is free: https://huggingface.co/join )")
            interpreter_login(skip_if_logged_in=False)
            state = access()
        print(f"  {paint('✓', 'green', 'bold')} Logged in" if state in ("open", "closed") else "  The login could not be checked. Is the internet connection working?")
        if state == "closed":
            print(f"\n{paint('●', 'violet')} {paint('2 of 3', 'dim')}  {paint('Accept the conditions', 'bold')}: on this page, press \"Agree and access repository\"\n  {page}")
            webbrowser.open(page)
            wait_for_access()
            state = access()
        if state != "open":
            print(f"  Not ready yet. When you have accepted the conditions on {page} , type: mertvox setup")
            return False
        print(f"  {paint('✓', 'green', 'bold')} The model is open to you")
        print(f"\n{paint('●', 'violet')} {paint('3 of 3', 'dim')}  {paint('Download', 'bold')}  (you can stop with ctrl-c; it continues later)")
        with Step("Downloading the model", "GB") as step:
            model_folder(step)
        print(f"  {paint('✓', 'green', 'bold')} Everything is ready. Write your first text.")
        return True
    except KeyboardInterrupt:
        print("\n  Stopped. To continue: mertvox setup")
    except SystemExit as error:
        print(f"\n  {error}")
    except Exception as error:
        print(f"\n  That did not work ({type(error).__name__}: {error}). 'mertvox doctor' looks for the reason.")
    return False
