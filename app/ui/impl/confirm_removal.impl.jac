impl ConfirmRemoval(on_cancel: any, on_confirm: any) -> JsxElement {
    return <div role="alertdialog" aria-label="Are you sure?">
        <button type="button" onClick={on_cancel}>Cancel</button>
        <button type="button" onClick={on_confirm}>Confirm</button>
    </div>;
}
