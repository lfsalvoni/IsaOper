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
use Tango::Config;
use Std::Forms;
use Std::ComboOpciones;
use Std::ComboTabla;
use Std::Fecha;
use Std::Numero;
use Seg::Usuario;
use Seg::Mensaje;
use Seg::Permisos;
use Ope::Config;
use Std::HTMLObject;

#print "Content-type: text/html\n\n";


my $conexionbd = Std::BD->conecto(); 
#

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();
#
my $id_programa="lisfacsproveexope";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $id_operacion_input	= $param->getparam("id");
#my $action				= $param->getparam("action");

my $tempform = Std::Template->new();
$tempform->setruta($Ope::Config::formconsultancs);
$tempform->setheaderhtml(0);
my $camposform;

$camposform->{'boton'} 	= &armoboton("Cerrar", 'CLOSE');
 $Std::Config::debugging_digikol->ShowOnDebug('Antes de llamar a funcion ver....<br>');
   
my $pantalla = "";
   
if ( $id_operacion_input)
{  
	$camposform->{'tabla'}	= &VerFACS($id_operacion_input);
	$tempform->setcampos($camposform);
	$pantalla = $tempform->parsear();
} else {
	$pantalla	= "No puede ejecutarse este listado. Ejecutelo desde la operación!. <br>";
}	
		

my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
if ( $id_operacion_input){
	$mensaje->settemplate($Std::Config::templatehelppopup);
}	    	
	    
$mensaje->settitulo('Listados de Comprobantes');
$mensaje->setcuerpo($pantalla);
$mensaje->mostrar();


	
exit 1;

  
###########################################
# Cargo tabla de totales
###########################################
sub armoboton {
	my $txtdelboton = shift;
	my $accionespecial = shift;
	
	my $botoncompleto;
	
	if ($accionespecial eq 'BACK')
		{$botoncompleto="<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";}
	elsif ($accionespecial eq 'CLOSE')
		{$botoncompleto="<input type=\"button\" onclick=\"javascript:window.close()\" name=\"boton\" value=\"Cerrar\" class=\"botonform\">";}
	else
		{$botoncompleto="<input type=\"submit\" name=\"boton\" value=\"$txtdelboton\" class=\"botonform\">";}
	
	return $botoncompleto;
}

