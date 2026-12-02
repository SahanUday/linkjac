impl ConfirmRemoval(
    on_cancel: any, on_confirm: any, question: str = "Are you sure?"
) -> JsxElement {
    return <div role="alertdialog" aria-label={question}>
        <button type="button" onClick={on_cancel}>Cancel</button>
        <button type="button" onClick={on_confirm}>Confirm</button>
    </div>;
}
