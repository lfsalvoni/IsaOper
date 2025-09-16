#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;

use lib qw(/Servidor/isa/modulos/);

use CGI;
use Std::Config;
use Std::Query;
use Ope::Operacion;
use Tango::Recibo;
#use Tango::Config;
#use Std::Forms;
#use Std::ComboOpciones;
#use Std::ComboTabla;
#use Std::Fecha;
#use Std::Numero;
#use Seg::Usuario;
#use Seg::Mensaje;
#use Seg::Permisos;
#use Ope::Config;
#use Std::HTMLObject;

print "Content-type: text/html\n\n";
print "HOLA"; 

my $conexionbd = Std::BD->conecto(); 
#

#my $usuario = Seg::Usuario->new($conexionbd->conexion());
#$usuario->getsesion();
#
#my $id_programa="cargotablatotalesxoperacion";
#my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

#my $param 				= Std::Parametros->new();
#my $id_operacion_input	= $param->getparam("id");
#my $action				= $param->getparam("action");

#if (!($action))
	#{$action = "filtros";}

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------

##($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action);

 open F_TOTOPS, "> CargaTablaTotales.log";
 print F_TOTOPS  "Llamo a la funcion de carga de totales....\n ";

 &CargoTablaTotales();   


#&PresentoPantalla($action, $txt_errores);
	
exit 1;

  
###########################################
# Cargo tabla de totales
###########################################
sub CargoTablaTotales(){


    my $op_totales          = "";
    my $operacionaux;
    my $pagado_x_ope        = 0;
    my $creditos_x_ope      = 0;
    my $importePROPRC       = 0;
	
	print F_TOTOPS  "Trunco Tabla isa_totales_operaciones....\n ";
	my $query	= Std::Query->new($conexionbd->conexion());
	my $querytrunc = "";
    $querytrunc  .=" TRUNCATE TABLE isa_totales_operaciones;  ";
	$query->ejecuta($querytrunc);
	    	
	print F_TOTOPS  "Selecciono las operaciones....\n ";    	
	my $queryst = "";
    $queryst.=" SELECT  ioe.id_estado, ioc.* ";
	$queryst.=" FROM isa_operaciones_cab ioc, isa_operaciones_evolucion ioe ";
	$queryst.=" WHERE 1=1 ";
	$queryst.=" AND ioc.id_operacion = ioe.id_operacion " ;
	$queryst.=" AND ioc.nro_ext_operacion <> '' " ;
	$queryst.=" AND ioe.fecha = (SELECT MAX(fecha)";
	$queryst.="  				 FROM isa_operaciones_evolucion evo ";
	$queryst.="  				 WHERE ioc.id_operacion = evo.id_operacion ";
	$queryst.=" 				 AND evo.id_estado    <> 'BO' " ;
	$queryst.=" 				 AND evo.id_estado    <> 'DE' ) ";
	$queryst.=" ORDER BY  ioc.id_operacion, ioe.fecha " ;
	
    print "Arme Consulta " . $queryst . " .. \n"; 

	my $queryoperaciones	= Std::Query->new($conexionbd->conexion());
	$queryoperaciones->querymultiple($queryst);
	my $arreglooperaciones	= $queryoperaciones->getfilas();		   
	my $cantoperaciones		= $queryoperaciones->getcantfilas();
	
	my $id_operacion_ant    = -1;
	
	for (my $x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
	{
      if ($id_operacion_ant != $arreglooperaciones->[$x_operaciones]{'id_operacion'}) 
	  {
        
        $id_operacion_ant = $arreglooperaciones->[$x_operaciones]{'id_operacion'}; 

        print "Recorro Operacion " . $arreglooperaciones->[$x_operaciones]{'id_operacion'} . " .. \n"; 

	    print F_TOTOPS  "Cargo operacion --> " . $arreglooperaciones->[$x_operaciones]{'id_operacion'} .  " ....\n ";    
	    $operacionaux	= Ope::Operacion->new($conexionbd->conexion(), $arreglooperaciones->[$x_operaciones]{'id_operacion'});
	    
	    # Obtengo el total de la operación cotizado y ajustado.
	    $op_totales     = $operacionaux->getTotalImportesOperacion();
	          
	    # Obtengo total de O/Ps.      
	    $pagado_x_ope   = $operacionaux->GetImportePagadoPorOperacion();
	    if (!$pagado_x_ope){
	        $pagado_x_ope = 0;
	    }
	    
	    # Obtengo total de N/Cs.
	    $creditos_x_ope = $operacionaux->GetImporteNCs();
	    if (!$creditos_x_ope){
	        $creditos_x_ope = 0;
	    }      
	    # Obtengo total de PRO/PRC.        
	    $importePROPRC  = $operacionaux->getImporteAdelProveeOperacion();
		if (!$importePROPRC){
	        $importePROPRC = 0;
	    }
		# Obtengo total de Adelantos de Clientes
		my $obj_re          = Tango::Recibo->new($conexionbd->conexion());
		my $imp_adel_cli    = $obj_re->getImporteRecibosAplicados($operacionaux->getProperty('id_operacion'));
		if (!$imp_adel_cli){
	        $imp_adel_cli = 0;
	    }
		# Obtengo total de Facturas de proveedores
		my $totalFacturasxOpe = $operacionaux->getTotalFacturasxOperacion();
		if (!$totalFacturasxOpe){
	        $totalFacturasxOpe = 0;
	    }
		print F_TOTOPS  " Realizo insert ....\n "; 
		my $queryins = "";
		my $total_cotiz = $op_totales->{'total_cotiz'};
		my $total_real	= $op_totales->{'total_real'};

			
		        $queryins  .=" INSERT INTO isa_totales_operaciones (  ";
			    $queryins  .=" id_operacion , ";
			    $queryins  .=" tot_proformado , ";
			    $queryins  .=" tot_ajustado , ";
			    $queryins  .=" tot_proveedores , ";
			    $queryins  .=" tot_ops , ";
			    $queryins  .=" tot_ncs , ";
			    $queryins  .=" tot_adel_cli , ";
			    $queryins  .=" tot_adel_prov ) VALUES ( ";
			    $queryins  .= $operacionaux->getProperty('id_operacion') . ", " ;
			    $queryins  .= $total_cotiz  . ", " ;
			    $queryins  .= $total_real  . ", " ;
				if ( !$totalFacturasxOpe ){
				    $queryins  .= "0 , " ;
				}else{
				    $queryins  .= $totalFacturasxOpe  . ", " 	;
				}
				if ( !$pagado_x_ope ){
				    $queryins  .=  "0 , " ;
				}else{
				    $queryins  .= $pagado_x_ope  . ", " ;
				}
				if ( !$creditos_x_ope ){
				    $queryins  .=  "0 , " ;
				}else{
				    $queryins  .= $creditos_x_ope  . ", " ;
				}
				if ( !$imp_adel_cli ){
				    $queryins  .=  "0 , " ;
				}else{
				    $queryins  .= $imp_adel_cli  . ", " ;
				}
				if ( !$importePROPRC ){
				    $queryins  .=  "0 ) " ;
				}else{
				    $queryins  .= $importePROPRC  . ") " ;
				}
	    		$query->ejecuta($queryins);
	
      } # Fin $id_operacion_ant
	}		
	
}

1;