sub VerFACS(){


	my $id_operacion_input 	= shift;
		
	my $query	= Std::Query->new($conexionbd->conexion());
	
	my $queryst = "";
	$queryst.=" SELECT  id_sucursal, nombre_sucursal, T_COMP, N_COMP, N_ORDEN_CO, N_RENGL_OC ,desc_proveedor, COD_PROVEE, descripcion, total_factura";
	$queryst.=" FROM ComprobantesFACsProveexOpe($id_operacion_input) ";
	$queryst.=" ORDER BY T_COMP, N_COMP, N_ORDEN_CO, N_RENGL_OC " ;
    

	my $queryoperaciones	= Std::Query->new($conexionbd->conexion());
	$queryoperaciones->querymultiple($queryst);
	my $arreglooperaciones	= $queryoperaciones->getfilas();		   
	my $cantoperaciones	= $queryoperaciones->getcantfilas();
	
	my $id_operacion_ant    = -1;
	my $tot_importe	= 0;

    my $listado_html	 ="";
    $listado_html 		.= "<table border=1 cellpadding=2 cellspacing=2 width = \"95%\">\n";
	$listado_html 		.= armoEncabezadoTablaFacs($listado_html);
	my $conexionbdRemCRM;
	
    $Std::Config::debugging_digikol->ShowOnDebug('En ver...antes del detalle <br>');
	
	for (my $x_ops=0; $x_ops<$cantoperaciones; $x_ops++)
	{
      
	  $listado_html .= "<tr>\n";

		my $facturaaux;

		if ($arreglooperaciones->[$x_ops]{'T_COMP'} eq 'N/D' or $arreglooperaciones->[$x_ops]{'T_COMP'} eq 'ND'){
			$facturaaux		= Tango::ND->new( $conexionbd->conexion(), $arreglooperaciones->[$x_ops]{'id_sucursal'}, $arreglooperaciones->[$x_ops]{'T_COMP'}, $arreglooperaciones->[$x_ops]{'N_COMP'}, $arreglooperaciones->[$x_ops]{'COD_PROVEE'} );
		}else{
			$facturaaux		= Tango::Factura->new( $conexionbd->conexion(), $arreglooperaciones->[$x_ops]{'id_sucursal'}, $arreglooperaciones->[$x_ops]{'T_COMP'}, $arreglooperaciones->[$x_ops]{'N_COMP'}, $arreglooperaciones->[$x_ops]{'COD_PROVEE'} );
		}



				
		###$conexionbdRemCRM = Std::BD->conectoRemotoCRM();
	
		my $reclamoaux= Crm::Reclamo->new($conexionbd->conexion());
		$reclamoaux->setProperty('id_sucursal', 	$arreglooperaciones->[$x_ops]{'id_sucursal'});
		$reclamoaux->setProperty('t_comp', 			$arreglooperaciones->[$x_ops]{'T_COMP'});
		$reclamoaux->setProperty('n_comp', 			$arreglooperaciones->[$x_ops]{'N_COMP'});
		$reclamoaux->setProperty('cod_provee',		$arreglooperaciones->[$x_ops]{'COD_PROVEE'});
		
		my $estiloComp = "";
		my $motivo;
		if ($facturaaux->getProperty('ESTADO_AUT') eq 'R' )
		{
			$estiloComp = $Std::Theme::EstiloCeldaTextoResaltadoRojo;
			my $datos_reclamo = $reclamoaux->getDatosReclamo();
			if ($datos_reclamo){
				$motivo = "Reclamo generado por ".$datos_reclamo->{'id_usuario'}."\nMotivo: ".$datos_reclamo->{'motivo'}." \nComentarios: ".$datos_reclamo->{'descripcion'}." ";
			}
		}
		else 	
			{ $estiloComp = $Std::Theme::EstiloCeldaTextoResaltado;}
		# ( my $v_reclamo, my $v_procesado ) = $reclamoaux->existeReclamo(); 	
		# if ( $v_procesado )
			# { $estiloComp = $Std::Theme::EstiloCeldaTextoResaltadoRojo;}
		# else 	
			# { $estiloComp = $Std::Theme::EstiloCeldaTextoResaltado;}
		
		#==== Acumulo Totalizadores
		$tot_importe+= $arreglooperaciones->[$x_ops]{'total_factura'};
		
		#==== Detalle de la Columna FACTURA PROVEEDOR
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','sucursal_' . $x_ops);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglooperaciones->[$x_ops]{'nombre_sucursal'} );
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna FACTURA PROVEEDOR
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tipoprov_' . $x_ops);
		$tag->setproperty('clasecss',$estiloComp);
		$tag->setproperty('content',$arreglooperaciones->[$x_ops]{'T_COMP'} . "." . $arreglooperaciones->[$x_ops]{'N_COMP'});
		my $atributos=undef;
		$atributos->{'title'}= $motivo;							   
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna Tipo Comprobante
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tipocomp_' . $x_ops);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglooperaciones->[$x_ops]{'N_ORDEN_CO'} . "." . $arreglooperaciones->[$x_ops]{'N_RENGL_OC'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Item
	   	my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','itemp_' . $x_ops);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$arreglooperaciones->[$x_ops]{'descripcion'});
		my $atributos=undef;
		
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Proveedor
	   	my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','proveedor_' . $x_ops);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$arreglooperaciones->[$x_ops]{'desc_proveedor'});
		my $atributos=undef;
		
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Importe
		my $content="";
		my $numero = Std::Numero->new($arreglooperaciones->[$x_ops]{'total_factura'});
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','importe' . $x_ops);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna Acciones
		
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','acciones_' . $x_ops);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$facturaaux->getBotonera('', $permisos, $id_programa));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
	 }

   #==== Verifico si no hay comprobantes
   if ( $cantoperaciones == 0)
   	{
		#==== OPeración sin ops
	   $listado_html .= "<tr>\n";

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','no_hay_comprobantes');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content','Esta Operación no tiene Facturas asociadas.');
		my $atributos=undef;
		$atributos->{'colspan'}='5';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
   	}
   else
	 {
        $listado_html .= "<tr>\n";
		
		#==== Detalle de la Columna Tipo FAC proveedor
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','sucursal_fin');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','Total');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

   		#==== Detalle de la Columna Tipo FAC proveedor
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tipo_fac_fin');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Pie de la Columna Tipo Comprobante
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tipocomp_fin');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Pie de la Columna ITem
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','item_fin');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

   		#==== Pie de la Columna Proveedor
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','proveedor_fin');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Importe
		my $content="";
		my $numero = Std::Numero->new($tot_importe);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','importe_fin');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Pie de la Columna Acciones
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','acciones_fin');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		$listado_html .= "</tr>\n";
	 }

   $listado_html .= "</table>\n";

   return $listado_html;
				
 # Fin $id_operacion_ant
			
	
}

sub armoEncabezadoTablaFacs{

	my $listado_html	= shift;
	
	#==== Header de la Columna Factura
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_sucursal_provee');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Sucursal');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Factura
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_comp_provee');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Factura');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna OC
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_comprobante');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Orden.Compra');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Item
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_itemp');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Item');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Proveedor
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_proveedor');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Descripción.Proveedor');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	
	#==== Header de la Columna Importe
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cant');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Importe');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Acciones
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_acciones');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Acciones');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	return $listado_html;
}	
1;
