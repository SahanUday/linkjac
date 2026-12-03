impl ConfirmRemoval(
    on_cancel: any, on_confirm: any, question: str = "Are you sure?"
) -> JsxElement {
    return <div
        role="alertdialog"
        className="confirm"
        aria-label={question}
        onKeyDown={lambda (e: any) { on_cancel() if e.key == "Escape" else None }}
    >
        <button type="button" autoFocus={True} onClick={on_cancel}>Cancel</button>
        <button type="button" onClick={on_confirm}>Confirm</button>
    </div>;
}
