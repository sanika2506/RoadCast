export function PanelStatus({ message, retry }: { message: string; retry?: () => void }) {
  return (
    <div className="panel-status" role={retry ? 'alert' : 'status'}>
      <span>{message}</span>
      {retry && <button className="secondary-button" type="button" onClick={retry}>Try again</button>}
    </div>
  )
}
